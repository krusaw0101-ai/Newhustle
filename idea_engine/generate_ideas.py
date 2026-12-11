import json
from datetime import date
from google import genai
from google.genai import types
from config.settings import settings
from common import write_json, logger, count_today, record

log = logger(__name__)
CREATIVE_BRIEF = """
You are a creative director for visually addictive 5-10 second Shorts about miniature worlds and tiny factories.
Create concepts with a strong first-second visual hook, one main action, one surprise/payoff, and a loop-friendly end.
Use photoreal macro dioramas, tiny adult workers, miniature machines, tactile materials and cinematic lighting.
Avoid readable text, logos, copyrighted characters and complicated plots.
Return only JSON: {"ideas":[{"title":"...","premise":"...","hook":"...","image_prompt":"...","video_prompt":"...","negative_prompt":"...","youtube_title":"...","description":"...","tags":["..."]}]}
"""

def generate(count=2):
    if not settings.project:
        raise RuntimeError("Set GOOGLE_CLOUD_PROJECT in .env.")
    count = min(count, max(0, settings.max_ideas - count_today("idea")))
    if count == 0:
        log.info("Daily idea limit reached.")
        return []
    client = genai.Client(vertexai=True, project=settings.project, location=settings.location)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=CREATIVE_BRIEF + f"\nCreate exactly {count} distinct concepts. Avoid repeating recent ideas.",
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.9),
    )
    payload = json.loads(response.text)
    created = []
    day = date.today().strftime("%Y%m%d")
    for item in payload.get("ideas", [])[:count]:
        seq = count_today("idea") + 1
        idea_id = f"mw_{day}_{seq:03d}"
        obj = {"id": idea_id, "created_date": date.today().isoformat(),
               "status": "idea", "approval": "not_generated", **item}
        write_json(settings.output / "ideas" / f"{idea_id}.json", obj)
        record("idea", idea_id)
        created.append(obj)
        log.info("Created %s — %s", idea_id, obj["title"])
    return created
