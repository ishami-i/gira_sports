"""Latest highlights from the Gira Sports YouTube channel (YouTube Data API v3)."""
import json
import os
import urllib.parse
import urllib.request

from django.core.cache import cache

CACHE_KEY = "youtube:latest"
CACHE_SECONDS = 15 * 60


def is_configured():
    return bool(os.environ.get("YOUTUBE_API_KEY") and os.environ.get("YOUTUBE_CHANNEL_ID"))


def latest_videos(limit=12):
    if not is_configured():
        return []
    cached = cache.get(CACHE_KEY)
    if cached is not None:
        return cached[:limit]
    params = urllib.parse.urlencode({
        "key": os.environ["YOUTUBE_API_KEY"],
        "channelId": os.environ["YOUTUBE_CHANNEL_ID"],
        "part": "snippet",
        "order": "date",
        "type": "video",
        "maxResults": 25,
    })
    try:
        with urllib.request.urlopen(f"https://www.googleapis.com/youtube/v3/search?{params}", timeout=8) as resp:
            payload = json.load(resp)
    except Exception:
        return []
    videos = [
        {
            "id": item["id"]["videoId"],
            "title": item["snippet"]["title"],
            "thumbnail": item["snippet"]["thumbnails"].get("high", {}).get("url", ""),
            "published_at": item["snippet"]["publishedAt"],
        }
        for item in payload.get("items", [])
        if item.get("id", {}).get("videoId")
    ]
    cache.set(CACHE_KEY, videos, CACHE_SECONDS)
    return videos[:limit]
