from fastapi import APIRouter, Depends, HTTPException, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import get_db
from app.models.mention import AlertModel
from app.schemas.mention import (
    MentionListResponse,
    MentionOut,
    AnalysisRequest,
    NLQueryRequest,
    NLQueryResponse,
    StatsResponse,
)
from app.services import mention_repo, ai_service

router = APIRouter(prefix="/mentions", tags=["mentions"])


def _to_out(m) -> MentionOut:
    return MentionOut(
        id=str(m.id),
        external_id=m.external_id,
        platform=m.platform,
        text=m.text,
        author_handle=m.author_handle,
        author_name=m.author_name,
        author_followers=m.author_followers,
        url=m.url,
        published_at=m.published_at,
        collected_at=m.collected_at,
        sentiment=m.sentiment,
        intent=m.intent,
        ai_summary=m.ai_summary,
        ai_action=m.ai_action,
        keywords_matched=m.keywords_matched,
        impressions=m.impressions,
        engagement=m.engagement,
        processed=m.processed,
    )


@router.get("", response_model=MentionListResponse)
async def list_mentions(
    platform: str | None = Query(None, description="x | linkedin | facebook"),
    sentiment: str | None = Query(None, description="positive | negative | neutral"),
    since_hours: int = Query(24, ge=1, le=168),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    mentions, total = await mention_repo.list_mentions(
        db, platform, sentiment, since_hours, page, page_size
    )
    return MentionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[_to_out(m) for m in mentions],
    )


@router.get("/stats", response_model=StatsResponse)
async def get_stats(db: AsyncIOMotorDatabase = Depends(get_db)):
    return await mention_repo.get_stats(db)


@router.get("/{mention_id}", response_model=MentionOut)
async def get_mention(mention_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    mention = await mention_repo.get_mention_by_id(db, mention_id)
    if not mention:
        raise HTTPException(status_code=404, detail="Mención no encontrada")
    return _to_out(mention)


@router.post("/{mention_id}/analyze", response_model=MentionOut)
async def analyze_mention(mention_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Fuerza el análisis IA de una mención específica."""
    mention = await mention_repo.get_mention_by_id(db, mention_id)
    if not mention:
        raise HTTPException(status_code=404, detail="Mención no encontrada")

    analysis = await ai_service.analyze_mention(mention)
    await mention_repo.mark_processed(db, mention_id, analysis)

    priority = ai_service.assess_alert_priority(analysis, mention.author_followers)
    if priority:
        alert = AlertModel(
            mention_id=mention_id,
            priority=priority,
            reason=analysis.get("summary", ""),
        )
        await mention_repo.create_alert(db, alert)

    mention = await mention_repo.get_mention_by_id(db, mention_id)
    return _to_out(mention)


@router.post("/query", response_model=NLQueryResponse)
async def nl_query(
    body: NLQueryRequest,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Consulta en lenguaje natural sobre las menciones recientes."""
    mentions, _ = await mention_repo.list_mentions(db, since_hours=72, page_size=30)
    answer = await ai_service.nl_query(body.query, mentions)
    return NLQueryResponse(
        query=body.query,
        answer=answer,
        mentions_referenced=[str(m.id) for m in mentions[:5]],
    )
