#!/usr/bin/env bash
# Builds the files to upload on Atenea/Raco (assignment: report.pdf, presentation.pdf, source.zip).
# Usage (from the repository root, after compiling the report):  bash make_submission.sh
set -e
mkdir -p submission
cp report/main.pdf submission/report.pdf
[ -f presentation/presentation.pdf ] && cp presentation/presentation.pdf submission/presentation.pdf || echo "presentation.pdf not found (add it later)"
rm -f submission/source.zip
zip -rq submission/source.zip README.md requirements.txt run_all.sh make_submission.sh analysis scripts \
    report/main.tex report/numbers.tex report/tables report/figures docs/theory_map.md data/DATA_NOTES.md \
    data/raw/senato data/raw/camera/SHA256SUMS.txt data/raw/camera/RETRIEVED_AT.txt \
    -x "*/__pycache__/*" "*.pyc"
echo "submission/: $(ls submission | tr '\n' ' ')"
echo "Note: the Chamber dumps (data/raw/camera/*.zip, ~39 MB) are not in source.zip; scripts/download_all.sh fetches them."
