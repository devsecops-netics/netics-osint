from datetime import datetime, timedelta
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.mention import MentionModel, AlertModel


COLLECTION = "mentions"
ALERTS_COLLECTION = "alerts"
KEYWORDS_COLLECTION = "keywords"


async def upsert_mention(db: AsyncIOMotorDatabase, mention: MentionModel) -> str:
    """Inserta o actualiza por external_id+platform. Retorna el _id."""
    doc = mention.model_dump(exclude={"id"}, by_alias=False)
    result = await db[COLLECTION].find_one_and_update(
        {"external_id": mention.external_id, "platform": mention.platform.value},
        {"$set": doc},
        upsert=True,
        return_document=True,
    )
    return str(result["_id"])


async def get_mention_by_id(db: AsyncIOMotorDatabase, mention_id: str) -> MentionModel | None:
    doc = await db[COLLECTION].find_one({"_id": ObjectId(mention_id)})
    if not doc:
        return None
    doc["_id"] = str(doc["_id"])
    return MentionModel(**doc)


async def list_mentions(
    db: AsyncIOMotorDatabase,
    platform: str | None = None,
    sentiment: str | None = None,
    since_hours: int = 24,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[MentionModel], int]:
    query: dict = {
        "collected_at": {"$gte": datetime.utcnow() - timedelta(hours=since_hours)}
    }
    if platform:
        query["platform"] = platform
    if sentiment:
        query["sentiment"] = sentiment

    total = await db[COLLECTION].count_documents(query)
    cursor = (
        db[COLLECTION]
        .find(query)
        .sort("collected_at", -1)
        .skip((page - 1) * page_size)
        .limit(page_size)
    )
    docs = await cursor.to_list(length=page_size)
    mentions = []
    for doc in docs:
        doc["_id"] = str(doc["_id"])
        mentions.append(MentionModel(**doc))
    return mentions, total


async def mark_processed(db: AsyncIOMotorDatabase, mention_id: str, analysis: dict) -> None:
    await db[COLLECTION].update_one(
        {"_id": ObjectId(mention_id)},
        {
            "$set": {
                "sentiment": analysis.get("sentiment"),
                "intent": analysis.get("intent"),
                "ai_summary": analysis.get("summary"),
                "ai_action": analysis.get("action"),
                "processed": True,
            }
        },
    )


async def create_alert(db: AsyncIOMotorDatabase, alert: AlertModel) -> str:
    doc = alert.model_dump(exclude={"id"}, by_alias=False)
    result = await db[ALERTS_COLLECTION].insert_one(doc)
    return str(result.inserted_id)


async def count_active_alerts(db: AsyncIOMotorDatabase) -> int:
    return await db[ALERTS_COLLECTION].count_documents({"resolved": False})


async def get_stats(db: AsyncIOMotorDatabase) -> dict:
    since = datetime.utcnow() - timedelta(hours=24)
    pipeline = [
        {"$match": {"collected_at": {"$gte": since}}},
        {
            "$group": {
                "_id": None,
                "total": {"$sum": 1},
                "negative": {"$sum": {"$cond": [{"$eq": ["$sentiment", "negative"]}, 1, 0]}},
            }
        },
    ]
    result = await db[COLLECTION].aggregate(pipeline).to_list(1)
    total = result[0]["total"] if result else 0
    negative = result[0]["negative"] if result else 0

    by_platform = {}
    for platform in ("x", "linkedin", "facebook"):
        count = await db[COLLECTION].count_documents(
            {"platform": platform, "collected_at": {"$gte": since}}
        )
        by_platform[platform] = count

    by_sentiment = {}
    for s in ("positive", "negative", "neutral"):
        count = await db[COLLECTION].count_documents(
            {"sentiment": s, "collected_at": {"$gte": since}}
        )
        by_sentiment[s] = count

    active_alerts = await count_active_alerts(db)
    active_keywords = await db[KEYWORDS_COLLECTION].count_documents({"active": True})

    return {
        "total_mentions_today": total,
        "negative_pct": round((negative / total * 100) if total else 0, 1),
        "active_alerts": active_alerts,
        "active_keywords": active_keywords,
        "by_platform": by_platform,
        "by_sentiment": by_sentiment,
    }
