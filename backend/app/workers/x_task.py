"""
Tarea Celery que orquesta la recolección desde X API.
Se agrega al beat schedule del celery_app existente.
"""
import asyncio
import logging

from app.workers.celery_app import celery_app, run_async
from app.core.database import connect_db, get_db

logger = logging.getLogger(__name__)


@celery_app.task(name="app.workers.x_task.collect_x_mentions", bind=True, max_retries=3)
def collect_x_mentions(self):
    """
    1. Lee keywords activas de MongoDB
    2. Llama search_recent de X API v2
    3. Menciones nuevas quedan en BD con processed=False
       para que process_unanalyzed_mentions las analice
    """
    async def _run():
        from app.services.x_collector import search_recent

        await connect_db()
        db = get_db()

        docs = await db["keywords"].find({"active": True}).to_list(50)
        keywords = [d["keyword"] for d in docs]

        if not keywords:
            logger.warning("collect_x_mentions: sin keywords activas")
            return {"inserted": 0}

        inserted = await search_recent(keywords)
        return {"inserted": inserted, "keywords": keywords}

    try:
        result = run_async(_run())
        logger.info("collect_x_mentions completado: %s", result)
        return result
    except Exception as exc:
        logger.error("collect_x_mentions falló: %s", exc)
        raise self.retry(exc=exc, countdown=120)


# Registrar en el beat schedule
celery_app.conf.beat_schedule["collect-x-every-15min"] = {
    "task": "app.workers.x_task.collect_x_mentions",
    "schedule": 15 * 60,
}
