# Group 6 — Undergraduate CS Thesis Repository

**Working Title:** *Pre-Inference Abstention: Reception-Aware Selective Cloud Detection in Meteor LRPT Satellite Imagery*  
**Institution:** Polytechnic University of the Philippines (PUP) — BS Computer Science  
**Team:** Group 6  
**Live Station Archive:** https://orbit.adrielmagalona.com/

---

## Folder Structure

```text
thesis/
├── README.md                              # Master guide (you are here)
├── docs/
│   ├── 01_THESIS_BLUEPRINT.md             # Full problem, RQs, gaps, architecture, guardrails & roadmap
│   ├── 02_LITERATURE_REVIEW.md            # Verified papers, literature matrix & gap synthesis
│   ├── 03_METHODOLOGY_AND_EXPERIMENTS.md  # Exact pipeline, fault injection, baselines & metrics
│   └── 04_DEFENSE_QA_AND_GLOSSARY.md      # Beginner glossary + 11 Taglish defense Q&As
├── proposal_latex/
│   ├── proposal.tex                       # Starter LaTeX thesis proposal manuscript (Chapters 1–3)
│   ├── proposal.pdf                       # Compiled proposal PDF
│   └── references.bib                     # Verified BibTeX citations
├── slides/
│   ├── thesis_proposal_slides.tex         # 16-slide Beamer presentation source
│   ├── thesis_proposal_slides.pdf         # Compiled 16-slide presentation PDF
│   ├── taglish_script_and_qa.tex          # Taglish script + per-slide explanations + Q&A + papers
│   ├── taglish_script_and_qa.pdf          # Compiled Taglish script & defense guide PDF
│   ├── assets/                            # Real Meteor M2-4 pass & ground station hardware photos
│   └── PitchPlayer_Deck/                  # 1920x1080 PNGs (01–16.png) + 3-min video (17.mp4)
└── video/
    ├── reception_aware_clouds.py          # 180-second Manim CE explainer source code
    ├── reception_aware_clouds.mp4         # Rendered 1080p30 explainer video with Samantha TTS
    ├── narration.md                       # Timestamped narration script
    ├── reception_aware_clouds.srt         # SubRip subtitle file
    ├── requirements.txt                   # Manim Python dependencies
    ├── audio/                             # Per-scene WAV narration clips (scene_01–10.wav)
    └── assets/                            # Reference satellite pass asset
```

---

## Quick Rebuild Commands

- **Compile LaTeX Thesis Proposal:**
  ```bash
  cd proposal_latex
  pdflatex proposal.tex && bibtex proposal && pdflatex proposal.tex && pdflatex proposal.tex
  ```
- **Compile Presentation Slides:**
  ```bash
  cd slides
  pdflatex thesis_proposal_slides.tex && pdflatex thesis_proposal_slides.tex
  ```
- **Compile Taglish Script & Defense Guide:**
  ```bash
  cd slides
  pdflatex taglish_script_and_qa.tex
  ```
- **Re-render 3-Minute Explainer Video (Manim CE):**
  ```bash
  cd video
  manim -qh --fps 30 reception_aware_clouds.py ReceptionAwareCloudsVideo
  ```
