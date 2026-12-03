# Reception-Aware Selective Cloud Segmentation — Educational Video

This directory contains the Manim Community Edition source code, narration script, synchronized TTS audio, subtitles, and rendered 1080p30 MP4 for the 180-second (3-minute) educational walkthrough of:

> **“Pre-Inference Abstention: Reception-Aware Selective Cloud Detection in Meteor LRPT Imagery.”**

## Deliverables

- `reception_aware_clouds.py` — Complete, self-contained Manim CE script (10 scenes × 18s = 180s, 1920 × 1080, 30 FPS).
- `narration.md` — Full English narration script with scene timestamps (`00:00`–`03:00`).
- `reception_aware_clouds.srt` — Synchronized SubRip subtitle file.
- `audio/scene_01.wav` … `audio/scene_10.wav` — Generated English narration audio clips (macOS `say` voice `Samantha`, `-r 165`).
- `reception_aware_clouds.mp4` — Rendered 1080p30 video with synchronized narration audio.
- `requirements.txt` — Python dependencies (`manim`, `pillow`, `numpy`).
- `assets/orbit_mcir_scan_original.png` — Preserved original Meteor M2-4 scan-overlay composite (`2026-11-21 03:00 AM PHT`, `66.9°` peak elevation).
- `assets/orbit_mcir_panel.png` — Aspect-ratio-preserved copy of the scan-overlay image used in the video.

## Prerequisites

1. **Python 3.12+** with Manim Community Edition (`pip install -r requirements.txt`).
2. **LaTeX** (e.g., MacTeX / BasicTeX with `amsmath`, `amssymb`) for `MathTex` equations.
3. **FFmpeg / FFprobe** for video encoding, audio mixing, and duration verification.
4. **Cairo / Pango** system libraries (required by Manim).

## Rendering Commands

Activate the virtual environment and render at 1080p, 30 FPS:

```bash
source .venv/bin/activate
manim -qh --fps 30 reception_aware_clouds.py ReceptionAwareCloudsVideo
```

To override the satellite image path:

```bash
THESIS_SAT_IMAGE=/path/to/image.png manim -qh --fps 30 reception_aware_clouds.py ReceptionAwareCloudsVideo
```

## Scientific & Illustrative Notes

- **Motivating observation only:** The Meteor M2-4 pass (`2026-11-21 03:00 AM PHT`, `66.9°` peak elevation) is used strictly as a motivating example. No cloud percentages, packet-loss statistics, model accuracies, calibrated probabilities, or measured landmark alignments are claimed for this pass.
- **Illustrative elements:** All segmentation overlays, 10×10 teaching grids, compact U-Net schematics, and risk–coverage curves are explicitly labeled as illustrative or hypothetical. No trained model is required to render this video.
- **Scientific inputs:** Actual model development uses consistently decoded scientific image channels and available reception metadata rather than website screenshots with map/label overlays.
