# 03 — Methodology & Experimental Protocol

This document specifies the exact reproducible engineering and experimental design for Group 6's thesis.

---

## 1. Data Sources & Collection

1. **Primary Station (Group 6, Metro Manila):**
   - Meteor M2-3 & M2-4 LRPT passes (`137.9 MHz`) recorded via Raspberry Pi + RTL-SDR Blog V3 and decoded with SatDump.
   - Public reception browser: https://orbit.adrielmagalona.com/
2. **Partner Stations:**
   - Additional Meteor LRPT passes from **4 other ground stations** in the WNI W×Bunka archive to ensure multi-station generalization.
3. **Inputs Used for Modeling (Strict Scientific Rule):**
   - Consistently decoded single-band / multi-band scientific channels (e.g., MSU-MR IR / visible channels).
   - Available SatDump reception/decoder validity metadata (sync-loss flags, packet/RS/Viterbi error indicators, timestamps).
   - **Never** train or evaluate on website screenshots containing coastline overlays or city labels.

---

## 2. Annotation & Pass-Level Split

- **4 Explicit Annotation Classes:**
  1. `Observed Cloud`
  2. `Observed Clear Sky`
  3. `Missing Observation` (confirmed reception dropout)
  4. `Ambiguous` (excluded from hard-label error calculation)
- **Strict Pass/Date Split (Anti-Leakage):**
  - Partition entire satellite passes by date into **Train**, **Validation**, and **Test**.
  - All crops/pixels from a given pass stay strictly in one split so adjacent pixels from the same weather system cannot leak between training and testing.

---

## 3. Pre-Inference Gate (O(N) Fast Check)

Before running the cloud classifier on any scanline $y$, evaluate two lightweight signals:

1. **Clue 1 — Decoder Telemetry Flag ($d_y \in \{0, 1\}$):**
   - Flagged `1` if SatDump / LRPT decoding metadata reports lost frame sync, uncorrectable packet errors, or missing scanline timestamps for row $y$.
2. **Clue 2 — Fast Row-Level Anomaly Check ($a_y \in \{0, 1\}$):**
   - Computes $O(W)$ row statistics across row width $W$:
     - Flat-lined / zero-variance fill row ($\text{Var}(I_y) \approx 0$ at fill value), or
     - Sharp abnormal horizontal glitch / row-discontinuity outside valid physical bounds.
   - *Safeguard:* Dark ocean rows have valid non-zero sensor noise and valid decoder sync, so they are **not** flagged.

**Pre-Inference Gate Decision:**
$$\text{If } (d_y = 1) \lor (a_y = 1) \;\Longrightarrow\; \text{mark entire scanline } y \text{ as } \texttt{UNKNOWN} \text{ and SKIP ML inference.}$$

---

## 4. Lightweight Base Cloud Classifier

For all scanlines that pass the Pre-Inference Gate:
- **Models:** `scikit-learn` **Random Forest** and **Logistic Regression** (CPU-only, trains in seconds).
- **Features per Clean Pixel $(x, y)$:**
  - Decoded channel intensities (e.g., IR / visible).
  - $3 \times 3$ local neighborhood mean, standard deviation, min, and max (captures local cloud texture vs. smooth ocean).
- **Outputs:** Predicted class (`Cloud` or `Clear`) + posterior probability / confidence score $p_i$.

---

## 5. Controlled Fault-Injection Benchmark (Exact Ground Truth)

Because true sky behind a real reception gap is unobserved, we separate evaluation into two parts:

### Part A — Controlled Fault Injection (Quantitative)
1. Take **clean labeled test passes** where every pixel has verified ground truth.
2. Programmatically inject **realistic LRPT corruption patterns** modeled from real station logs:
   - Full horizontal scanline dropouts (black/zero fill)
   - Partial-row sync loss
   - Burst / salt-and-pepper radio noise
3. Sweep corruption rates across **10%, 20%, and 30%** of scanlines (fixed deterministic random seed for reproducibility).

### Part B — Real Damaged Receptions (Qualitative & Bounded)
- Run the exact same pipeline on actual corrupted captures (e.g., Meteor M2-4 Nov 21, 2026 pass).
- Report:
  - Classified map (`Cloud` / `Clear` / `Unknown`)
  - Accepted coverage $\frac{C+S}{N}$
  - Observed cloud cover $\frac{C}{C+S}$
  - Missing-data bounds $\left[\frac{C}{N}, \frac{C+U}{N}\right]$
  - Wall-clock CPU runtime (ms) and peak RAM (MB)

---

## 6. Baselines & Success Metrics

### 3 Compared Pipelines (Same Base Classifier, Same Test Passes)
1. **Blind ML:** Predicts every pixel with no abstention.
2. **Confidence-Only Rejection:** Runs ML on every pixel, then abstains when confidence $p_i < \tau$ (post-inference).
3. **Pre-Inference Gate + Confidence (Ours):** Skips corrupted scanlines *before* inference using decoder + row-anomaly cues, then optionally applies confidence thresholding on borderline clean pixels.

### Evaluation Metrics
1. **Risk–Coverage Curve & AURC (Area Under Risk–Coverage Curve):** Compare selective error at the **exact same accepted coverage** (e.g., 70%, 80%, 90% coverage).
2. **CPU Runtime & Compute Skipped (%):** Wall-clock inference time (seconds/pass) and fraction of pixels skipped prior to ML inference.
3. **Cloud-Cover Estimation Error:** Absolute error between predicted cloud fraction and true clean-pass cloud fraction, plus verification that true cloud fraction falls inside `[f_min, f_max]`.
