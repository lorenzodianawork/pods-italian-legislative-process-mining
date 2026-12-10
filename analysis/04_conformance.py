#!/usr/bin/env python3
"""RQ2/RQ5 - Conformance checking against the constitutional (de jure) model (M3: L7, L11).

(1) Macro log: chamber-agnostic activities (a reading = referral, committee, floor; handover between chambers).
(2) De jure model: a process tree written by us from arts. 70-74 of the Constitution (sound, block-structured,
    L3 s.26-27 / L6 s.13-16), converted to a workflow net; optimal alignments (L7 s.51-77) -> fitness and
    aggregated deviation hot-spots (log moves / model moves, L7 s.36-37).
(3) Rule checking (L7 s.13-28) of constitutional rules, incl. temporal rules (multi-perspective, L11 s.4-10):
    bicameral approval, committee before floor, reserve of assembly, promulgation <= 1 month, decree-laws.
Outputs: results/dejure_*.csv, results/rules.csv, report/tables/rules.tex, report/figures/fig_dejure.pdf,
         report/figures/fig_deviations.pdf
Run:  python3 analysis/04_conformance.py
"""
import sys
import warnings
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pm4py

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import C_CAMERA, C_NEUTRAL, C_SENATE, FIGURES, RESULTS, ROOT, load_cases, load_events, record, setup_mpl

warnings.filterwarnings("ignore")
setup_mpl()
TAB = ROOT / "report" / "tables"
E = load_events(main=True)
C = load_cases().set_index("case_id")

# ------------------------------------------------------------ (1) macro (chamber-agnostic) log
MACRO = {"START": None, "ASSIGNED": "Committee referral", "COMMITTEE": "Committee stage", "REPORT": "Committee stage",
         "REFERRED_BACK": "Committee stage", "FLOOR": "Floor debate", "APPROVED": "Approved and transmitted",
         "FINAL": "Final approval", "LAW": "Promulgation", "GAZETTE": "Publication",
         "ABSORBED": "Absorbed", "WITHDRAWN": "Withdrawn", "REJECTED": "Rejected", "DL_LAPSED": "Decree-law lapsed",
         "RETURNED": "Returned to Government", "SPLIT": "Split off", "INADMISSIBLE": "Inadmissible",
         "REMOVED": "Removed from agenda", "PRESIDENT_REFERRAL": "Sent back by the President"}
M = E.copy()
M["macro"] = M.stage.map(MACRO)
is_start = M.stage.eq("START")
M.loc[is_start, "macro"] = np.where(M.loc[is_start, "activity"].str.contains("Received"),
                                    "Received by other chamber", "Bill presented")
M = M.sort_values(["case_id", "order"])
# collapse consecutive repetitions of the same macro activity within a case (e.g. examination + report)
same = (M.macro == M.groupby("case_id").macro.shift()) & (M.reading_no == M.groupby("case_id").reading_no.shift())
M = M[~same]
M[["case_id", "timestamp", "macro", "chamber", "reading_no", "order"]].to_csv(RESULTS / "macro_log.csv", index=False)
record(macro_events=len(M), macro_activities=int(M.macro.nunique()))

# ------------------------------------------------------------ (2) de jure model
# one reading: referral -> (optional) committee stage -> (optional) floor; the floor may send the bill back to a
# committee (rinvio in commissione), hence the loop on the whole block
READING = "*( ->( 'Committee referral', X( tau, 'Committee stage' ), X( tau, 'Floor debate' ) ), tau )"
HANDOVER = "->( 'Approved and transmitted', 'Received by other chamber' )"
EXIT = ("X( tau, 'Withdrawn', 'Absorbed', 'Rejected', 'Decree-law lapsed', 'Returned to Government', "
        "'Split off', 'Inadmissible', 'Removed from agenda' )")
ENACT = "->( 'Final approval', 'Promulgation', 'Publication' )"
# A bill may die (or still be pending) in any reading, also before being referred to a committee;
# a law needs at least two complete readings (one per chamber) separated by a transmission (art. 70).
PARTIAL = f"X( tau, {READING} )"
REPEAT = f"*( tau, ->( {READING}, {HANDOVER} ) )"
TREE = (f"->( 'Bill presented', X( ->( {REPEAT}, {PARTIAL}, {EXIT} ), "
        f"->( {READING}, {HANDOVER}, {REPEAT}, {READING}, {ENACT} ) ) )")
tree = pm4py.parse_process_tree(TREE)
net, im, fm = pm4py.convert_to_petri_net(tree)
sound = pm4py.check_soundness(net, im, fm)[0]
(RESULTS / "dejure_process_tree.txt").write_text(TREE)
pm4py.write_pnml(net, im, fm, str(RESULTS / "dejure_model.pnml"))   # import in ProM: Replay a Log on Petri Net
pm4py.save_vis_petri_net(net, im, fm, str(FIGURES / "fig_dejure_petri.pdf"), rankdir="LR")
print("de jure model sound:", sound, "| places", len(net.places), "transitions", len(net.transitions))
record(dejure_sound=bool(sound), dejure_places=len(net.places), dejure_transitions=len(net.transitions),
       dejure_visible=sum(1 for t in net.transitions if t.label))

# Conformance is computed on the cases that are closed: the XIX bills still pending are excluded (their trace is
# incomplete, so a missing step would be a censoring artefact, not a deviation).
pending = C.outcome.astype(str).str.startswith("Pending")
done_ids = set(C.index[~pending])
record(dejure_cases=len(done_ids), dejure_excluded_pending=int(pending.sum()))
MA = M[M.case_id.isin(done_ids)]
log = pm4py.format_dataframe(MA.rename(columns={"macro": "concept:name"}).assign(**{"case:concept:name": MA.case_id,
                             "time:timestamp": MA.timestamp}), case_id="case:concept:name",
                             activity_key="concept:name", timestamp_key="time:timestamp")
log = log.sort_values(["case:concept:name", "order"], kind="stable")

aligned = pm4py.conformance_diagnostics_alignments(log, net, im, fm, return_diagnostics_dataframe=False)
case_ids = list(log.groupby("case:concept:name", sort=False).size().index)
# pm4py returns alignments in the order of the traces of the converted event log
el = pm4py.convert_to_event_log(log)
case_ids = [t.attributes["concept:name"] for t in el]
fit = pd.Series([a["fitness"] for a in aligned], index=case_ids, name="fitness")
moves = []
for cid, a in zip(case_ids, aligned):
    for (l, m) in a["alignment"]:
        if l == ">>" and m is not None and m != ">>":
            moves.append((cid, "model move (missing)", m))
        elif m == ">>" and l != ">>":
            moves.append((cid, "log move (unexpected)", l))
MV = pd.DataFrame(moves, columns=["case_id", "type", "activity"])
C["dejure_fitness"] = fit
C["dejure_fit"] = fit >= 0.9999
C = C[C.index.isin(done_ids)].copy()   # from here on: closed cases only
C["dejure_fit"] = C["dejure_fit"].astype(bool)
E = E[E.case_id.isin(done_ids)]
MV.to_csv(RESULTS / "dejure_moves.csv", index=False)
log_fit = pm4py.fitness_alignments(log, net, im, fm)
prec = pm4py.precision_alignments(log, net, im, fm)
print("alignment log fitness:", round(log_fit["log_fitness"], 4), "| fitting traces:",
      round(log_fit["percentage_of_fitting_traces"], 1), "% | precision:", round(prec, 3))
record(dejure_log_fitness=round(log_fit["log_fitness"], 3),
       dejure_fitting_traces=round(log_fit["percentage_of_fitting_traces"], 1),
       dejure_precision=round(prec, 3))

by = C.groupby("bill_type").agg(cases=("dejure_fitness", "size"), mean_fit=("dejure_fitness", "mean"),
                                fitting=("dejure_fit", "mean"))
by["fitting"] = (100 * by.fitting).round(1)
by.to_csv(RESULTS / "dejure_by_type.csv")
lawfit = C[C.is_law].groupby("bill_type").dejure_fit.mean().mul(100).round(1)
print(by, "\nfitting share among laws by type:\n", lawfit)
record(dejure_fit_laws=round(100 * C[C.is_law].dejure_fit.mean(), 1),
       dejure_nonfit_laws=int((C.is_law & ~C.dejure_fit).sum()))
# the never-examined cases fit trivially (presented, maybe referred, then a silent exit): report the share that fits
# among the cases that went through at least a committee examination, with and without the merged iters
exam = set(E.loc[E.stage.isin(["COMMITTEE", "REPORT", "FLOOR", "APPROVED", "FINAL"]), "case_id"])
CE = C[C.index.isin(exam)]
record(dejure_examined_n=len(CE), dejure_fit_examined=round(100 * CE.dejure_fit.mean(), 1),
       dejure_fit_examined_nomerged=round(100 * CE[~CE.merged.astype(bool)].dejure_fit.mean(), 1),
       dejure_never_examined_share=round(100 * (1 - len(CE) / len(C)), 1))
nm = C[~C.merged.astype(bool)]
record(dejure_fitting_traces_nomerged=round(100 * nm.dejure_fit.mean(), 1),
       dejure_mean_fit_nomerged=round(nm.dejure_fitness.mean(), 3), n_merged_closed=int(C.merged.astype(bool).sum()),
       dejure_nonfit_merged_share=round(100 * C[~C.dejure_fit].merged.astype(bool).mean(), 1))
print("fitting traces excluding merged iters:", round(100 * nm.dejure_fit.mean(), 1), "% | merged among non-fitting:",
      round(100 * C[~C.dejure_fit].merged.astype(bool).mean(), 1), "%")

top = (MV.groupby(["type", "activity"]).case_id.nunique().rename("cases").reset_index()
       .sort_values(["cases", "type", "activity"], ascending=[False, True, True], kind="mergesort"))
top.to_csv(RESULTS / "dejure_hotspots.csv", index=False)
mvar = M.groupby("case_id").macro.agg(" > ".join)
nf = C[~C.dejure_fit].index
dv = mvar.reindex(nf).value_counts()
dv.rename("cases").to_csv(RESULTS / "dejure_nonfitting_variants.csv")
print("top non-fitting macro variants:\n", dv.head(12).to_string())
print(top.head(12).to_string(index=False))
for _, r in top.head(8).iterrows():
    record(**{f"dev_{'mm' if r.type.startswith('model') else 'lm'}_{r.activity.lower().replace(' ', '_')}": int(r.cases)})

# deviation hot-spots by chamber of the reading where they happen (explanations for the report)
mm_ref = MV[(MV.activity == "Committee referral")].case_id.unique()
record(dev_missing_referral_cases=len(mm_ref))
# the 'approved and transmitted' log moves: how many are merged iters, how many are not
apm = MV[(MV.type.str.startswith("log")) & (MV.activity == "Approved and transmitted")].case_id.unique()
apm_merged = C.loc[C.index.isin(apm), "merged"].astype(bool)
record(dev_approved_merged=int(apm_merged.sum()), dev_approved_notmerged=int((~apm_merged).sum()))
# the unexpected final approvals: how many happen in cases with more than two readings (shuttle)
fa = MV[(MV.type.str.startswith("log")) & (MV.activity == "Final approval")].case_id.unique()
record(dev_final_multi_reading=int((C.loc[C.index.isin(fa), "n_readings"] > 2).sum()), dev_final_n=len(fa))

# ------------------------------------------------------------ figure: hot-spots
fig, ax = plt.subplots(figsize=(3.5, 2.6))
t = top.head(9).iloc[::-1]
cols = [C_SENATE if s.startswith("log") else C_CAMERA for s in t.type]
ylab = [f"{a} ({'unexpected' if ty.startswith('log') else 'missing'})" for a, ty in zip(t.activity, t.type)]
ax.barh(range(len(t)), t.cases, color=cols)
ax.set_yticks(range(len(t)))
ax.set_yticklabels(ylab)
for y, v in enumerate(t.cases):
    ax.text(v, y, f" {v:,}", va="center", fontsize=6.5)
ax.set_xlabel("cases with the deviation")
ax.set_title("Alignment hot-spots vs. the de jure model")
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=C_CAMERA, label="model move (step missing in log)"),
                    Patch(color=C_SENATE, label="log move (step not allowed)")], loc="lower center", ncol=2,
           fontsize=6, frameon=False)
ax.set_xlim(0, t.cases.max() * 1.25)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(FIGURES / "fig_deviations.pdf")

# ------------------------------------------------------------ (3) rule checking on constitutional rules
rules = []


def add_rule(rid, article, rule, kind, population, n_act, n_viol, note=""):
    rules.append(dict(id=rid, article=article, rule=rule, kind=kind, population=population, activations=int(n_act),
                      violations=int(n_viol), pct=round(100 * n_viol / n_act, 1) if n_act else np.nan, note=note))


laws = C[C.is_law]
# R1 bicameral approval: an enacted law is approved by both chambers
appr_ch = E[E.stage.isin(["APPROVED", "FINAL"])].groupby("case_id").chamber.agg(lambda s: set(s) & {"C", "S"})
r1 = np.array([len(appr_ch.get(c, set())) == 2 for c in laws.index])
add_rule("R1", "Art. 70", "Every law is approved by both chambers (bicameral approval)", "cardinality",
         "enacted laws", len(laws), (~r1).sum())
# R2 committee before floor: within each reading, approval/floor preceded by a committee referral
rd = E[E.chamber.isin(["C", "S"])].sort_values(["case_id", "order"])
first_ref = rd[rd.stage == "ASSIGNED"].groupby(["case_id", "reading_no"]).order.min()
dec = rd[rd.stage.isin(["FLOOR", "APPROVED", "FINAL"])].groupby(["case_id", "reading_no"]).order.min()
j = pd.concat([dec.rename("dec"), first_ref.rename("ref")], axis=1).dropna(subset=["dec"])
r2_viol = j.ref.isna() | (j.ref > j.dec)
add_rule("R2", "Art. 72(1)", "A reading reaches the floor/approval only after a committee referral", "precedence",
         "readings with floor or approval", len(j), r2_viol.sum())
r2_by_ch = j.assign(v=r2_viol).reset_index().merge(
    rd[["case_id", "reading_no", "chamber"]].drop_duplicates(["case_id", "reading_no"]), on=["case_id", "reading_no"])
record(r2_viol_C=int(r2_by_ch[r2_by_ch.chamber == "C"].v.sum()), r2_viol_S=int(r2_by_ch[r2_by_ch.chamber == "S"].v.sum()))
# R3 reserve of assembly: no deliberating/legislative seat for constitutional, decree-law conversion, budget bills
delib = E[E.activity.str.contains("deliberating seat")].case_id.unique()
ratif = C.title_it.str.contains(r"\b[Rr]atifica\b|\b[Aa]desione\b", na=False)   # word match: not 'ratificato'
reserved = C[C.bill_type.isin(["Constitutional", "Decree-law conversion", "Budget"]) | ratif]
add_rule("R3", "Art. 72(4)", "No deliberating seat for constitutional, ratification, budget (and conversion) bills",
         "exclusiveness", "reserved bills", len(reserved), reserved.index.isin(delib).sum(),
         "conversion bills are reserved by the rules of procedure")
record(r3_reserved_ratifications=int(ratif.sum()))
record(n_deliberating_cases=len(delib), n_deliberating_laws=int(C.loc[C.index.isin(delib)].is_law.sum()))
# R4 promulgation within one month of the final approval
pr = laws[laws.bill_type != "Constitutional"].dropna(subset=["law_date", "final_approval"])  # art. 138 differs
lag = (pr.law_date - pr.final_approval).dt.days
(RESULTS / "r4_outliers.csv").write_text(pr.assign(lag=lag)[lag > 31][["lag", "final_approval", "law_date",
                                                                         "title_it"]].to_csv())
add_rule("R4", "Art. 73(1)", "Promulgation within one month after the final approval (non-constitutional laws)",
         "temporal", "laws with both dates", len(pr), ((lag > 31) | (lag < 0)).sum(),
         f"median {lag.median():.0f} days, max {lag.max():.0f}, {int((lag < 0).sum())} negative")
record(promulg_lag_median=float(lag.median()), promulg_lag_p90=float(lag.quantile(.9)), promulg_lag_max=int(lag.max()),
       promulg_viol=int((lag > 31).sum()), promulg_negative=int((lag < 0).sum()),
       r4_constitutional_excluded=int((laws.bill_type == "Constitutional").sum()))
# R5 publication right after promulgation (descriptive bound: 30 days)
pub = (laws.gazette_date - laws.law_date).dt.days.dropna()
add_rule("R5", "Art. 73(3)", "Publication in the Gazette shortly after promulgation ($\\leq$ 30 days)", "temporal",
         "laws with both dates", len(pub), (pub > 30).sum(), f"median {pub.median():.0f} days")
record(pub_lag_median=float(pub.median()), pub_lag_max=int(pub.max()), pub_viol=int((pub > 30).sum()))
# decree-laws: decree date from the bill title
dl = C[C.bill_type == "Decree-law conversion"].copy()
dl["pres_lag"] = (dl.presented - dl.dl_date).dt.days
# presentation of the conversion bill vs the decree date (descriptive only: the publication date of the decree,
# from which art. 77(2) counts, is not in the data, so this is not checked as a rule)
dp = dl.dropna(subset=["pres_lag"])
record(dl_pres_within1=round(100 * (dp.pres_lag <= 1).mean(), 1), dl_pres_lag_max=int(dp.pres_lag.max()),
       dl_with_date=len(dp))
# R6 conversion within 60 days (art. 77(3)): Gazette publication of the conversion law vs decree date
conv = dl[dl.is_law].dropna(subset=["gazette_date"])
conv["days_decree"] = (conv.gazette_date - conv.dl_date).dt.days
conv["days_presented"] = (conv.gazette_date - conv.presented).dt.days
c6 = conv.dropna(subset=["days_decree"])
add_rule("R6", "Art. 77(3)", "Conversion law published within 60 days of the decree's publication (proxy: presentation)",
         "temporal", "converted decree-laws", len(conv), (conv.days_presented > 60).sum(),
         f"median {conv.days_presented.median():.0f} days; {int((c6.days_decree > 60).sum())} exceed 60 days from the decree date")
record(conv_days_pres_median=float(conv.days_presented.median()), conv_day60=int((conv.days_presented == 60).sum()),
       conv_ge55=int((conv.days_presented >= 55).sum()),
       conv_days_median=float(c6.days_decree.median()), conv_days_viol=int((c6.days_decree > 60).sum()),
       conv_last5=int((c6.days_decree >= 55).sum()), conv_n=len(c6),
       conv_days_pres_viol=int((conv.days_presented > 60).sum()))
# the conversions over 60 days from the decree date: by how much, and how many had the bill presented after that date
late = c6[c6.days_decree > 60]
record(conv_days_viol_excess_max=int((late.days_decree - 60).max()) if len(late) else 0,
       conv_days_viol_pres_late=int((late.pres_lag > 0).sum()))
conv[["dl_date", "presented", "final_approval", "law_date", "gazette_date", "days_decree", "days_presented",
      "first_chamber", "n_readings", "legislature"]].to_csv(RESULTS / "dl_conversions.csv")
# R7 constitutional bills: two deliberations per chamber at >= 3 months (art. 138) - Chamber-side statuses
cst = E[E.activity_it.str.contains("prima deliberazione|seconda deliberazione", na=False) & E.chamber.eq("C")]
first_d = cst[cst.activity_it.str.contains("prima")].groupby("case_id").timestamp.min()
second_d = cst[cst.activity_it.str.contains("seconda")].groupby("case_id").timestamp.min()
pair = pd.concat([first_d.rename("first"), second_d.rename("second")], axis=1).dropna()
gap = (pair["second"] - pair["first"]).dt.days
add_rule("R7", "Art. 138(1)", "Constitutional laws: second deliberation $\\geq$ 3 months after the first (Chamber)",
         "temporal", "constitutional bills with both deliberations", len(pair), (gap < 90).sum(),
         f"intervals (days): {', '.join(str(int(x)) for x in sorted(gap))}" if len(gap) else "")
# R8 alternation of chambers between consecutive readings (shuttle integrity)
rr = pd.read_csv(ROOT / "data/processed/en/readings_en.csv").sort_values(["case_id", "reading_no"])
rr = rr[rr.case_id.isin(done_ids)]
rr["prev"] = rr.groupby("case_id").chamber.shift()
alt = rr.dropna(subset=["prev"])
add_rule("R8", "Art. 70 / Rules", "Consecutive readings alternate between the chambers", "ordering",
         "reading transitions", len(alt), (alt.chamber == alt.prev).sum())
# R9 every transmission is received by the other chamber (closed cases: a pending bill may be in transit)
nomerged = C.index[~C.merged.astype(bool)]
sent = E[(E.stage == "APPROVED") & E.case_id.isin(nomerged)].groupby("case_id").size()
recv = E[(E.stage == "START") & E.activity.str.contains("Received")].groupby("case_id").size()
both = pd.concat([sent.rename("s"), recv.rename("r")], axis=1).fillna(0)
miss = (both.s - both.r).clip(lower=0)
add_rule("R9", "Art. 70", "Every approval-and-transmission is followed by a reception", "response",
         "transmissions (merged iters excluded)", int(both.s.sum()), int(miss.sum()))
mc = miss[miss > 0].index
record(r9_cases=len(mc), r9_xvii=int((C.loc[mc, "legislature"] == "XVII").sum()),
       r9_lapsed=int((C.loc[mc, "outcome"] == "Lapsed at end of legislature").sum()),
       r9_laws=int(C.loc[mc, "is_law"].sum()))

R = pd.DataFrame(rules)
R.to_csv(RESULTS / "rules.csv", index=False)
print(R[["id", "article", "activations", "violations", "pct", "note"]].to_string(index=False))
# rule fitness as in L7 s.21 = share of rules satisfied by every trace; we also report the share of respected
# activations (each rule weighted by the number of cases/readings it applies to)
sat = 1 - R.violations.sum() / R.activations.sum()
record(rules_fitness=round(sat, 4), rules_total_activations=int(R.activations.sum()),
       rules_total_violations=int(R.violations.sum()), rules_fitness_slide=round(float((R.violations == 0).mean()), 2),
       rules_never_violated=int((R.violations == 0).sum()), rules_n=len(R))
for _, r in R.iterrows():
    record(**{f"{r.id}_act": int(r.activations), f"{r.id}_viol": int(r.violations)})

lines = [r"\begin{tabular}{@{}llp{6.1cm}lrr@{}}", r"\toprule",
         r"ID & Source & Rule & Type & Activ. & Viol. \\", r"\midrule"]
for _, r in R.iterrows():
    lines.append(f"{r.id} & {r.article} & {r.rule} & {r.kind} & {r.activations:,} & {r.violations:,} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "rules.tex").write_text("\n".join(lines))
C.reset_index()[["case_id", "dejure_fitness"]].to_csv(RESULTS / "dejure_fitness_by_case.csv", index=False)
