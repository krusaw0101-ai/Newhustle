from io import BytesIO
from pathlib import Path
from PIL import Image
from google import genai
from google.genai import types
from config.settings import settings
from common import read_json, write_json, logger, count_today, record, reserve_spend

log = logger(__name__)

def generate_pending(limit=2):
    if not settings.project:
        raise RuntimeError("Set GOOGLE_CLOUD_PROJECT in .env.")
    limit = min(limit, max(0, settings.max_images - count_today("image")))
    client = genai.Client(vertexai=True, project=settings.project, location=settings.location)
    made = []
    for p in sorted((settings.output / "ideas").glob("*.json")):
        idea = read_json(p)
        if idea.get("status") != "idea" or len(made) >= limit:
            continue
        reserve_spend("image", idea["id"], settings.image_cost)
        prompt = (idea["image_prompt"] + "\nPortrait 9:16, no words, no labels, no watermark. "
                  "Photoreal macro diorama, clear scale cues, coherent tiny adult workers, crisp central subject.")
        response = client.models.generate_content(
            model=settings.image_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(aspect_ratio=settings.image_aspect, image_size=settings.image_size),
            ),
        )
        image_bytes = None
        for candidate in response.candidates or []:
            if candidate.content:
                for part in candidate.content.parts or []:
                    if getattr(part, "inline_data", None) and part.inline_data.data:
                        image_bytes = part.inline_data.data
                        break
        if not image_bytes:
            raise RuntimeError(f"No image returned for {idea['id']}. Check model access/response.")
        image_path = settings.output / "reference_images" / f"{idea['id']}.png"
        image_path.parent.mkdir(parents=True, exist_ok=True)
        Image.open(BytesIO(image_bytes)).convert("RGB").save(image_path)
        idea.update({"status": "pending_approval", "approval": "pending",
                     "reference_image": str(image_path), "image_model": settings.image_model})
        write_json(p, idea)
        record("image", idea["id"])
        made.append(str(image_path))
        log.info("Reference image ready for manual review: %s", image_path)
    return made
