from fastapi import APIRouter, Depends, BackgroundTasks
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import get_db
from app.workers.x_task import collect_x_mentions

router = APIRouter(prefix="/collector", tags=["collector"])


@router.post("/x/trigger")
async def trigger_x_collection(db: AsyncIOMotorDatabase = Depends(get_db)):
    """
    Dispara recolección manual desde X API (sin esperar al cron).
    La tarea corre en Celery de forma async.
    """
    task = collect_x_mentions.delay()
    return {"task_id": task.id, "status": "queued"}


@router.get("/x/task/{task_id}")
async def get_task_status(task_id: str):
    """Consulta estado de una tarea Celery."""
    from app.workers.celery_app import celery_app
    result = celery_app.AsyncResult(task_id)
    return {
        "task_id": task_id,
        "status": result.status,
        "result": result.result if result.ready() else None,
    }
