# 02 — Review of Related Literature (2022–2023, Within 5 Years)

All four papers below are verified peer-reviewed publications from **2022–2023** (strictly within the 5-year RRL window for 2026).

---

## 1. Literature Comparison Matrix (Our Research Gap)

| Article | Skips broken rows before predicting? | What method / model does it use? | What data does it use? | What does it leave out? *(This is our gap)* |
| :--- | :--- | :--- | :--- | :--- |
| **Franc, Průša, & Voráček (2023)** — *Optimal Strategies for Reject Option Classifiers* (JMLR) | **No.** Thresholds uncertainty *after* computing classifier scores. | Optimal Bayes reject strategies + proper uncertainty scores (bounded coverage/risk). | General statistical & black-box classification benchmarks. | **No pre-inference skip**; no hardware/decoder signals; assumes clean input features. |
| **Feng et al. (2023)** — *Towards Better Selective Classification* (ICLR) | **No.** Filters *after* running the full classifier (Softmax Response). | Standard Softmax Response + entropy regularizer (no heavy extra reject head). | Standard computer vision benchmarks (clean images). | **Still runs full compute on bad inputs**; no radio telemetry; can be fooled by dark gaps. |
| **Aybar et al. (2022)** — *CloudSEN12: Cloud & Cloud Shadow in Sentinel-2* (Scientific Data) | **No.** Evaluates full-scene cloud/shadow segmentation. | Benchmark dataset + 8 automated cloud-detection algorithms. | 49,400 clean Sentinel-2 optical + Sentinel-1 SAR patches. | **No LRPT radio dropout handling**; assumes clean agency data; no missing-data bounds `[min%, max%]`. |
| **Giuffrida et al. (2022)** — *The Φ-Sat-1 Mission (CloudScout)* (IEEE TGRS) | **No.** Runs on-board CNN on every captured frame before downlink. | Lightweight on-board CNN (`CloudScout`) on Intel Movidius VPU. | On-board CubeSat hyperspectral imagery. | **No ground-station RF/LRPT dropout handling**; no decoder flags to skip broken scanlines before ML. |

---

## 2. Detailed Paper Notes

### Paper 1: Franc, V., Průša, D., & Voráček, V. (2023)
- **Full Citation:** Franc, V., Průša, D., & Voráček, V. (2023). Optimal strategies for reject option classifiers. *Journal of Machine Learning Research (JMLR)*, 24(11), 1–49.
- **Core Contribution:** Unified the three main reject-option formulations (cost-based, bounded-improvement, and **bounded-coverage**) and proved they share the same optimal strategy: thresholding a proper uncertainty score derived from posterior probabilities.
- **Why It Supports Our Thesis:** Provides the modern (2023) mathematical foundation for evaluating abstention at fixed coverage (**bounded-coverage / Risk–Coverage**). However, it assumes clean feature vectors and computes uncertainty strictly *post-inference* without upstream decoder/hardware signals.

### Paper 2: Feng, L., Ahmed, M. O., Hajimirsadeghi, H., & Abdi, A. H. (2023)
- **Full Citation:** Feng, L., Ahmed, M. O., Hajimirsadeghi, H., & Abdi, A. H. (2023). Towards better selective classification. *International Conference on Learning Representations (ICLR 2023)*.
- **Core Contribution:** Showed that complex extra neural abstention heads (such as SelectiveNet) are not what drives selective classification gains; using simpler classifier output scores (**Softmax Response**) works better with zero architectural overhead.
- **Why It Supports Our Thesis:** Directly supports our design choice to **keep the classifier simple and avoid heavy second-stage neural abstention heads**. Yet because it still filters *post-inference*, it cannot save compute on corrupted scanlines and can still be fooled when dark signal dropouts mimic dark ocean.

### Paper 3: Aybar, C., Ysuhuaylas, L., Loja, J., et al. (2022)
- **Full Citation:** Aybar, C., Ysuhuaylas, L., Loja, J., Gonzales, K., Herrera, F., Bautista, L., Yali, R., Flores, A., Diaz, L., Cuenca, N., Espinoza, W., Prudencio, F., Llactayo, V., Montero, D., Sudmanns, M., Tiede, D., Mateo-García, G., & Gómez-Chova, L. (2022). CloudSEN12, a global dataset for semantic understanding of cloud and cloud shadow in Sentinel-2. *Scientific Data*, 9(1), 698. DOI: `10.1038/s41597-022-01878-2`.
- **Core Contribution:** Built a 49,400-patch global benchmark dataset for satellite cloud and cloud shadow detection across Sentinel-2 and Sentinel-1, highlighting how cloud algorithms struggle across diverse/tropical scenes.
- **Why It Supports Our Thesis:** Demonstrates that state-of-the-art satellite cloud-detection benchmarks assume **clean, agency-grade imagery**—leaving an open gap for **low-cost Meteor LRPT ground-station captures** with horizontal radio dropouts and deterministic missing-data bounds `[f_min, f_max]`.

### Paper 4: Giuffrida, G., Fanucci, L., Meoni, G., et al. (2022)
- **Full Citation:** Giuffrida, G., Fanucci, L., Meoni, G., Batič, M., Buckley, L., Dunne, A., van Dijk, C., Esposito, M., Hefele, J., Vercruyssen, N., Furano, G., Pastena, M., & Aschbacher, J. (2022). The Φ-Sat-1 mission: The first on-board deep neural network demonstrator for satellite Earth observation. *IEEE Transactions on Geoscience and Remote Sensing*, 60, 1–14. DOI: `10.1109/TGRS.2021.3125567`.
- **Core Contribution:** Demonstrated real-world compute-constrained edge cloud detection (`CloudScout` CNN on an Intel Movidius VPU aboard the Φ-Sat-1 CubeSat) to filter heavily cloudy frames (>70% cloud) before downlink.
- **Why It Supports Our Thesis:** Validates the real-world importance of **resource-constrained, compute-aware satellite cloud detection**. While Φ-Sat-1 runs on clean onboard captures before downlink, our thesis addresses the complementary **ground-station problem**: skipping corrupted radio scanlines *before* inference using decoder telemetry.
