#!/usr/bin/env python3
"""Reflection on the case notion (L12, object-centric process mining).

Quantifies deficiency / convergence / divergence of our single case notion (iter) and exports an OCEL 2.0
(JSON) with three object types: iter, reading (bill text in one chamber) and committee, as a basis for
future object-centric analysis (PM4Py OCEL functions, L12 s.44-46).
Outputs: results/ocpm_stats.csv, data/processed/en/ocel_legislative.jsonocel, numbers.json entries
Run:  python3 analysis/07_object_centric.py
"""
import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import EN, RESULTS, load_cases, load_events, record

warnings.filterwarnings("ignore")
E = load_events(main=False)
C = load_cases()
steps = pd.read_csv(RESULTS / "cleaning_steps.csv").set_index("step")["rows"]

ref = E[E.stage == "ASSIGNED"]
per_reading = ref.groupby(["case_id", "reading_no"]).resource.nunique()
cons = E[E.is_consultative].groupby(["case_id", "reading_no"]).size()
stats = {
    # convergence: events/objects that belong to several cases of our case notion
    "merged_iters": int(C.merged.astype(bool).sum()),
    "absorbed_cases": int((C.outcome == "Absorbed").sum()),
    "camera_bills_with_merge_links": int((C.n_merged_links > 0).sum()),
    # divergence: several objects of a non-case type per case
    "readings_joint_referral_pct": round(100 * (per_reading > 1).mean(), 1),
    "senate_readings_with_opinions_pct": round(100 * len(cons) / E[E.chamber == "S"].groupby(
        ["case_id", "reading_no"]).ngroups, 1),
    "opinions_per_senate_reading_median": float(cons.median()),
    "opinions_per_senate_reading_max": int(cons.max()),
    # deficiency: events that cannot be attached to any case
    "camera_bills_unmatched": int(steps.get("camera_atti_unmatched", 0)),
}
pd.Series(stats).to_csv(RESULTS / "ocpm_stats.csv")
print(pd.Series(stats))
record(**{f"oc_{k}": v for k, v in stats.items()})

# ------------------------------------------------------------ OCEL export (iter, reading, committee)
try:
    import pm4py
    from pm4py.objects.ocel.obj import OCEL
    ev = E.reset_index(drop=True).copy()
    ev["ocel:eid"] = "e" + ev.index.astype(str)
    events = ev.rename(columns={"activity": "ocel:activity", "timestamp": "ocel:timestamp"})[
        ["ocel:eid", "ocel:activity", "ocel:timestamp", "chamber", "stage"]]
    rel_iter = ev[["ocel:eid", "activity", "timestamp", "case_id"]].rename(columns={"case_id": "ocel:oid"})
    rel_iter["ocel:type"] = "iter"
    rd = ev[ev.fase.notna() & ev.fase.ne("")]
    rel_read = rd[["ocel:eid", "activity", "timestamp", "fase"]].rename(columns={"fase": "ocel:oid"})
    rel_read["ocel:oid"] = rd.legislature.values + ":" + rel_read["ocel:oid"]
    rel_read["ocel:type"] = "reading"
    cm = ev[ev.resource.fillna("").str.match(r"^[CS]-")]
    rel_com = cm[["ocel:eid", "activity", "timestamp", "resource"]].rename(columns={"resource": "ocel:oid"})
    rel_com["ocel:oid"] = cm.legislature.values + ":" + rel_com["ocel:oid"]
    rel_com["ocel:type"] = "committee"
    rel = pd.concat([rel_iter, rel_read, rel_com]).rename(columns={"activity": "ocel:activity",
                                                                    "timestamp": "ocel:timestamp"})
    objects = rel[["ocel:oid", "ocel:type"]].drop_duplicates("ocel:oid")
    ocel = OCEL(events=events, objects=objects, relations=rel)
    pm4py.write_ocel2_json(ocel, str(EN / "ocel_legislative.jsonocel"))
    import gzip, shutil
    with open(EN / "ocel_legislative.jsonocel", "rb") as fi, gzip.open(EN / "ocel_legislative.jsonocel.gz", "wb") as fo:
        shutil.copyfileobj(fi, fo)
    (EN / "ocel_legislative.jsonocel").unlink()   # gunzip it before loading it with pm4py.read_ocel2_json
    otypes = objects["ocel:type"].value_counts().to_dict()
    record(ocel_events=len(events), ocel_objects=len(objects), ocel_relations=len(rel),
           **{f"ocel_obj_{k}": int(v) for k, v in otypes.items()})
    print("OCEL written:", len(events), "events,", len(objects), "objects", otypes)
except Exception as ex:  # pragma: no cover
    print("OCEL export skipped:", ex)
