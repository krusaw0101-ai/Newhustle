# Miniature Worlds Studio — Ubuntu starter project

A local Python pipeline for **2 Shorts/day initially**:
1. Generate concepts and prompts with Gemini.
2. Generate reference images.
3. Manually approve/reject each image.
4. Generate an 8-second vertical image-to-video clip with Veo 3.1.
5. Normalize/check the MP4 with FFmpeg/ffprobe.
6. Upload to YouTube as **private** for your review. The code never publishes publicly.

## Requirements
- Ubuntu 22.04+
- Python 3.10+
- FFmpeg and ffprobe
- Google Cloud project with billing and Vertex AI API enabled
- Veo 3.1 model access in a supported location for your project
- YouTube Data API v3 + OAuth Desktop credentials

## Install
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip ffmpeg
cd miniature_worlds
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

## Google Cloud / Veo setup
1. Create/select a Google Cloud project and enable billing.
2. Enable Vertex AI API.
3. Check Veo 3.1 access and region availability for your project. `us-central1` is a documented Vertex AI Veo location; availability and quotas can vary.
4. Install Google Cloud CLI, then:
```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud auth application-default login
```
5. Set `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` in `.env`.
6. Default models: `veo-3.1-generate-001` and `gemini-2.5-flash-image`. Change them if your project has different model availability.

The code uses Google Gen AI Python SDK with Vertex AI and Application Default Credentials (ADC), not a hard-coded API key.

## Image generation + manual approval
```bash
python main.py ideas --count 2
python main.py images --limit 2
python main.py list
```
Open the generated PNGs under `output/reference_images/`. Approve individually:
```bash
python main.py approve --id mw_YYYYMMDD_001
```
Or reject:
```bash
python main.py reject --id mw_YYYYMMDD_001
```
Use the actual ID shown by `python main.py list`.

## Video generation + private upload
```bash
python main.py videos --limit 2
python main.py upload --limit 2
```
Video generation only processes manually approved images. YouTube upload only processes quality-checked MP4s and sets `privacyStatus=private`.

## YouTube OAuth setup
1. Enable **YouTube Data API v3** in Google Cloud Console.
2. Configure OAuth consent screen; add your Google account as a test user if the app is in Testing.
3. Create OAuth Client ID → Desktop app.
4. Download JSON to project root as `client_secrets.json`.
5. Run `python main.py upload`. First run opens browser consent and writes `token.json`.
6. Keep both files private; `.gitignore` excludes them.

## Cost controls
The app does not hard-code Google prices. Before generation, set `ESTIMATED_IMAGE_COST_USD` and `ESTIMATED_VIDEO_COST_USD` using current pricing for your model, region and account. Set `MAX_DAILY_SPEND_USD` as your ceiling. These are estimates, not billing meters. Configure Google Cloud budgets and billing alerts too. Local controls cannot account for usage outside this app.
Default limits: 4 images/day, 2 Veo generations/day, 3 video attempts/day. `ALLOW_UNPRICED_GENERATION=false` blocks paid generation until estimates are configured. Do not enable unpriced mode unless you knowingly accept weaker cost protection.

## Troubleshooting
- Vertex 403: verify billing, API enablement, ADC identity and IAM permissions.
- Model/region error: verify model ID and project-specific region availability.
- Image response without image: check image model access and update `google-genai`.
- YouTube 403: verify API enablement, OAuth consent, test-user status and `youtube.upload` scope.
- FFmpeg missing: `sudo apt install ffmpeg`.

## Notes
This is a local starter pipeline with a human approval gate, bounded retries, a SQLite spend/counter ledger and private uploads. Inspect every generated video before making it public. A local spend estimate is not a guarantee of the final invoice.
