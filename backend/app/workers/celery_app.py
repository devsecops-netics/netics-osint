"""
Worker Celery para procesamiento asíncrono de menciones.
Tareas:
  - process_unanalyzed_mentions: analiza batch de menciones sin procesar
  - check_alerts: genera alertas para menciones negativas/leads
"""
import asyncio
from celery import Celery
from app.core.config import get_settings
from app.core.database import connect_db, get_db
from app.services import mention_repo, ai_service
from app.models.mention import AlertModel

settings = get_settings()

celery_app = Celery(
    "netics_osint",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="America/Santiago",
    enable_utc=True,
    beat_schedule={
        "process-mentions-every-15min": {
            "task": "app.workers.celery_app.process_unanalyzed_mentions",
            "schedule": settings.SCRAPE_INTERVAL_MINUTES * 60,
        },
    },
)


def run_async(coro):
    """Ejecuta una coroutine dentro de un task Celery (contexto sync)."""
    return asyncio.get_event_loop().run_until_complete(coro)


@celery_app.task(name="app.workers.celery_app.process_unanalyzed_mentions", bind=True, max_retries=3)
def process_unanalyzed_mentions(self):
    """Toma hasta 50 menciones sin analizar y las procesa con Claude."""
    async def _run():
        await connect_db()
        db = get_db()

        cursor = db["mentions"].find({"processed": False}).limit(50)
        docs = await cursor.to_list(50)

        processed = 0
        for doc in docs:
            from app.models.mention import MentionModel
            doc["_id"] = str(doc["_id"])
            mention = MentionModel(**doc)
            try:
                analysis = await ai_service.analyze_mention(mention)
                await mention_repo.mark_processed(db, str(mention.id), analysis)

                priority = ai_service.assess_alert_priority(analysis, mention.author_followers)
                if priority:
                    alert = AlertModel(
                        mention_id=str(mention.id),
                        priority=priority,
                        reason=analysis.get("summary", ""),
                    )
                    await mention_repo.create_alert(db, alert)
                processed += 1
            except Exception as exc:
                # log y continua con la siguiente mención
                print(f"[worker] Error procesando {mention.id}: {exc}")

        return {"processed": processed}

    try:
        return run_async(_run())
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)
