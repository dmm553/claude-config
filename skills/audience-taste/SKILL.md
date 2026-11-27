---
name: audience-taste
description: Makes the style and design choices a named audience would make. Uses the project's taste kit for that audience when one exists, and otherwise builds one from research seeds and the audience's ranked judgments. Use when designing anything a person will see, such as a screen, a page, a layout, a visual style, a deck, or a document's look; when choosing style for an audience; or when asked to give an AI taste, teach a model an audience's preferences, or build a style rubric from ratings.
---

## Process

### 1. Find the kit
1. Name the audience and the kind of output in the operator's words.
2. Look for the kit at `docs/taste/<audience>/` in the project.
3. If the kit exists, go to step 2.
4. If the kit is missing, ask whether to build it now. On yes, read `references/build.md` now and follow it. On no, design without a kit and say so in one line.

### 2. Design with the kit
1. Read the kit's rubric and the examples closest to the current task.
2. Generate several distinct candidates.
3. Score each candidate against the rubric on an absolute scale.
4. Show the best candidates with their scores and the rubric lines each one meets or misses, on a copy of `references/compare.html` so the operator can heart them in order.
5. If the operator ranks the candidates, add their judgments and reasons to the example library.
