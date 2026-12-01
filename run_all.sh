#!/usr/bin/env bash
# Re-runs the whole analysis from the raw data in data/raw (about 35 minutes on a laptop, mostly the alignments of 03_discovery.py).
# Usage (from the repository root):  bash run_all.sh
set -e
export PYTHONHASHSEED=0   # pm4py iterates over Python sets: fix the hash seed for reproducible models
python3 analysis/01_build_logs.py            # English event logs, case table, cleaning steps
python3 analysis/02_profile.py               # log statistics, validation, dotted chart
python3 analysis/03_discovery.py             # RQ1 discovery + quality dimensions
python3 analysis/04_conformance.py           # RQ2/RQ6 de jure alignments + constitutional rules
python3 analysis/05_performance_bicameral.py # RQ3 performance, RQ4 shuttle, RQ6 decree-laws
python3 analysis/06_outcome.py               # RQ5 attrition + outcome prediction
python3 analysis/07_object_centric.py        # case-notion statistics + experimental OCEL export (future work)
python3 analysis/08_export_models.py         # PNML/BPMN exports for ProM and Apromore
python3 analysis/99_numbers_tex.py           # report/numbers.tex
echo "done - now compile report/main.tex"
