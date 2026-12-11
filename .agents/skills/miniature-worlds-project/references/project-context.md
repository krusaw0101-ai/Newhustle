# Miniature Worlds Studio: project context

Last inspected: 2026-12-12. This document records details verified in the repository. Anything not verifiable without reading secrets is explicitly marked unknown.

## Purpose and environment

Miniature Worlds Studio is a local Python pipeline for producing automated YouTube Shorts. The README describes an initial target of two Shorts per day, with a human approval step for reference images and private YouTube uploads for review. The user has specified PrettyUnreal as the channel creative direction for the permanent MINIATURE VIDEO IDEA GENERATOR feature: realistic miniature recreations of real human activities, professions, industries, and everyday processes. Existing repository files and demo assets still use Miniature Worlds branding; do not assume they have been renamed or that the publishing account/configuration is PrettyUnreal.

### MINIATURE VIDEO IDEA GENERATOR

This permanent creative feature generates original, short-video ideas grounded in real activities people perform. Concepts use realistic miniature workers, tools, machinery, and equipment; show a process from action to outcome; and aim for an immediate visual hook and satisfying ending. Favor unusual, visually engaging, technically feasible processes. Avoid generic fantasy and arbitrary AI concepts.

The idea pool covers: construction and engineering; farming and agriculture; food preparation and manufacturing; repair and restoration; transportation and logistics; emergency services and rescue; mining and excavation; cleaning and maintenance; traditional crafts and professions; unusual industrial processes; underwater operations; and scientific and technical activities.

On an idea request, the skill returns 20 ranked ideas in a table with: idea number, video title, real-world activity, miniature representation, visual hook, why viewers might watch, and suggested video duration. Rank by combined creative potential, visual appeal, and feasibility. Ideas should fit short AI video generation; the verified template uses an 8-second, 9:16, 720p Veo clip.

On selection, the skill prepares a scene concept, a detailed reference-image prompt, and a shot-by-shot video plan for review. Idea selection is not permission for paid generation: wait for explicit user approval before image/video generation, then use the existing project workflow.

For non-repetition, read `references/decisions-and-progress.md` and inspect `output/ideas/` records when available. Log every proposed idea batch, selected idea, and completed video in the progress file with a status. Treat the history as durable across sessions. Existing historical/demo concepts also count as prior ideas to avoid repeating.

- Target environment documented by the project: Ubuntu 22.04 or newer, Python 3.10 or newer, FFmpeg and ffprobe.
- A local virtual environment exists at `miniature_worlds/.venv/` (Python 3.10 site-packages are present).
- Python dependencies are listed in `requirements.txt`; FFmpeg is an OS dependency.
- A `.env` file exists, but its contents were deliberately not read. Effective live values for project ID, location, bucket, limits, estimates, and paths are therefore **unknown** here.

## Architecture and workflow

`main.py` provides these CLI commands: `ideas`, `images`, `approve`, `reject`, `videos`, `upload`, and `list`.

1. **Ideas:** `idea_engine/generate_ideas.py` calls Gemini through Vertex AI and writes JSON records under `output/ideas/`.
2. **Reference images:** `image_engine/generate_reference.py` makes images for ideas, stores PNGs under `output/reference_images/`, and marks them pending approval.
3. **Manual approval:** `image_engine/approval.py` changes the idea's approval and status. Video generation only selects ideas marked approved.
4. **Video generation:** `video_engine/generate_video.py` asks Veo for an image-conditioned clip and saves it under `output/generated_videos/`. It currently expects an output GCS bucket for the Veo operation.
5. **Rendering:** `editing/render_final.py` uses FFmpeg to scale/pad the clip to 1080x1920 H.264 MP4 and stores it under `output/approved_videos/`. Despite the directory name, this step does not itself request a human video approval.
6. **Quality check and publishing:** `quality/check_video.py` checks file size, duration (4–10 seconds), and portrait video dimensions. `publishing/youtube_upload.py` requires a passing check, then sets `privacyStatus` to `private`. Upload is initiated by the CLI `upload` command.
7. **Status report:** `analytics/report.py` lists ID, title, status, image approval, and YouTube video ID.

`common.py` provides JSON helpers, logging, SQLite counters and estimated-spend reservations, and bounded retry support. `config/settings.py` loads `.env`, resolves paths relative to the project, and creates output/log/database parent directories.

## Cloud and model configuration

The README and `.env.example` describe Vertex AI with Application Default Credentials (ADC), not a hard-coded API key. The documented setup enables Vertex AI and billing, selects a supported location, and authenticates with `gcloud`.

| Setting | Verified template/default | Effective live value |
| --- | --- | --- |
| Google Cloud project | `GOOGLE_CLOUD_PROJECT=your-google-cloud-project-id` placeholder | Unknown; `.env` not read |
| Vertex location | `us-central1` | Unknown; `.env` not read |
| Image model | `gemini-2.5-flash-image` | Unknown; `.env` not read |
| Veo model | `veo-3.1-generate-001` | Unknown; `.env` not read |
| GCS bucket | Code expects `GOOGLE_CLOUD_STORAGE_BUCKET`; no value is present in `.env.example` | Unknown; `.env` not read |
| Idea model | Code currently hard-codes `gemini-2.5-flash` | Verified from source |

Video template settings are 8 seconds, 9:16 aspect ratio, and 720p. Image template settings are 9:16 and 1K. Veo operation polling defaults to 20 seconds and times out after 1800 seconds.

## Daily and estimated-spending controls

The values below are verified defaults in `.env.example` and `config/settings.py`, not verified live settings:

- Ideas: maximum 10 per day.
- Reference images: maximum 4 per day.
- Veo generations: maximum 2 per day.
- Video attempts: maximum 3 per day.
- Estimated spend ceiling: USD 5.00 per day.
- Image/video cost estimates are blank in the example configuration. `ALLOW_UNPRICED_GENERATION` defaults to `false`, so paid image/video generation is blocked until estimates are provided, unless that safeguard is explicitly disabled.
- The estimate ledger and counters are stored in `state/pipeline.sqlite3`. These are local estimates and limits, not a billing meter or a limit on external use of the cloud project. The README recommends configuring Google Cloud budgets and alerts too.

## Project files and responsibilities

- `README.md`: setup, workflow, cloud/OAuth configuration, costs, and troubleshooting.
- `main.py`: command-line entry point and stage dispatch.
- `config/settings.py`: environment-backed settings and paths.
- `common.py`: logging, JSON I/O, SQLite counters/spend ledger, retry helper.
- `idea_engine/generate_ideas.py`: Gemini concept generation and idea JSON creation.
- `image_engine/generate_reference.py`: Vertex image generation and pending-approval state.
- `image_engine/approval.py`: manual image approval/rejection state.
- `video_engine/generate_video.py`: Veo image-to-video generation and local raw MP4 download.
- `editing/render_final.py`: FFmpeg final MP4 normalization.
- `quality/check_video.py`: ffprobe-based structural checks.
- `publishing/youtube_upload.py`: OAuth client and quality-gated private YouTube upload.
- `analytics/report.py`: local status listing.
- `requirements.txt`: Python dependencies.
- `.env.example`: non-secret configuration template. Never copy secrets from `.env` into documentation.

## Known demo and output locations

The Chocolate Waterfall Factory demo is present. Its idea record is `output/ideas/mw_demo_chocolate.json`; its reference image is also in `assets/references/chocolate_waterfall_factory.png` and `output/reference_images/mw_demo_chocolate.png`. The record names the title, premise, prompts, and tags and has status `ready_for_private_upload` with image approval `approved`.

At inspection, these generated demo files existed:

- Raw video: `output/generated_videos/mw_demo_chocolate.mp4`
- Rendered video: `output/approved_videos/mw_demo_chocolate_short.mp4`
- Demo idea record: `output/ideas/mw_demo_chocolate.json`
- Reference image: `output/reference_images/mw_demo_chocolate.png`
- Shared reference asset: `assets/references/chocolate_waterfall_factory.png`
- Runtime state: `state/pipeline.sqlite3`
- Log file: `logs/pipeline.log`

Presence of artifacts verifies that files exist; it does not by itself establish when or how they were generated or uploaded. The project data and `.env` were not inspected for YouTube IDs, cloud identifiers, secrets, or live settings.

## Non-negotiable project rules

- YouTube uploads stay private, and an upload requires the user's explicit permission.
- Paid image or video generation requires the user's explicit instruction.
- Never expose `.env`, credentials, OAuth tokens, or secrets.
- Never delete or overwrite existing approved videos.
- Preserve working functionality and verify claimed completion.
- Do not fill unknown configuration or history with guesses.
