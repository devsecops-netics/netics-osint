from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.mention import Platform, Sentiment, Intent


class MentionOut(BaseModel):
    id: str
    external_id: str
    platform: Platform
    text: str
    author_handle: str
    author_name: str
    author_followers: int
    url: str
    published_at: datetime
    collected_at: datetime
    sentiment: Optional[Sentiment]
    intent: Optional[Intent]
    ai_summary: Optional[str]
    ai_action: Optional[str]
    keywords_matched: list[str]
    impressions: Optional[int]
    engagement: Optional[int]
    processed: bool


class MentionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[MentionOut]


class AnalysisRequest(BaseModel):
    mention_id: str


class NLQueryRequest(BaseModel):
    query: str


class NLQueryResponse(BaseModel):
    query: str
    answer: str
    mentions_referenced: list[str] = []  # IDs de menciones usadas como contexto


class KeywordCreate(BaseModel):
    keyword: str
    platforms: list[Platform] = [Platform.X, Platform.LINKEDIN, Platform.FACEBOOK]


class KeywordOut(BaseModel):
    id: str
    keyword: str
    active: bool
    platforms: list[Platform]
    created_at: datetime


class StatsResponse(BaseModel):
    total_mentions_today: int
    negative_pct: float
    active_alerts: int
    active_keywords: int
    by_platform: dict[str, int]
    by_sentiment: dict[str, int]
