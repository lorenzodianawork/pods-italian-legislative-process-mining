#!/usr/bin/env python3
"""Export the discovered models of the 'laws' sub-log for cross-checking in ProM / Apromore / Disco.

Outputs: results/models/{heuristics,imf}_laws.pnml (ProM: 'Replay a Log on Petri Net for Conformance Analysis'),
         results/models/imf_laws.bpmn (Apromore: import BPMN), data/processed/en/laws_log.csv (Disco/Apromore import)
Run:  python3 analysis/08_export_models.py
"""
import sys
import warnings
from pathlib import Path

import pm4py

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import EN, RESULTS, load_cases, load_events, to_pm4py  # noqa: E402

warnings.filterwarnings("ignore")
out = RESULTS / "models"
out.mkdir(exist_ok=True)
E = load_events(main=True)
C = load_cases()
laws = E[E.case_id.isin(C.loc[C.is_law, "case_id"])]
laws.to_csv(EN / "laws_log.csv", index=False)
df = to_pm4py(laws)
net, im, fm = pm4py.discover_petri_net_heuristics(df, dependency_threshold=0.9)
pm4py.write_pnml(net, im, fm, str(out / "heuristics_laws.pnml"))
net, im, fm = pm4py.discover_petri_net_inductive(df, noise_threshold=0.2)
pm4py.write_pnml(net, im, fm, str(out / "imf_laws.pnml"))
tree = pm4py.discover_process_tree_inductive(df, noise_threshold=0.2)
pm4py.write_bpmn(pm4py.convert_to_bpmn(tree), str(out / "imf_laws.bpmn"))
print("models exported to", out)
