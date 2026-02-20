import os
from datetime import datetime, timezone

import requests

_CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
_PLAYLIST_ITEMS_URL = "https://www.googleapis.com/youtube/v3/playlistItems"


def _get_api_key() -> str:
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "YOUTUBE_API_KEY environment variable is not set or is empty."
        )
    return key


def _parse_published_at(published_at: str) -> datetime:
    # Replace trailing Z for Python < 3.11 compatibility
    if published_at.endswith("Z"):
        published_at = published_at[:-1] + "+00:00"
    dt = datetime.fromisoformat(published_at)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def get_uploads_playlist_id(channel_id: str, api_key: str) -> str:
    resp = requests.get(
        _CHANNELS_URL,
        params={"part": "contentDetails", "id": channel_id, "key": api_key},
        timeout=10,
    )
    if not resp.ok:
        _raise_api_error(resp)
    data = resp.json()
    items = data.get("items", [])
    if not items:
        raise RuntimeError(
            f"Channel not found for ID {channel_id!r}. "
            "Check that the channel ID is correct."
        )
    return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]


def fetch_videos_since(
    channel_id: str, channel_name: str, since: datetime, api_key: str
) -> list[dict]:
    playlist_id = get_uploads_playlist_id(channel_id, api_key)
    videos = []
    page_token = None

    while True:
        params = {
            "part": "snippet",
            "playlistId": playlist_id,
            "maxResults": 50,
            "key": api_key,
        }
        if page_token:
            params["pageToken"] = page_token

        resp = requests.get(_PLAYLIST_ITEMS_URL, params=params, timeout=10)
        if not resp.ok:
            _raise_api_error(resp)

        data = resp.json()
        items = data.get("items", [])

        oldest_on_page = None
        for item in items:
            snippet = item["snippet"]
            published_at_str = snippet["publishedAt"]
            published_dt = _parse_published_at(published_at_str)

            if oldest_on_page is None or published_dt < oldest_on_page:
                oldest_on_page = published_dt

            if published_dt >= since:
                video_id = snippet["resourceId"]["videoId"]
                videos.append({
                    "channel_name": channel_name,
                    "channel_id": channel_id,
                    "video_id": video_id,
                    "title": snippet["title"],
                    "published_at": published_at_str,
                    "url": f"https://www.youtube.com/watch?v={video_id}",
                })

        # Early exit: oldest item on this page predates the cutoff
        if oldest_on_page is not None and oldest_on_page < since:
            break

        page_token = data.get("nextPageToken")
        if not page_token:
            break

    return videos


def fetch_group_videos(channels: dict, since: datetime) -> list[dict]:
    api_key = _get_api_key()
    all_videos = []
    for channel_name, channel_id in channels.items():
        videos = fetch_videos_since(channel_id, channel_name, since, api_key)
        all_videos.extend(videos)
    return all_videos


def _raise_api_error(resp: requests.Response) -> None:
    try:
        body = resp.json()
        error = body["error"]
        reasons = [e.get("reason", "") for e in error.get("errors", [])]
        if any("quotaExceeded" in r for r in reasons):
            raise RuntimeError("YouTube API quota exceeded. Try again tomorrow.")
        message = error["message"]
    except RuntimeError:
        raise
    except Exception:
        raise RuntimeError(f"YouTube API error {resp.status_code}: {resp.text}")
    raise RuntimeError(f"YouTube API error {resp.status_code}: {message}")
