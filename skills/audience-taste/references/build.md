# Building a taste kit

### 1. Seed from research
1. Search for published findings on what this audience prefers.
2. List each finding with its link and whether it was peer reviewed or replicated.
3. Turn the findings into the dimensions the samples vary along.

### 2. Make a batch
1. Generate samples that span those dimensions, extremes included.
2. Record your predicted rank and confidence for each sample before showing it.
3. Delete from every sample, and from the pages the samples copy, anything that is not the design being judged, such as a prototype notice, a "made-up data" banner, or a debug bar. Delete it from the source; never hide it with CSS.

### 3. Collect judgments
1. Copy `references/compare.html` beside the batch's samples now, and edit its title, its sample list, and the window size the samples were designed at. Label each sample with a single letter and add no description to its caption, so a hearted card's caption fits on one line on a phone.
2. Serve the copy so the judges can open it, and drive it once yourself: heart three samples, unheart one, delete a letter from the middle of the order, paste a new order, and copy it. Check that the hearts follow each edit, and that each hearted card moves below the open cards, in heart order. Then check at 320 and 390 CSS px wide that each hearted card shrinks to one line, with its heart to the right of "Open full size".
3. Have real people from the audience heart the samples from best to worst on that page and send you the copied order, such as `CBHADEFG`.
4. Ask for one reason per sample, and record the order and the reasons word for word.

### 4. Choose the next batch
1. Build the next batch where your predictions were wrong or least sure.
2. Return to step 3 until predictions stop improving.

### 5. Write the rubric
1. State each pattern as one sentence citing the rated samples behind it.
2. Keep only patterns that two or more samples support.

### 6. Check against held-out judgments
1. Predict held-out judgments from the rubric and report the agreement count.
2. If agreement is near chance, return to step 4.

### 7. Write the kit
1. Stop for approval before writing.
2. Write the example library and the rubric to `docs/taste/<audience>/` in the project.
3. Return to step 2 of the skill.
