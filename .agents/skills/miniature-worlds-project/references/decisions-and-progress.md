# Miniature Worlds Studio: decisions and progress

Last inspected: 2026-12-12. This is a repository inspection snapshot, not a claim that the live cloud configuration or end-to-end pipeline was exercised.

## Agreed decisions and requirements

- The project automates Miniature Worlds YouTube Shorts production, with a target starting cadence of two Shorts per day (README).
- The pipeline uses idea generation, reference image generation, manual image approval, Veo video generation, FFmpeg rendering, quality checks, and YouTube upload.
- Shorts use 8-second, vertical 9:16, 720p generation settings in the example configuration.
- YouTube uploads must remain private. The user must explicitly permit each upload action.
- Do not generate paid images or videos without the user's explicit instruction.
- Never expose `.env`, credentials, OAuth tokens, or secrets.
- Never delete or overwrite existing approved videos.
- Preserve working behavior; make changes incrementally and verify them.
- Update this file and `project-context.md` when important configuration, project decisions, bugs, or milestones change. Unknowns must remain marked unknown.
- Permanent feature **MINIATURE VIDEO IDEA GENERATOR**: for PrettyUnreal, propose original, realistic miniature recreations of real human activities; return 20 ranked ideas in the specified table when asked; avoid repeats using the history below; and develop selected ideas into a scene concept, image prompt, and shot plan. Selection alone never authorizes paid generation.
- Use the 12 categories listed in `project-context.md`. Keep the creative ideas distinct from the existing Miniature Worlds code and publishing identity until the user requests a branding/configuration change.
- Local Git author identity for this project is configured as `Newhustle` / `krusaw0101@gmail.com` (user provided).

## Successfully completed / verified present

- The Python pipeline structure, CLI, module implementations, README, dependency list, and `.env.example` are present.
- The local `.venv` directory exists.
- The `output`, `state`, and `logs` directories exist, with a SQLite state database and pipeline log file.
- The Chocolate Waterfall Factory demo record, reference images, raw MP4, and rendered MP4 exist. The demo record is marked `ready_for_private_upload` and image approval `approved`.
- `youtube_upload.py` sets `privacyStatus` to `private`, and it runs the quality check before upload.
- During initial skill creation, no application code was changed. No tests, paid API calls, media generation, or uploads were run.
- The permanent MINIATURE VIDEO IDEA GENERATOR specification is now part of the skill and project context. No ideas, images, or videos were generated during this documentation update.
- A dedicated local Git repository now exists in `miniature_worlds/` on branch `master`, with the author identity recorded above. It has no commits or remote configured; project files remain uncommitted.

The `.env` contents, database contents, and log contents were not read. The presence of a rendered demo does not establish that its quality was independently checked or that it was uploaded.

## Current configuration snapshot

Only the checked-in template and source defaults are verified. The actual `.env` exists but was not read to avoid exposing secrets; its effective settings are unknown.

- Cloud template: Vertex AI via ADC; location template `us-central1`.
- Template model IDs: image `gemini-2.5-flash-image`; Veo `veo-3.1-generate-001`; idea generation source hard-codes `gemini-2.5-flash`.
- The source reads `GOOGLE_CLOUD_STORAGE_BUCKET` for Veo output. The setting is absent from `.env.example`, and its live value is unknown.
- Video defaults: 8 seconds, 9:16, 720p.
- Template caps: 10 ideas, 4 image generations, 2 Veo generations, 3 video attempts each day.
- Template estimated spend ceiling: USD 5/day. Per-image and per-video estimates are blank; unpriced generation is disabled by default.
- Actual model access, project ID, bucket, billing, IAM, OAuth readiness, live cost estimates, and current spend are unknown.

## Bugs and risks found by source inspection

Priority reflects safety and ability to run the documented workflow; none of these were changed in this documentation-only task.

1. **High — final rendering can overwrite an existing file.** `editing/render_final.py` passes FFmpeg `-y` and writes deterministic names under `output/approved_videos/`. This conflicts with the requirement never to overwrite existing approved videos. Add a no-overwrite guard before rendering and preserve existing artifacts.
2. **High — CLI upload has no explicit interactive permission gate.** `main.py upload` invokes the upload function directly. Although the request body fixes privacy to `private`, executing the command uploads. The user requires explicit permission before every upload; the operator must not run it without that permission, and the implementation should make that boundary hard to bypass accidentally.
3. **High — paid-generation authorization is not enforced by the code.** Image/video commands can make paid calls when configured estimates and credentials allow. Before running either, require the user's explicit instruction; consider adding an explicit execution-time confirmation/authorization guard.
4. **Medium — GCS bucket setup is incomplete in the template.** `settings.py` reads `GOOGLE_CLOUD_STORAGE_BUCKET`, and Veo builds a `gs://{bucket}/veo-output/` URI, but `.env.example` omits the bucket variable and generation does not validate it before the API call.
5. **Medium — render completion is treated as upload-ready without an independent video approval step.** The code performs structural checks at upload time, but no command asks the user to review/approve the rendered video. Confirm the intended review gate before changing this workflow.
6. **Medium — idea generation is not covered by cost reservation.** It calls a Vertex model but only image/video reservations are implemented. Clarify desired idea-generation spending controls and, if needed, account for it in estimates and daily caps.
7. **Low — configured model choice does not govern idea generation.** The configured `IMAGE_MODEL` is used for images, while idea generation hard-codes `gemini-2.5-flash`; no `IDEA_MODEL` setting is exposed.

## Failed attempts and historical evidence

- The `generate_video.py.bak` and `.bak2` snapshots use older SDK download calls (`client.files.download` / `video.save`). Their embedded error text says the installed SDK did not expose `video.save()`. The current source instead handles `video.video_bytes` or downloads a returned `gs://` URI. The checked-in backups are evidence of an earlier implementation path; there is no inspected run log proving the exact failure or when it happened.
- A later source difference adds the GCS output URI. The actual bucket value and whether the current route works in the live project remain unknown because `.env` and cloud services were not inspected or exercised.
- No other failed attempts were verified from permitted, non-secret evidence.

## Idea history and completed video record

Maintain this section whenever a 20-idea batch is proposed, the user selects or rejects an idea, or a video is completed. Record all proposed ideas (including unselected suggestions) to prevent future repetition. Use statuses such as `proposed`, `selected`, `in production`, `completed locally`, `uploaded privately`, `rejected`, or `abandoned`; do not imply publication unless verified. Include each idea's number, title, and real-world activity. Keep completed video paths or IDs when known, without exposing secrets.

### Prior concept / demo anchor

| Date or ID | Title | Real-world activity | Status / evidence |
| --- | --- | --- | --- |
| `mw_demo_chocolate` (existing demo; date unknown) | Chocolate Waterfall Factory | Chocolate preparation/manufacturing, represented with a stylized waterfall-factory premise | Existing idea JSON, reference image, raw MP4, and rendered MP4 are present locally. Record marks it approved and ready for private upload; user selection, quality review, and YouTube publication are not verified. Treat this concept as prior work and do not repeat it. |

### Generated idea batches

No MINIATURE VIDEO IDEA GENERATOR batch has been proposed yet. Add all 20 ideas from each future batch here, including date, idea number, title, activity, and current status.

### User-selected ideas

No user-selected idea from the new generator has been recorded yet. Add selection date and development/production status when one is selected.

### Completed videos

The Chocolate Waterfall Factory demo is the only locally completed miniature-world video currently verified by artifact presence (`output/generated_videos/mw_demo_chocolate.mp4` and `output/approved_videos/mw_demo_chocolate_short.mp4`). Its completion date, user selection, quality review, and publishing status are unknown. Add each newly completed video here with its idea/title, completion date, and local path; track private upload status only when verified.

## Next planned work

1. Before any generation or publishing task, honor the explicit user-authorization rules. Keep all uploads private.
2. Fix the FFmpeg overwrite risk while preserving existing approved files; verify with a non-destructive test or dry-run approach.
3. Add clear preflight validation for required GCS configuration and document the bucket variable in the example configuration (code/config changes require a separate task).
4. Decide and implement a reliable explicit-permission gate for paid image/video calls and YouTube uploads.
5. Decide whether rendered videos need a separate manual review/approval stage before upload.
6. Decide whether idea-generation costs and a configurable idea model belong in the daily controls.
7. Verify the pipeline stage by stage using non-paid checks first. Paid generation and upload remain blocked until separately and explicitly instructed by the user.
