from datetime import datetime
from enum import Enum
from typing import Annotated, Any, Optional
from pydantic import BaseModel, BeforeValidator, Field
from bson import ObjectId


def _validate_object_id(v: Any) -> str:
    if not ObjectId.is_valid(v):
        raise ValueError(f"ObjectId invalido: {v}")
    return str(v)


PyObjectId = Annotated[str, BeforeValidator(_validate_object_id)]


class Platform(str, Enum):
    X = "x"
    LINKEDIN = "linkedin"
    FACEBOOK = "facebook"


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class Intent(str, Enum):
    LEAD = "lead"
    RISK = "risk"
    NEUTRAL = "neutral"
    COMPLAINT = "complaint"
    PRAISE = "praise"


class MentionModel(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    external_id: str                    # ID original de la plataforma
    platform: Platform
    text: str
    author_handle: str
    author_name: str
    author_followers: int = 0
    url: str
    published_at: datetime
    collected_at: datetime = Field(default_factory=datetime.utcnow)
    sentiment: Optional[Sentiment] = None
    intent: Optional[Intent] = None
    ai_summary: Optional[str] = None
    ai_action: Optional[str] = None     # accion recomendada por IA
    keywords_matched: list[str] = []
    impressions: Optional[int] = None
    engagement: Optional[int] = None
    processed: bool = False

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True


class KeywordModel(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    keyword: str
    active: bool = True
    platforms: list[Platform] = [Platform.X, Platform.LINKEDIN, Platform.FACEBOOK]
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True


class AlertModel(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    mention_id: str
    priority: str                       # high | medium | low
    reason: str
    resolved: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
