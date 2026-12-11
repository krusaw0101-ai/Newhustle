import time
from pathlib import Path
from google import genai
from google.genai import types
from config.settings import settings
from common import read_json, write_json, logger, count_today, record, reserve_spend

log = logger(__name__)

def generate_approved(limit=2):
    if not settings.project:
        raise RuntimeError("Set GOOGLE_CLOUD_PROJECT in .env.")
    if settings.duration not in (4, 6, 8):
        raise ValueError("Veo 3.1 supports 4, 6 or 8 second clips in this workflow.")
    available = min(settings.max_videos - count_today("video"),
                    settings.max_attempts - count_today("video_attempt"), limit)
    if available <= 0:
        log.info("Daily video or attempt cap reached.")
        return []
    client = genai.Client(vertexai=True, project=settings.project, location=settings.location)
    outputs = []
    for p in sorted((settings.output / "ideas").glob("*.json")):
        idea = read_json(p)
        if idea.get("approval") != "approved" or idea.get("status") != "approved":
            continue
        raw_path = settings.output / "generated_videos" / f"{idea['id']}.mp4"
        if raw_path.exists():
            continue
        if len(outputs) >= available:
            break
        attempt_id = f"{idea['id']}_try_{count_today('video_attempt')+1}"
        reserve_spend("video", attempt_id, settings.video_cost)
        record("video_attempt", attempt_id)
        image_path = Path(idea["reference_image"])
        if not image_path.exists():
            raise FileNotFoundError(image_path)
        image = types.Image.from_file(location=str(image_path))
        prompt = (idea["video_prompt"] + "\nPreserve the reference image's miniature-world design, materials and layout. "
                  "One continuous macro camera move, natural tiny-worker movement, clear action in first second, "
                  "satisfying final composition, no cuts, no text, no logos, no morphing or duplicated people.")
        operation = client.models.generate_videos(
            model=settings.veo_model,
            source=types.GenerateVideosSource(prompt=prompt, image=image),
            config=types.GenerateVideosConfig(
                number_of_videos=1, duration_seconds=settings.duration,
                aspect_ratio=settings.aspect, resolution=settings.resolution,
                enhance_prompt=True,
                negative_prompt=idea.get("negative_prompt", "blurry, text, watermark, distorted workers"),
                output_gcs_uri=f"gs://{settings.storage_bucket}/veo-output/",
            ),
        )
        start = time.monotonic()
        while not operation.done:
            if time.monotonic() - start > settings.timeout:
                raise TimeoutError(f"Veo generation timed out for {idea['id']}.")
            time.sleep(settings.poll_seconds)
            operation = client.operations.get(operation)
        if not operation.response or not operation.response.generated_videos:
            raise RuntimeError(f"No generated video returned for {idea['id']}: {operation}")
        video = operation.response.generated_videos[0].video
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        if video.video_bytes:
            raw_path.write_bytes(video.video_bytes)
        elif video.uri and video.uri.startswith("gs://"):
            from google.cloud import storage
            bucket_name, blob_name = video.uri[5:].split("/", 1)
            storage_client = storage.Client(project=settings.project)
            storage_client.bucket(bucket_name).blob(blob_name).download_to_filename(str(raw_path))
        else:
            raise RuntimeError(f"Veo returned no downloadable video bytes or GCS URI: {video}")
        idea.update({"status": "video_generated", "generated_video": str(raw_path)})
        write_json(p, idea)
        record("video", idea["id"])
        outputs.append(str(raw_path))
        log.info("Veo video saved: %s", raw_path)
    return outputs
