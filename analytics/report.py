from config.settings import settings
from common import read_json

def report():
    print("ID | TITLE | STATUS | APPROVAL | YOUTUBE VIDEO ID")
    for p in sorted((settings.output / "ideas").glob("*.json")):
        x = read_json(p)
        print(" | ".join(str(v or "") for v in [
            x.get("id"), x.get("title"), x.get("status"), x.get("approval"), x.get("youtube_video_id")
        ]))
