#!/usr/bin/env python3
"""RQ1 - Process discovery (M2: L4-L6) and model quality (L4 s.6-29, L7 s.38/77/79).

Sub-logs:  'laws'      = enacted laws (complete cases, the process of making a law)
           'examined'  = bills that reached at least the committee examination in one chamber
Miners:    Alpha (L4), Heuristics Miner (L5), Inductive Miner (L6), plus a frequency-filtered DFG
           (the fuzzy-miner-like process map of Disco/Apromore, L5 s.23-38).
Quality:   token-based fitness and precision; alignment fitness and precision (sound nets only); generalisation,
           simplicity.
Outputs:   results/discovery_quality.csv, report/tables/discovery_quality.tex,
           report/figures/fig_dfg_laws.pdf, report/figures/fig_im_laws.pdf, results/variants_laws.csv
Run:       python3 analysis/03_discovery.py
"""
import sys
import time
import warnings
from pathlib import Path

import pandas as pd
import pm4py

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import FIGURES, RESULTS, ROOT, load_cases, load_events, record, to_pm4py  # noqa: E402

warnings.filterwarnings("ignore")
TAB = ROOT / "report" / "tables"
E = load_events(main=True)
C = load_cases()

exam_acts = E.stage.isin(["COMMITTEE", "REPORT", "FLOOR", "APPROVED", "FINAL"])
examined = set(E.loc[exam_acts, "case_id"])
subs = {"laws": set(C.loc[C.is_law, "case_id"]), "examined": examined}
record(n_examined=len(examined))


def quality(log, net, im, fm, sound=True):
    out = {}
    t0 = time.time()
    tr = pm4py.fitness_token_based_replay(log, net, im, fm)
    out["fit_token"] = tr["log_fitness"]
    out["fit_traces_token"] = tr["percentage_of_fitting_traces"] / 100
    if sound:
        al = pm4py.fitness_alignments(log, net, im, fm)
        out["fit_align"] = al["log_fitness"]
        out["fit_traces_align"] = al["percentage_of_fitting_traces"] / 100
    out["precision_etc"] = pm4py.precision_token_based_replay(log, net, im, fm)
    if sound:   # alignment-based ETC precision (L7 s.80): does not need fitting traces or a deterministic model
        out["precision_align"] = pm4py.precision_alignments(log, net, im, fm)
    from pm4py.algo.evaluation.generalization import algorithm as gen
    from pm4py.algo.evaluation.simplicity import algorithm as simp
    out["generalization"] = gen.apply(log, net, im, fm)
    out["simplicity"] = simp.apply(net)
    f = out.get("fit_align", out["fit_token"])
    p = out.get("precision_align", out["precision_etc"])
    out["f1"] = 2 * f * p / (f + p) if f + p else 0
    out["places"], out["transitions"], out["arcs"] = len(net.places), len(net.transitions), len(net.arcs)
    out["secs"] = round(time.time() - t0, 1)
    return out


rows = []
models = {}
for name, ids in subs.items():
    df = to_pm4py(E[E.case_id.isin(ids)])
    log = df
    nvar = len(pm4py.get_variants(log))
    print(f"\n== sub-log {name}: {len(ids)} cases, {len(df)} events, {df['concept:name'].nunique()} activities, {nvar} variants")
    record(**{f"disc_{name}_cases": len(ids), f"disc_{name}_events": len(df), f"disc_{name}_variants": nvar,
              f"disc_{name}_activities": int(df["concept:name"].nunique())})
    miners = {
        "Alpha": lambda l: pm4py.discover_petri_net_alpha(l),
        "Heuristics (dep. 0.9)": lambda l: pm4py.discover_petri_net_heuristics(l, dependency_threshold=0.9),
        "Inductive (IM)": lambda l: pm4py.discover_petri_net_inductive(l, noise_threshold=0.0),
    }
    for mname, fn in miners.items():
        net, im, fm = fn(log)
        sound = mname.startswith("Inductive")
        try:
            if not sound:
                sound = pm4py.check_soundness(net, im, fm)[0]
        except Exception:
            sound = False
        q = quality(log, net, im, fm, sound=sound)
        q.update(sublog=name, miner=mname, sound=bool(sound))
        rows.append(q)
        models[(name, mname)] = (net, im, fm)
        print(f"  {mname:<24} sound={sound!s:<5} fit_tok={q['fit_token']:.3f} fit_al={q.get('fit_align', float('nan')):.3f} "
              f"prec={q['precision_etc']:.3f} gen={q['generalization']:.3f} simp={q['simplicity']:.3f} "
              f"|T|={q['transitions']} ({q['secs']}s)")

Q = pd.DataFrame(rows)
Q.to_csv(RESULTS / "discovery_quality.csv", index=False)

# LaTeX table
lines = [r"\begin{tabular}{llccccccc}", r"\toprule",
         r"Sub-log & Miner & Sound & Fit.$_{tok}$ & Fit.$_{al}$ & Traces fit.$_{al}$ & Prec.$_{tok}$ & Prec.$_{al}$ & Simpl. \\",
         r"\midrule"]
for _, r in Q.iterrows():
    al = lambda c, pct=False: ((f"{100 * r[c]:.1f}\\%" if pct else f"{r[c]:.3f}") if pd.notna(r.get(c)) else "--")
    lines.append(f"{'Laws' if r.sublog == 'laws' else 'Examined'} & {r.miner} & {'yes' if r.sound else 'no'} & "
                 f"{r.fit_token:.3f} & {al('fit_align')} & {al('fit_traces_align', True)} & {r.precision_etc:.3f} & "
                 f"{al('precision_align')} & {r.simplicity:.3f} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "discovery_quality.tex").write_text("\n".join(lines))

for _, r in Q.iterrows():
    k = f"q_{r.sublog}_{r.miner.split()[0].lower()}"
    record(**{k + "_fittok": round(r.fit_token, 3), k + "_prec": round(r.precision_etc, 3),
              k + "_simp": round(r.simplicity, 3), k + "_gen": round(r.generalization, 3),
              k + "_sound": bool(r.sound)})
    if pd.notna(r.get("fit_align")):
        record(**{k + "_fital": round(r.fit_align, 3), k + "_precal": round(r.precision_align, 3),
                  k + "_fittracesal": round(100 * r.fit_traces_align, 1)})
    record(**{k + "_fittracestok": round(100 * r.fit_traces_token, 1)})

# ------------------------------------------------------------ figures for the laws sub-log
laws_df = to_pm4py(E[E.case_id.isin(subs["laws"])])
# variants of enacted laws
vars_ = pm4py.get_variants(laws_df)
V = sorted(((len(v) if isinstance(v, list) else v, " > ".join(k)) for k, v in vars_.items()), reverse=True)
pd.DataFrame(V, columns=["cases", "variant"]).to_csv(RESULTS / "variants_laws.csv", index=False)
record(laws_variants=len(V), laws_top1_share=round(100 * V[0][0] / len(subs["laws"]), 1),
       laws_top5_share=round(100 * sum(v[0] for v in V[:5]) / len(subs["laws"]), 1))

# frequency DFG (Disco-like process map) filtered to the most frequent paths: an arc (start and end arcs included)
# is kept if it occurs at least 3% x (number of laws) times; node labels show the true number of events
dfg, sa, ea = pm4py.discover_dfg(laws_df)
total = len(subs["laws"])
thr = 0.03 * total
keep = {k: v for k, v in dfg.items() if v >= thr}
acts = {a for k in keep for a in k}
sa = {a: n for a, n in sa.items() if a in acts and n >= thr}
ea = {a: n for a, n in ea.items() if a in acts and n >= thr}
act_count = laws_df["concept:name"].value_counts().to_dict()
from pm4py.visualization.dfg import visualizer as dfg_vis
gviz = dfg_vis.apply(keep, activities_count={a: act_count[a] for a in acts},
                     variant=dfg_vis.Variants.FREQUENCY,
                     parameters={"start_activities": sa, "end_activities": ea, "format": "pdf", "rankdir": "TB",
                                 "font_size": 20})
dfg_vis.save(gviz, str(FIGURES / "fig_dfg_laws.pdf"))
record(dfg_path_threshold_pct=3, dfg_kept_arcs=len(keep), dfg_all_arcs=len(dfg), dfg_min_occurrences=int(-(-thr // 1)))

net, im, fm = models[("laws", "Heuristics (dep. 0.9)")]
pm4py.write_pnml(net, im, fm, str(RESULTS / "heuristics_laws.pnml"))
tree = pm4py.discover_process_tree_inductive(laws_df, noise_threshold=0.0)
(RESULTS / "process_tree_laws_im.txt").write_text(str(tree))
print("\nIM process tree (laws):\n", tree)

# ------------------------------------------------------------ why Alpha fails: variability of the log
# Alpha on the k most frequent variants of the laws: the smallest k for which the net is no longer sound
var_cases = laws_df.groupby("case:concept:name")["concept:name"].agg(tuple)
top_vars = var_cases.value_counts()
alpha_k = None
for k_ in range(1, 21):
    keep_ids = var_cases[var_cases.isin(top_vars.index[:k_])].index
    sub = laws_df[laws_df["case:concept:name"].isin(keep_ids)]
    n_, i_, f_ = pm4py.discover_petri_net_alpha(sub)
    try:
        ok_ = pm4py.check_soundness(n_, i_, f_)[0]
    except Exception:
        ok_ = False
    if not ok_:
        alpha_k = k_
        break
if alpha_k:
    record(alpha_unsound_k=alpha_k, alpha_unsound_k_share=round(100 * top_vars.iloc[:alpha_k].sum() / len(var_cases), 1))
    print("Alpha becomes unsound with the top", alpha_k, "variants")
