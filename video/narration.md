# Narration Script & Timestamps (3-Minute Simplified CS Thesis Walkthrough)

**Title:** Pre-Inference Abstention: Reception-Aware Selective Cloud Detection in Meteor LRPT Imagery  
**Total Duration:** 180 seconds (10 scenes × 18 seconds each)  
**Resolution / Frame Rate:** 1920 × 1080, 30 FPS  
**Voice:** `Samantha` (`en_US`, `-r 165`, natural unhurried pace)

---

### Scene 1 — A Real Satellite Image (`00:00–00:18`)
> “Here is a real weather satellite image from Meteor M2-4 over the Philippines. You can see bright clouds, dark ocean, and black horizontal stripes where our radio signal dropped. How do we detect clouds without guessing on broken data?”

### Scene 2 — How the Image Reaches Us (`00:18–00:36`)
> “First, how does this image reach us? The satellite broadcasts radio signals. Our antenna and software-defined radio catch them, a Raspberry Pi records them, and our computer decodes them line by line. When the signal cuts out, horizontal rows—called scanlines—go missing.”

### Scene 3 — Why Dark Gaps Fool Computers (`00:36–00:54`)
> “Why is that a problem? Look closely at the image. Dark ocean is real data, and a black gap is missing data, yet both look dark. If a computer treats a missing stripe as clear sky, it underestimates cloud cover. Even worse, not every thin line is a gap—some are real features.”

### Scene 4 — Why Standard ML Wastes Compute (`00:54–01:12`)
> “In a typical machine learning pipeline, the model looks at every single pixel and forces a guess: cloud or clear. Even with a confidence score, a broken scanline can look like dark ocean, fooling the model into being confident and wrong—while wasting computer time on garbage pixels.”

### Scene 5 — Our CS Idea: Gate Before You Predict (`01:12–01:30`)
> “Our computer science idea is simple: gate before you predict. Before the cloud model even runs, a fast check inspects each scanline. Think of it like a bouncer at a door—if the data is broken, it never enters the model.”

### Scene 6 — Two Cheap Clues (`01:30–01:48`)
> “How does the gate spot a broken scanline? It uses two cheap clues: decoder flags from SatDump when radio sync is lost, plus a fast row check for flat-lined pixels. Bad rows are marked Unknown and skipped, saving CPU time.”

### Scene 7 — Lightweight Cloud Classifier (`01:48–02:06`)
> “Once bad scanlines are skipped, we do not need a giant, expensive neural network. A lightweight classifier—like a simple Random Forest or Logistic Regression—looks at each clean pixel and its small neighborhood to label Cloud or Clear Sky in seconds on a normal laptop.”

### Scene 8 — Calculating Observed Cloud Cover (`02:06–02:24`)
> “Now, how do we report cloud cover honestly? Imagine a simple hundred-cell grid: forty cloudy, forty clear, and twenty skipped as unknown. Among the eighty observed cells, cloud cover is forty over eighty, or fifty percent. That only describes what we actually saw.”

### Scene 9 — Showing What Remains Unknown (`02:24–02:42`)
> “What about the twenty missing cells? If all twenty were clear, total cloud cover would be forty percent. If all twenty were cloudy, it would be sixty percent. Reporting this forty-to-sixty percent range is honest—it shows both our answer and what remains unknown.”

### Scene 10 — Fast Testing via Fault Injection (`02:42–03:00`)
> “To test this without hand-labeling thousands of broken images, we take clean passes and inject realistic radio dropouts. We compare Blind ML, Confidence Filtering, and our Pre-Inference Gate. If our gate gets lower error and skips wasted compute, our simple idea works.”
