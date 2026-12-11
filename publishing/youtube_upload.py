import time
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from config.settings import settings
from common import read_json, write_json, logger
from quality.check_video import inspect

log = logger(__name__)
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def youtube_client():
    creds = Credentials.from_authorized_user_file(str(settings.yt_token), SCOPES) if settings.yt_token.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not settings.yt_secrets.exists():
            raise FileNotFoundError(f"Add OAuth Desktop credentials at {settings.yt_secrets}")
        flow = InstalledAppFlow.from_client_secrets_file(str(settings.yt_secrets), SCOPES)
        creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
        settings.yt_token.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)

def upload_ready(limit=2):
    yt = youtube_client()
    uploaded = []
    for p in sorted((settings.output / "ideas").glob("*.json")):
        idea = read_json(p)
        if idea.get("status") != "ready_for_private_upload" or idea.get("youtube_video_id"):
            continue
        path = idea.get("final_video")
        report = inspect(path)
        if not report["ok"]:
            log.warning("Skipping %s; quality check failed: %s", idea["id"], report)
            continue
        body = {
            "snippet": {
                "title": (idea.get("youtube_title") or idea["title"])[:100],
                "description": (idea.get("description") or idea["premise"])[:5000],
                "tags": list(dict.fromkeys(list(settings.yt_tags) + idea.get("tags", [])))[:500],
                "categoryId": settings.yt_category,
            },
            "status": {"privacyStatus": "private"},
        }
        media = MediaFileUpload(path, mimetype="video/mp4", resumable=True, chunksize=8*1024*1024)
        request = yt.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        for attempt in range(4):
            try:
                response = None
                while response is None:
                    status, response = request.next_chunk()
                    if status:
                        log.info("Upload %s: %.1f%%", idea["id"], status.progress()*100)
                break
            except HttpError as exc:
                if exc.resp.status not in (500, 502, 503, 504) or attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        idea.update({"youtube_video_id": response["id"], "youtube_privacy_status": "private",
                     "status": "uploaded_private"})
        write_json(p, idea)
        uploaded.append(response["id"])
        log.info("Uploaded privately: https://studio.youtube.com/video/%s/edit", response["id"])
        if len(uploaded) >= limit:
            break
    return uploaded
