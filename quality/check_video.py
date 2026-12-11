import json, subprocess
from pathlib import Path

def inspect(path):
    p = Path(path)
    if not p.exists() or p.stat().st_size < 50000:
        return {"ok": False, "reason": "Missing or suspiciously small MP4."}
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height", "-of", "json", str(p)],
        capture_output=True, text=True)
    if result.returncode:
        return {"ok": False, "reason": result.stderr}
    data = json.loads(result.stdout)
    duration = float(data.get("format", {}).get("duration", 0))
    stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    w, h = int(stream.get("width", 0)), int(stream.get("height", 0))
    checks = {"duration_4_to_10_seconds": 4 <= duration <= 10, "portrait": h > w, "video_stream": bool(w and h)}
    return {"ok": all(checks.values()), "duration": duration, "width": w, "height": h, "checks": checks}
