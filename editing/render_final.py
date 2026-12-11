import subprocess
from pathlib import Path
from config.settings import settings
from common import read_json, write_json, logger

log = logger(__name__)

def render_all():
    done = []
    for p in sorted((settings.output / "ideas").glob("*.json")):
        idea = read_json(p)
        if not idea.get("generated_video") or idea.get("final_video"):
            continue
        raw = Path(idea["generated_video"])
        final = settings.output / "approved_videos" / f"{idea['id']}_short.mp4"
        final.parent.mkdir(parents=True, exist_ok=True)
        cmd = ["ffmpeg", "-y", "-i", str(raw), "-vf",
               "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
               "-c:v", "libx264", "-preset", "medium", "-crf", "20",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
               "-movflags", "+faststart", str(final)]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        idea.update({"final_video": str(final), "status": "ready_for_private_upload"})
        write_json(p, idea)
        done.append(str(final))
        log.info("Final MP4 rendered: %s", final)
    return done
