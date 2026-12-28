# social-video-create

A modular **5-sub-skill + 1-orchestrator** agent skill suite and production reference workspace for brainstorming, storyboarding, voicing, and rendering high-craft social motion videos — powered by **local VieNeu-TTS v3 Turbo (`Đức Trí`)** for natural Southern Vietnamese + English narration, deterministic HTML/Playwright virtual-clock animation (`window.__seekToTime`), and multi-layer automated QA.

## Architecture

Composes directly with existing installed skills (`/share-your-thought` for narrative structuring and `/product-designer` for UI/icon/virtual-clock craft — zero rule duplication):

| Skill | Path | Role |
| :--- | :--- | :--- |
| **★ `video-production-orchestrator`** | `skills/video-production-orchestrator/` | End-to-end step-by-step coordinator (`act1_proof_first` default, 5 Human Gates, `--verify-downstream` chained validator). |
| **1. `video-shot-script`** | `skills/video-shot-script/` | Converts an approved `/share-your-thought` story into an Act/Shot script with 1-to-1 Challenge↔Action audit, empathy beats, and dual `displayText` vs VieNeu-TTS `Đức Trí` phonetic `ttsText`/`ttsStyle`. |
| **2. `video-visual-assets`** | `skills/video-visual-assets/` | Brand/UI & motion ref dissection, asset decomposition before storyboarding, flood-fill alpha cutout cleanup (`cutout_alpha_clean.py`), and 2× DPR live UI capture with CSS health & DOM landmark measurement (`capture_web_ref.py`). |
| **3. `video-static-storyboard`** | `skills/video-static-storyboard/` | Act-by-Act static `1920×1080` storyboards built from real Stage 2 assets under `/product-designer` + Brand/UI Ref Override (`render_storyboard_pngs.py`). |
| **4. `video-voice-score`** | `skills/video-voice-score/` | Bilingual VI+EN voiceover strictly via local offline **VieNeu-TTS v3 Turbo** (`Đức Trí`, `/Users/apple/.local/share/vieneu-tts-venv`), per-shot WAV cache, mandatory listening audit, pause detection (`full_timing.json`), dynamic 3-phase score + Hard Silence Drop + `-16 LUFS` mastering. |
| **5. `video-motion-render-qa`** | `skills/video-motion-render-qa/` | Deterministic `window.__seekToTime(t)` HTML engine → fast native `30fps` H.264+AAC MP4 (`render_motion_mp4.py`), custom playback speed variants from slow to fast (`--speed 0.25..4.0` via chained `atempo` keeping `1.0x` untouched), and 3-layer QA (`ffmpeg -v error`, `ebur128`, 16-frame contact sheet + full-res spot-check pixel audit). |

## Install Skills Globally

```bash
cp -R skills/* ~/.gemini/config/skills/
```

### Prerequisites
- **Node.js 18+** (for Hard Gate validators `verify_*.mjs`)
- **Python 3.10+** + `pip install -r requirements.txt` + `playwright install chromium`
- **FFmpeg / FFprobe** (`brew install ffmpeg`)
- **VieNeu-TTS v3 Turbo runtime** (local offline ONNX CPU venv at `/Users/apple/.local/share/vieneu-tts-venv`, default voice `Đức Trí`)

## Workspace Structure

```text
social-video-create/
├── knowledge/                       # Shared domain knowledge packs (product-intro-video)
├── skills/                          # Modular 6-skill video production suite
└── projects/                        # Isolated folder per video case
    ├── dsn-roastery-story/          # Legacy reference case: 3-Act (11-shot) Nhà Rang DSN + 30s Career Day
    ├── every-half-story/            # Active reference case: 4-Act (11-shot) Every Half (VieNeu-TTS Đức Trí, 9:16)
    ├── service-blueprint-demo/      # Reference case: Service Blueprint interactive demo video
    └── <your-new-case-slug>/        # Create new cases here via init_video_project.mjs
```

### Start a New Video Case

```bash
node skills/video-production-orchestrator/scripts/init_video_project.mjs \
  --dir "projects/<new-case-slug>" --slug "<new-case-slug>"
```

## Included Reference Project: DSN Roastery Case Study

`projects/dsn-roastery-story/` contains the full working reference implementation of the 3-Act (11-shot) **Nhà Rang DSN Service Blueprint** motion video:
- **Storyboards**: `act1-storyboard.html`, `act2-storyboard.html`, `act3-storyboard.html` + `act*-storyboard-board.png`
- **Audio & Score Builder**: `build_full_audio.py` + `assets/full_audio_bodi/full_timing.json`
- **Deterministic Motion Engine**: `full-video.html` (open in browser for interactive scrubbing, or render headless via `?export=1`)
- **Native 30fps Renderer**: `render_full.py` (`--speed 1.0` default, or e.g. `--speed 1.15`)
- **Visual Proofs**: `full-contact-sheet.png`, `full-contact-sheet-x1.15.png`

> Note: Rendered `.mp4` and `.wav` binaries are excluded via `.gitignore` to keep the repository lightweight. Re-generate locally anytime with:
> ```bash
> cd projects/dsn-roastery-story
> python3 build_full_audio.py
> python3 render_full.py --speed 1.0
> python3 render_full.py --speed 1.15
> ```
