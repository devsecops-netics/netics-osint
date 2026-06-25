"""
X (Twitter) API v2 collector.
Dos modos:
  - search_recent():  busca menciones de las últimas 7 días (cron cada 15 min)
  - stream():         streaming en tiempo real con filtered stream rules

Requiere X API Basic ($100/mes) — endpoints usados:
  GET /2/tweets/search/recent
  GET /2/tweets/search/stream
  POST /2/tweets/search/stream/rules
"""
import logging
from datetime import datetime, timezone
from typing import AsyncGenerator

import tweepy
import tweepy.asynchronous

from app.core.config import get_settings
from app.core.database import get_db
from app.models.mention import MentionModel, Platform
from app.services.mention_repo import upsert_mention

settings = get_settings()
logger = logging.getLogger(__name__)

# Campos que pedimos a la API — minimiza uso de cuota
TWEET_FIELDS = [
    "id", "text", "created_at", "author_id",
    "public_metrics", "entities", "lang",
]
USER_FIELDS = ["id", "username", "name", "public_metrics"]
EXPANSIONS = ["author_id"]

# Operadores de búsqueda X API v2
# docs: https://developer.twitter.com/en/docs/twitter-api/tweets/search/integrate/build-a-query
def build_query(keywords: list[str]) -> str:
    """
    Construye query OR para X API.
    Excluye retweets y respuestas para reducir ruido.
    Max 512 chars en Basic tier.
    """
    terms = " OR ".join(f'"{kw}"' for kw in keywords)
    return f"({terms}) -is:retweet -is:reply lang:es"


def _build_mention(tweet, user, keywords_matched: list[str]) -> MentionModel:
    metrics = tweet.public_metrics or {}
    return MentionModel(
        external_id=str(tweet.id),
        platform=Platform.X,
        text=tweet.text,
        author_handle=f"@{user.username}",
        author_name=user.name,
        author_followers=user.public_metrics.get("followers_count", 0) if user.public_metrics else 0,
        url=f"https://x.com/{user.username}/status/{tweet.id}",
        published_at=tweet.created_at or datetime.now(timezone.utc),
        impressions=metrics.get("impression_count"),
        engagement=(
            metrics.get("like_count", 0)
            + metrics.get("retweet_count", 0)
            + metrics.get("reply_count", 0)
        ),
        keywords_matched=keywords_matched,
    )


async def search_recent(keywords: list[str], max_results: int = 100) -> int:
    """
    Busca tweets recientes con las keywords activas.
    Retorna cantidad de menciones nuevas insertadas.
    """
    if not keywords:
        logger.warning("search_recent: sin keywords activas, saltando")
        return 0

    client = tweepy.AsyncClient(
        bearer_token=settings.X_BEARER_TOKEN,
        wait_on_rate_limit=True,
    )

    query = build_query(keywords)
    logger.info("X search query: %s", query)

    db = get_db()
    inserted = 0

    try:
        response = await client.search_recent_tweets(
            query=query,
            max_results=min(max_results, 100),  # Basic: max 100 por request
            tweet_fields=TWEET_FIELDS,
            user_fields=USER_FIELDS,
            expansions=EXPANSIONS,
        )
    except tweepy.TweepyException as exc:
        logger.error("X API error en search_recent: %s", exc)
        return 0

    if not response.data:
        logger.info("X search: sin resultados para query actual")
        return 0

    # Mapa user_id -> user object
    users = {str(u.id): u for u in (response.includes.get("users") or [])}

    for tweet in response.data:
        user = users.get(str(tweet.author_id))
        if not user:
            continue

        # detectar qué keywords matchearon
        matched = [kw for kw in keywords if kw.lower() in tweet.text.lower()]

        mention = _build_mention(tweet, user, matched)
        await upsert_mention(db, mention)
        inserted += 1

    logger.info("X search_recent: %d menciones procesadas", inserted)
    return inserted


class NeticsStreamingClient(tweepy.AsyncStreamingClient):
    """
    Filtered stream para recibir tweets en tiempo real.
    Hereda AsyncStreamingClient de Tweepy v4.
    """

    def __init__(self, bearer_token: str, keywords: list[str], **kwargs):
        super().__init__(bearer_token, **kwargs)
        self._keywords = keywords

    async def on_tweet(self, tweet: tweepy.Tweet) -> None:
        try:
            db = get_db()
            # En streaming no vienen expansions inline — hacemos fetch del user
            client = tweepy.AsyncClient(bearer_token=settings.X_BEARER_TOKEN)
            user_resp = await client.get_user(id=tweet.author_id, user_fields=USER_FIELDS)
            if not user_resp.data:
                return

            user = user_resp.data
            matched = [kw for kw in self._keywords if kw.lower() in tweet.text.lower()]
            mention = _build_mention(tweet, user, matched)
            await upsert_mention(db, mention)
            logger.info("Stream: mención guardada %s", tweet.id)
        except Exception as exc:
            logger.error("Stream on_tweet error: %s", exc)

    async def on_errors(self, errors) -> None:
        logger.error("X Stream errors: %s", errors)

    async def on_disconnect(self) -> None:
        logger.warning("X Stream desconectado")


async def sync_stream_rules(keywords: list[str]) -> None:
    """
    Sincroniza las reglas del filtered stream con las keywords activas.
    Borra reglas obsoletas e inserta las nuevas.
    """
    client = tweepy.AsyncStreamingClient(bearer_token=settings.X_BEARER_TOKEN)

    # obtener reglas actuales
    existing = await client.get_rules()
    if existing.data:
        ids = [r.id for r in existing.data]
        await client.delete_rules(ids)
        logger.info("Stream: %d reglas antiguas eliminadas", len(ids))

    if not keywords:
        logger.warning("sync_stream_rules: sin keywords, stream sin reglas")
        return

    query = build_query(keywords)
    await client.add_rules(tweepy.StreamRule(query, tag="netics-osint"))
    logger.info("Stream: regla sincronizada → %s", query)


async def start_stream(keywords: list[str]) -> None:
    """
    Arranca el filtered stream. Bloquea hasta desconexión.
    Llamar en un task Celery long-running o proceso separado.
    """
    await sync_stream_rules(keywords)

    stream = NeticsStreamingClient(
        bearer_token=settings.X_BEARER_TOKEN,
        keywords=keywords,
        wait_on_rate_limit=True,
    )

    logger.info("X Stream iniciado con keywords: %s", keywords)
    await stream.filter(
        tweet_fields=TWEET_FIELDS,
        expansions=EXPANSIONS,
    )
