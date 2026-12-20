"""
YouTube Publisher MCP — Open-Source MCP Server for AI Creators & Channels
Upload, schedule, localize (multi-language titles/descriptions), set thumbnails,
upload .srt captions, manage playlists, and post creator comments directly via
YouTube Data API v3 using your own free Google Cloud OAuth credentials.
"""

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube",
]

BASE_DIR = Path(__file__).resolve().parent
CLIENT_SECRET_PATH = Path(os.getenv("YOUTUBE_CLIENT_SECRET", BASE_DIR / "client_secret.json"))
TOKEN_PATH = Path(os.getenv("YOUTUBE_TOKEN_PATH", BASE_DIR / "token.json"))

mcp = MCPServer("StudiosGUIB-Youtube-MCP")


def get_youtube_service():
    """Authenticate via local OAuth2 token (auto-refreshes or opens browser on first run)."""
    creds: Credentials | None = None
    if TOKEN_PATH.is_file():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SECRET_PATH.is_file():
                raise FileNotFoundError(
                    f"OAuth client secret not found at '{CLIENT_SECRET_PATH}'. "
                    "Download your Desktop App OAuth JSON from Google Cloud Console and save it as client_secret.json."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


@mcp.tool()
def youtube_upload_video(
    video_path: str,
    title: str,
    description: str,
    tags: list[str] | None = None,
    category_id: str = "27",
    privacy_status: str = "private",
    publish_at: str | None = None,
    default_language: str = "pt",
    default_audio_language: str = "pt",
    made_for_kids: bool = False,
    thumbnail_path: str | None = None,
    localizations: dict[str, dict[str, str]] | None = None,
) -> dict[str, Any]:
    """
    Upload a video or Short to YouTube with optional scheduling, custom thumbnail,
    and multi-language title/description localizations.

    Args:
        video_path: Absolute path to the local .mp4/.mov video file.
        title: Primary video title (max 100 chars).
        description: Primary description (supports timestamps/chapters like '00:00 Intro').
        tags: Optional list of keyword tags.
        category_id: YouTube category ID ('27' Education, '28' Science & Tech, '24' Entertainment, '23' Comedy).
        privacy_status: 'private', 'unlisted', or 'public'. Must be 'private' when publish_at is set.
        publish_at: Optional ISO-8601 scheduled publish timestamp (e.g. '2026-12-21T10:00:00-03:00').
        default_language: ISO 639-1 code for title/description (e.g. 'pt', 'en').
        default_audio_language: ISO 639-1 code for spoken audio (e.g. 'pt', 'en').
        made_for_kids: COPPA flag (default False).
        thumbnail_path: Optional path to a 1280x720 .png/.jpg thumbnail (< 2MB).
        localizations: Optional dict mapping language code -> {'title': ..., 'description': ...},
            e.g. {'en': {'title': 'English Title', 'description': 'English Desc'}}.
    """
    vp = Path(video_path).expanduser().resolve()
    if not vp.is_file():
        raise FileNotFoundError(f"Video file not found: {vp}")

    yt = get_youtube_service()
    effective_privacy = "private" if publish_at else privacy_status

    body: dict[str, Any] = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags or [],
            "categoryId": str(category_id),
            "defaultLanguage": default_language,
            "defaultAudioLanguage": default_audio_language,
        },
        "status": {
            "privacyStatus": effective_privacy,
            "selfDeclaredMadeForKids": bool(made_for_kids),
            "embeddable": True,
            "publicStatsViewable": True,
        },
    }
    if publish_at:
        body["status"]["publishAt"] = publish_at

    parts = ["snippet", "status"]
    if localizations:
        body["localizations"] = localizations
        parts.append("localizations")

    media = MediaFileUpload(str(vp), chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part=",".join(parts), body=body, media_body=media)

    response = None
    while response is None:
        _, response = req.next_chunk()

    video_id = response["id"]
    thumb_result = None
    if thumbnail_path:
        tp = Path(thumbnail_path).expanduser().resolve()
        if tp.is_file():
            thumb_result = yt.thumbnails().set(
                videoId=video_id, media_body=MediaFileUpload(str(tp))
            ).execute()

    return {
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "studio_url": f"https://studio.youtube.com/video/{video_id}/edit",
        "privacy_status": effective_privacy,
        "publish_at": publish_at,
        "localizations_added": list((localizations or {}).keys()),
        "thumbnail_set": bool(thumb_result),
    }


@mcp.tool()
def youtube_set_thumbnail(video_id: str, thumbnail_path: str) -> dict[str, Any]:
    """Upload or replace a custom thumbnail (1280x720, < 2MB) on an existing YouTube video."""
    tp = Path(thumbnail_path).expanduser().resolve()
    if not tp.is_file():
        raise FileNotFoundError(f"Thumbnail file not found: {tp}")
    yt = get_youtube_service()
    res = yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(tp))).execute()
    return {"video_id": video_id, "thumbnail_updated": True, "items": res.get("items", [])}


@mcp.tool()
def youtube_upload_captions(
    video_id: str,
    srt_path: str,
    language: str = "pt",
    name: str = "Português",
    is_draft: bool = False,
) -> dict[str, Any]:
    """Upload an .srt/.vtt subtitle track to a YouTube video (ideal for multi-language channels)."""
    sp = Path(srt_path).expanduser().resolve()
    if not sp.is_file():
        raise FileNotFoundError(f"Subtitle file not found: {sp}")
    yt = get_youtube_service()
    res = (
        yt.captions()
        .insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "language": language,
                    "name": name,
                    "isDraft": is_draft,
                }
            },
            media_body=MediaFileUpload(str(sp), mimetype="application/octet-stream"),
        )
        .execute()
    )
    return {"caption_id": res.get("id"), "video_id": video_id, "language": language}


@mcp.tool()
def youtube_add_localization(
    video_id: str,
    language_code: str,
    localized_title: str,
    localized_description: str,
) -> dict[str, Any]:
    """Add or update a translated title and description (e.g. 'en', 'es') on an existing video."""
    yt = get_youtube_service()
    current = yt.videos().list(part="snippet,localizations", id=video_id).execute()
    items = current.get("items", [])
    if not items:
        raise ValueError(f"Video not found: {video_id}")
    vid = items[0]
    locs = vid.get("localizations", {})
    locs[language_code] = {
        "title": localized_title[:100],
        "description": localized_description,
    }
    yt.videos().update(
        part="localizations",
        body={"id": video_id, "localizations": locs},
    ).execute()
    return {"video_id": video_id, "languages": list(locs.keys())}


@mcp.tool()
def youtube_post_comment(video_id: str, text: str) -> dict[str, Any]:
    """Post a top-level creator comment (e.g. engagement question or CTA) on your own video."""
    yt = get_youtube_service()
    res = (
        yt.commentThreads()
        .insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {"snippet": {"textOriginal": text}},
                }
            },
        )
        .execute()
    )
    return {"comment_id": res.get("id"), "video_id": video_id, "text": text}


@mcp.tool()
def youtube_list_my_videos(max_results: int = 15) -> list[dict[str, Any]]:
    """List recent videos (including private/scheduled) on the authenticated YouTube channel."""
    yt = get_youtube_service()
    ch = yt.channels().list(part="contentDetails", mine=True).execute()
    uploads_id = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    pl = yt.playlistItems().list(part="snippet,status", playlistId=uploads_id, maxResults=max_results).execute()
    out = []
    for it in pl.get("items", []):
        sn = it["snippet"]
        vid_id = sn["resourceId"]["videoId"]
        out.append(
            {
                "video_id": vid_id,
                "title": sn.get("title"),
                "published_at": sn.get("publishedAt"),
                "privacy": it.get("status", {}).get("privacyStatus"),
                "url": f"https://www.youtube.com/watch?v={vid_id}",
            }
        )
    return out


if __name__ == "__main__":
    mcp.run()
