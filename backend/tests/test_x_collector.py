import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timezone


def make_mock_tweet(tweet_id="123", text="NETICS es genial", author_id="u1"):
    tweet = MagicMock()
    tweet.id = tweet_id
    tweet.text = text
    tweet.author_id = author_id
    tweet.created_at = datetime.now(timezone.utc)
    tweet.public_metrics = {
        "like_count": 5,
        "retweet_count": 2,
        "reply_count": 1,
        "impression_count": 300,
    }
    return tweet


def make_mock_user(user_id="u1", username="testuser", name="Test User", followers=500):
    user = MagicMock()
    user.id = user_id
    user.username = username
    user.name = name
    user.public_metrics = {"followers_count": followers}
    return user


@pytest.mark.asyncio
async def test_search_recent_inserts_mention():
    mock_tweet = make_mock_tweet()
    mock_user = make_mock_user()

    mock_response = MagicMock()
    mock_response.data = [mock_tweet]
    mock_response.includes = {"users": [mock_user]}

    with patch("app.services.x_collector.tweepy.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.search_recent_tweets = AsyncMock(return_value=mock_response)
        mock_client_cls.return_value = mock_client

        with patch("app.services.x_collector.get_db") as mock_get_db:
            with patch("app.services.x_collector.upsert_mention", new_callable=AsyncMock) as mock_upsert:
                mock_get_db.return_value = MagicMock()

                from app.services.x_collector import search_recent
                inserted = await search_recent(["NETICS"])

    assert inserted == 1
    mock_upsert.assert_called_once()


@pytest.mark.asyncio
async def test_search_recent_empty_response():
    mock_response = MagicMock()
    mock_response.data = None

    with patch("app.services.x_collector.tweepy.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.search_recent_tweets = AsyncMock(return_value=mock_response)
        mock_client_cls.return_value = mock_client

        with patch("app.services.x_collector.get_db"):
            from app.services.x_collector import search_recent
            inserted = await search_recent(["NETICS"])

    assert inserted == 0


def test_build_query_excludes_retweets():
    from app.services.x_collector import build_query
    q = build_query(["NETICS", "netics.cl"])
    assert "-is:retweet" in q
    assert "-is:reply" in q
    assert "NETICS" in q
    assert "netics.cl" in q


def test_build_query_empty_keywords():
    from app.services.x_collector import build_query
    q = build_query([])
    assert "-is:retweet" in q
