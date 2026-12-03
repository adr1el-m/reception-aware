# 04 — Beginner Glossary & Defense Q&A Guide

---

## Part 1: Beginner-Friendly Glossary (Plain English / Taglish)

- **LRPT (Low-Rate Picture Transmission):** Digital radio broadcast used by Meteor weather satellites (`137.9 MHz`) to send live Earth images to ground stations.
- **SDR (Software-Defined Radio):** A small USB radio receiver (like RTL-SDR Blog V3) that captures radio waves so software can process them.
- **SatDump:** Free, open-source satellite decoding software that converts raw radio recordings into weather images and reception/error logs.
- **Scanline:** One horizontal row of pixels decoded from the satellite broadcast. When the radio signal drops, whole horizontal scanlines go missing.
- **Selective Prediction (Abstention):** Allowing an ML model to say **"Unknown"** instead of forcing a wrong guess.
- **Pre-Inference Abstention:** Skipping corrupted data **before** the ML model even runs—saving CPU time and avoiding high-confidence mistakes.
- **Risk–Coverage Curve:** A plot comparing **error rate** (vertical axis) against **how much of the image was accepted** (horizontal axis). A better method achieves **lower error at the same coverage**.
- **Deterministic Missing-Data Bounds (`[f_min, f_max]`):** The exact minimum cloud cover (if all missing pixels were clear) and maximum cloud cover (if all missing pixels were cloudy). Not a statistical confidence interval.

---

## Part 2: 11 Likely Panelist Questions & Taglish Answers

1. **“Saan ito pwedeng i-apply?”**
   > “Direkta po itong magagamit sa mga **low-cost weather ground stations** (schools, LGUs, disaster-monitoring units) at **edge/CubeSat processing** kung saan limitado yung CPU at madalas may signal dropouts. Pero in general sa Computer Science, pwede rin po yung same **Gate Before You Predict** idea sa kahit anong noisy sensor system—tulad ng **CCTV, dashcams, medical wearables, o IoT flood sensors**—para i-skip muna yung corrupted data gamit ang hardware flags bago pa mag-run yung ML model.”

2. **“Kung may contest project na kayo sa Sierra Madre, hindi ba duplicate lang ’to?”**
   > “Hindi po Ma'am. Sa contest, yung goal namin ay i-compare yung clouds sa magkabilang side ng Sierra Madre. Dito sa CS thesis, **general software method** yung ginagawa namin—kahit saang satellite pass, paano natin tuturuan yung cloud detector na mag-skip ng sira na radio lines bago mag-predict. So yung contest ay naging real-world motivation at data source lang namin.”

3. **“Bakit kailangan pang i-skip? Hindi ba pwedeng i-delete or i-inpaint na lang yung black lines?”**
   > “Kung i-iinpaint o i-fifill in natin yung missing lines, parang gumagawa tayo ng fake clouds o fake clear sky na hindi naman totoong na-observe ng satellite. Mas scientific po na markahan siya as **Unknown** at mag-report ng honest min–max bounds (`[min%, max%]`), imbes na mag-imbento ng data.”

4. **“Paano kung yung manipis na black line ay hindi pala dropout, kundi shadow or real feature?”**
   > “Tama po, kaya hindi lang kami umaasa sa kulay o sa iisang thin line. Gumagamit po kami ng **decoder flags** mula sa SatDump (kung totoong nawalan ng radio sync o may packet error) plus **row-level anomaly check** (tulad ng flat-lined/zero-variance rows). Hindi po lahat ng dark pixel ay missing data, kasi dark din ang ocean.”

5. **“Saan manggagaling yung ground-truth labels niyo para sa training at testing?”**
   > “Sa **clean passes** po, gagamit kami ng consistent decoded scientific channels (hindi website screenshots) at **human-reviewed labels** (Cloud, Clear, Missing, Ambiguous). Tapos i-ssplit po namin **strictly by pass/date** para walang data leakage.”

6. **“Paano niyo malalaman kung tama yung prediction sa sira na pixels kung hindi kita yung nasa likod ng gap?”**
   > “Hinati po namin sa dalawa yung evaluation: (1) **Controlled fault injection** sa clean passes—alam namin yung totoong sky bago namin sirain programmatically, kaya may exact ground truth; at (2) **Real damaged passes** kung saan bounded output (`[min%, max%]`) at CPU runtime ang ipapakita namin nang walang invented accuracy.”

7. **“Bakit Random Forest o Logistic Regression lang? Bakit hindi U-Net o deep learning?”**
   > “Hindi po kasi ‘mas malaking neural network’ yung thesis namin, kundi **pre-inference abstention**. Sa lightweight model, tumatakbo siya in seconds sa laptop CPU at malinaw naming ma-i-isolate kung nakakatulong talaga yung decoder-aware gate kumpara sa Blind ML at Confidence-Only filtering.”

8. **“Paano kung i-reject lang ng gate niyo yung 90% ng image para bumaba yung error? Madaya yun diba?”**
   > “Opo Ma'am, kaya **Risk–Coverage / bounded-coverage evaluation** yung gagamitin namin (gaya ng kina Franc et al., 2023 at Feng et al., 2023). Ico-compare namin yung error ng tatlong methods sa **parehong accepted coverage**—halimbawa, parehong 80% coverage, sino ang may pinakamababang error?”

9. **“Sapat ba yung data niyo? Baka konti lang yung captures ng station niyo.”**
   > “Sapat po, kasi bukod sa sarili naming Group 6 station (live sa `https://orbit.adrielmagalona.com/`), gagamitin din namin yung captures mula sa **4 pang ibang ground stations** sa WNI W×Bunka archive.”

10. **“Ano nga ulit yung LRPT at SatDump, at ano yung main CS contribution niyo?”**
    > “Yung **LRPT** (*Low-Rate Picture Transmission*) ay yung digital radio signal ng Meteor satellites, at yung **SatDump** ay yung open-source decoder software. Ang main CS contribution namin ay (1) **Cross-layer selective prediction** (decoder flags + ML) at (2) **Compute-skipping** bago mag-inference.”

11. **“Anong software/tools ang kailangan niyo? Kaya ba ng hardware niyo?”**
    > “Kaya po—Python (`scikit-learn`, `numpy`, `pillow`) at **SatDump** logs lang ang gagamitin namin. Walang heavy GPU training na kailangan, kaya kayang-kaya i-run sa normal na laptop.”
