# Demo video scripts

Thai companion: `README.th.md`

These scripts record the Formula Ultimate Workbench demo video with
Playwright and add an English voice-over from ElevenLabs. They are tooling
for the hackathon video, not product code or tests. Everything they write
goes to the gitignored `artifacts/demo-video/` folder.

| File | What it does |
|---|---|
| `demo.config.ts` | Playwright config: Edge headless, 1440x900, video on, its own server on `127.0.0.1:8791` with the fake assistant provider |
| `demo.spec.ts` | the scenes, captions, highlight rings and title cards; writes `scenes.json` with each scene's narration and timing, and the idle waits to cut |
| `make_voiceover.py` | one ElevenLabs clip per scene, cuts the idle waits, mixes the voice at each scene start and writes an MP4 |

## Record

1. Build the UI and copy it to the snapshot folder the config serves:

   ```powershell
   npm --prefix ui run build
   Copy-Item -Recurse ui/dist artifacts/demo-video/dist
   ```

2. Let Node find `@playwright/test` from this folder (once):

   ```powershell
   New-Item -ItemType Junction scripts/demo_video/node_modules -Target ui/node_modules
   ```

3. Record. `DEMO_MODE=full` gives the long version (concept, architecture,
   vehicle chapter); anything else gives the short backup version.
   `DEMO_SRC` can point the server at another source tree (default `src`).

   ```powershell
   cd ui; $env:DEMO_MODE='full'; npx playwright test --config ../scripts/demo_video/demo.config.ts
   ```

   Remove `artifacts/demo-video/data` first for a clean run history.
   Playwright's video needs its own ffmpeg build (`npx playwright install ffmpeg`).

4. Add the voice-over. The key is read from the environment only; it is never
   written to a file or printed.

   ```powershell
   $env:ELEVENLABS_API_KEY='<your key>'; python scripts/demo_video/make_voiceover.py <video.webm> artifacts/demo-video/out/scenes.json artifacts/demo-video/out/demo.mp4
   ```

   `ffmpeg` and `ffprobe` must be on PATH. Voice clips are cached in
   `artifacts/demo-video/out/voice/`; delete it when the narration changes.

## Limits

The video shows Level-0 synthetic results only. The demo uses the fake
assistant provider, so the AI answers in the video are scripted, while the
tool calls and runs they start are real.
