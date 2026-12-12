# Final presentation (about 10 minutes)

- `PODS_presentation.pptx`: the deck (12 slides). Import it into Google Slides from Drive ("Open with > Google Slides"); only Arial and editable text/shapes are used, charts are PNG images.
- `PODS_presentation_preview.pdf`: preview rendered from the .pptx. The file to submit is `presentation.pdf`, exported after our final edits.
- Speaker notes: the script for each slide, with speaker and target time (Lorenzo ~4:00, Sarah ~2:30, Mario ~2:55).

Split follows the report: Lorenzo (domain, data, case notion, cleaning, tools), Sarah (discovery, conformance), Mario (performance, shuttle, decree-laws, prediction, conclusions).

Regenerate: `python3 charts.py` (charts from `../results/`; `img/dfg-1.png` and `img/tree.png` are renders of the report figures), then `PPTX_SKILL_DIR=<pptx skill folder> node build.js` (needs `pptxgenjs`).
