# 01 — Thesis Blueprint & Core Knowledge Base

**Title:** *Pre-Inference Abstention: Reception-Aware Selective Cloud Detection in Meteor LRPT Satellite Imagery*  
**Group:** Group 6 (BS Computer Science, PUP)

---

## 1. Origin & Real-World Motivation

While participating in a satellite reception competition hosted by a Japanese organization (studying cloud separation across the Sierra Madre), our team built and operated a low-cost rooftop weather satellite receiving station in Metro Manila:

- **Hardware Chain:** V-Dipole Antenna on Mast → RTL-SDR Blog V3 (Software-Defined Radio) → Raspberry Pi inside a weatherproof junction box (records raw I/Q) → Computer running **SatDump** (decodes scanlines into weather imagery + reception metadata).
- **Live Station Archive:** https://orbit.adrielmagalona.com/
- **The Bottleneck We Hit:** Real-world 137.9 MHz LRPT broadcasts from Meteor M2-3 and M2-4 routinely suffer from radio interference, low elevation, and obstructions, leaving horizontal missing or corrupted scanlines inside decoded images.

Although this contest motivated the work and supplied real captures, **our CS thesis is general and NOT limited to the Sierra Madre or meteorology**—it solves a core Computer Science systems-and-ML problem: **Pre-Inference Abstention**.

---

## 2. Problem Statement

Standard pixel-level cloud classifiers assume every pixel in a satellite image is valid observation data. In low-cost LRPT receptions:

1. **Visual Ambiguity:** Missing radio scanlines often appear black or dark—visually similar to dark ocean or valid infrared surfaces. Unflagged dropouts can be misclassified as clear sky (or cloud), biasing cloud-cover estimates.
2. **Post-Inference Limitations:** Standard selective prediction checks model confidence *after* running inference. This still pays 100% of the compute cost on corrupted rows and can suffer from **confident mispredictions** when broken dark scanlines resemble valid dark ocean.
3. **Ignored Telemetry:** Existing ML pipelines discard cheap physical/decoder signals (sync loss, packet errors) that the decoding software (`SatDump`) already produces.

---

## 3. Research Questions & Research Gaps

### Main Research Question
> Can we use radio-decoder clues and simple row checks to **skip broken satellite lines before cloud detection runs**, so our model makes fewer mistakes at the same accepted coverage and finishes faster?

### Sub-Questions
1. Does skipping broken scanlines *before* prediction (pre-inference abstention) achieve lower error at the same accepted coverage than post-inference confidence filtering on corrupted LRPT passes?
2. How much CPU runtime and inference computation is saved by skipping corrupted scanlines before running the cloud classifier?

### Research Gaps Addressed
- **Gap 1:** Normal cloud detectors assume clean optical inputs and do not handle low-cost LRPT reception dropouts.
- **Gap 2:** Post-inference confidence filtering runs on every pixel (zero compute saved) and can be fooled by dark gaps.
- **Gap 3:** Existing satellite ML pipelines ignore cheap low-level decoder telemetry already available at reception time.

---

## 4. Proposed Architecture ("Gate Before You Predict")

```text
Decoded Channels + SatDump Telemetry
                │
                ▼
┌──────────────────────────────────────────┐
│      PRE-INFERENCE GATE  —  Fast O(N)    │
│  1. Decoder flags (sync/packet loss)     │
│  2. Row anomaly check (zero-var/glitch)  │
└───────────────┬──────────────────┬───────┘
                │ Clean scanline   │ Corrupted scanline
                ▼                  ▼
   ┌────────────────────────┐   ┌────────────────────────┐
   │ Lightweight Classifier │   │  Marked: UNKNOWN       │
   │ (RF / Logistic Reg.)   │   │  SKIPPED (0 ML compute)│
   │ 3×3 local features     │   └────────────────────────┘
   └────────────┬───────────┘
                ▼
   Cloud / Clear + Confidence
                │
                ▼
   Honest Output Report:
   • Observed Cloud Cover:  f_obs = C / (C + S)
   • Accepted Coverage:     (C + S) / N
   • Missing-Data Bounds:   [C / N,  (C + U) / N]
   • CPU Runtime & % Pixels Skipped
```

---

## 5. Mathematical Formulations

Let an image region contain $N = C + S + U$ equal-area pixels, where:
- $C$ = pixels classified as **Cloud** (accepted)
- $S$ = pixels classified as **Clear Sky** (accepted)
- $U$ = pixels marked **Unknown** (abstained / skipped)

1. **Observed Cloud Cover (stated denominator = observed pixels only):**
   $$f_{\mathrm{observed}} = \frac{C}{C + S}$$
2. **Deterministic Missing-Data Bounds (NOT a statistical confidence interval):**
   $$f_{\min} = \frac{C}{N}, \qquad f_{\max} = \frac{C + U}{N}$$
   - $f_{\min}$ assumes all $U$ unknown pixels are clear sky; $f_{\max}$ assumes all $U$ unknown pixels are cloudy.
3. **Accepted Coverage & Selective Risk:**
   $$\text{Coverage} = \frac{C + S}{N}, \qquad \text{Selective Risk} = \frac{\text{Incorrect Accepted Pixels}}{C + S}$$
4. **Compute-Skipping Ratio:**
   $$\text{Skipped Compute} = \frac{U_{\text{pre-gate}}}{N}$$

---

## 6. Scientific Guardrails (Non-Negotiable Rules)

1. **No screenshots for training:** Always train and test on consistently decoded scientific channels + SatDump metadata—never on website screenshots containing map/coastline/city-label overlays.
2. **Strict pass/date split:** Split Train, Validation, and Test strictly by **entire satellite pass / date** to prevent spatial data leakage.
3. **Dark ocean ≠ missing data:** Never classify pixels as missing purely because they are dark; use decoder validity flags supported by row-level anomaly inspection.
4. **Not every thin line is a gap:** Verify horizontal artifacts against decoder logs/row statistics rather than assuming all thin lines are dropouts.
5. **No invented numbers on real damaged passes:** On real corrupted passes where true sky behind a gap is unobserved, report observed cover, deterministic missing-data bounds, coverage, and runtime—never claim ground-truth accuracy behind unseen gaps.
6. **Honest Risk–Coverage comparison:** Always compare error at the **same accepted coverage** (rejecting 99% of pixels to get 0% error is not a valid improvement).

---

## 7. Real-World Applications

- **Direct:** Low-cost weather ground stations (schools, LGUs, disaster-monitoring units), CubeSat/edge onboard processing, and honest downstream cloud/climate studies.
- **Broader CS:** Any noisy sensor/ML pipeline using hardware flags to skip corrupted frames/windows before inference (CCTV/dashcams, IoT flood sensors, wearable medical monitors).

---

## 8. Roadmap to 4th Year

| Phase | Milestone | Key Deliverable |
| :--- | :--- | :--- |
| **Phase 1 (Proposal)** | Adviser approval & problem lock-in | Proposal PDF, 16-slide deck, 3-min explainer video |
| **Phase 2 (Data)** | Curate multi-station dataset (Group 6 + 4 partner stations) | Pass-split inventory, decoded channels, SatDump flags, human-reviewed clean labels |
| **Phase 3 (Implementation)** | Build Pre-Inference Gate + `scikit-learn` baselines + Fault Injector | Reproducible Python pipeline running on laptop CPU |
| **Phase 4 (Evaluation)** | Run controlled fault-injection sweeps (10/20/30%) + real-pass demos | Risk–Coverage curves, AURC, CPU runtime/skip tables, bounded real-pass outputs |
| **Phase 5 (Manuscript & Defense)** | Write final Chapters 1–5 + defense prep | Final thesis manuscript, open code repo, final defense |
