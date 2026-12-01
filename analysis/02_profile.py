#!/usr/bin/env python3
"""Event-log profiling (PM2 'data collection / processing' + first sanity checks, L8 s.9-17).

Outputs: results/log_stats.csv, results/validation_official.csv, report/tables/log_stats.tex,
         report/figures/fig_dotted.pdf (dotted chart + monthly events), numbers.json entries.
Run:  python3 analysis/02_profile.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import (C_CAMERA, C_LAW, C_NEUTRAL, C_SENATE, FIGURES, LEGISLATURES, RESULTS, ROOT, load_cases,
                 load_events, record, setup_mpl)

setup_mpl()
TAB = ROOT / "report" / "tables"
TAB.mkdir(parents=True, exist_ok=True)
E_all = load_events(main=False)
E = E_all[~E_all.is_consultative]
C = load_cases()

# ------------------------------------------------------------ 1. log statistics per legislature
var = E.groupby("case_id").activity.agg(tuple)
C["variant"] = C.case_id.map(var)
rows = []
for leg in ["XVII", "XVIII", "XIX", "All"]:
    cc = C if leg == "All" else C[C.legislature == leg]
    ee = E[E.case_id.isin(cc.case_id)]
    rows.append(dict(
        legislature=leg, cases=len(cc), events=len(ee),
        consultative=int(E_all[E_all.case_id.isin(cc.case_id)].is_consultative.sum()),
        activities=ee.activity.nunique(), variants=cc.variant.nunique(),
        ev_per_case=round(len(ee) / len(cc), 2), multi_reading=int((cc.n_readings > 1).sum()),
        laws=int(cc.is_law.sum()), law_rate=round(100 * cc.is_law.mean(), 1),
        dl=int((cc.bill_type == "Decree-law conversion").sum()),
        gov=int((cc.initiative == "Government").sum())))
S = pd.DataFrame(rows)
S.to_csv(RESULTS / "log_stats.csv", index=False)
print(S.to_string(index=False))

# LaTeX table (generated, so that report numbers cannot drift from the data)
lines = [r"\begin{tabular}{lrrrr}", r"\toprule",
         r" & XVII & XVIII & XIX & All \\", r"\midrule"]
lab = [("cases", "Cases (legislative iters)"), ("events", "Events (main log)"),
       ("consultative", "Consultative-opinion events (excluded)"), ("activities", "Distinct activities"),
       ("variants", "Distinct variants"), ("ev_per_case", "Events per case"),
       ("multi_reading", "Cases with $\\geq$2 readings"), ("laws", "Enacted laws"), ("law_rate", "Enactment rate (\\%)"),
       ("dl", "Decree-law conversion bills"), ("gov", "Government-initiative cases")]
for k, name in lab:
    vals = []
    for leg_, v in zip(S.legislature, S[k]):
        cell = (f"{v:,.2f}" if isinstance(v, float) and k == "ev_per_case" else
                (f"{v:.1f}" if isinstance(v, float) else f"{int(v):,}"))
        if k == "law_rate" and leg_ in ("XIX", "All"):
            cell += "$^{\\dagger}$"   # XIX still in progress: open bills are in the denominator
        vals.append(cell)
    lines.append(f"{name} & " + " & ".join(vals) + r" \\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "log_stats.tex").write_text("\n".join(lines))

tot = S[S.legislature == "All"].iloc[0]
vc = C.variant.value_counts()
record(n_cases=int(tot.cases), n_events_main=int(tot.events), n_events_consultative=int(tot.consultative),
       n_activities_main=int(tot.activities), n_variants=int(tot.variants),
       n_variants_singleton=int((vc == 1).sum()), top10_variant_share=round(100 * vc.head(10).sum() / len(C), 1),
       n_multi_reading=int(tot.multi_reading), n_laws=int(tot.laws), law_rate=float(tot.law_rate),
       n_dl_cases=int(tot.dl))
# shares of the whole log quoted in the discussion (enacted / failed / still pending)
pending = C.outcome.str.startswith("Pending")
absorbed = C.outcome.isin(["Absorbed", "Split off"])
record(n_merged=int(C.merged.astype(bool).sum()))
record(laws_no_gazette=int((C.is_law & C.gazette_date.isna()).sum()))
record(share_not_law=round(100 * (~C.is_law).mean()), share_failed=round(100 * (~C.is_law & ~pending).mean()),
       share_pending=round(100 * pending.mean()), n_pending=int(pending.sum()),
       share_failed_own_iter_noabsorbed=round(100 * (~C.is_law & ~pending & ~absorbed).mean(), 1),
       law_rate_xix_closed=round(100 * C[(C.legislature == "XIX") & ~pending].is_law.mean(), 1),
       share_initiative_unknown=round(100 * C.initiative.astype(str).str.startswith("Unknown").mean(), 1))
# outcomes
oc = C.groupby(["legislature", "outcome"]).size().unstack(fill_value=0)
oc.to_csv(RESULTS / "outcomes_by_legislature.csv")
for k, v in C.outcome.value_counts().items():
    record(**{"outcome_" + "".join(ch for ch in k.lower() if ch.isalnum()): int(v)})

# ------------------------------------------------------------ 2. external validation (L8 s.20)
# Official figures for the XVIII legislature, Camera dei deputati, "La produzione normativa nella XVIII
# legislatura" (temi.camera.it, 12 Oct 2022): 315 laws, 104 conversion laws, 41 lapsed decree-laws, 4 budget laws.
x18 = C[C.legislature == "XVIII"]
val = pd.DataFrame([
    ("Laws approved", 315, int(x18.is_law.sum())),
    ("Decree-law conversion laws", 104, int((x18.is_law & x18.bill_type.eq("Decree-law conversion")).sum())),
    ("Lapsed decree-laws", 41, int((x18.outcome == "Decree-law lapsed").sum())),
    ("Constitutional laws", 4, int((x18.is_law & x18.bill_type.eq("Constitutional")).sum())),
], columns=["indicator", "official", "our_log"])
val.to_csv(RESULTS / "validation_official.csv", index=False)
print(val.to_string(index=False))
record(val_laws_off=315, val_laws_ours=int(val.our_log[0]), val_dl_off=104, val_dl_ours=int(val.our_log[1]),
       val_lapsed_off=41, val_lapsed_ours=int(val.our_log[2]))

# ------------------------------------------------------------ 3. dotted chart + monthly activity (L10 s.11)
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6), gridspec_kw={"width_ratios": [1.25, 1]})
ax = axes[0]
laws = C[C.is_law].sort_values("start")
laws["y"] = np.arange(len(laws))
EL = E[E.case_id.isin(laws.case_id)].merge(laws[["case_id", "y"]], on="case_id")
for ch, col, lab_ in [("C", C_CAMERA, "Chamber event"), ("S", C_SENATE, "Senate event"),
                      ("P", C_LAW, "Promulgation / Gazette")]:
    d = EL[EL.chamber == ch]
    ax.scatter(d.timestamp, d.y, s=0.6, c=col, lw=0, label=lab_, rasterized=True)
for leg, (s, e) in LEGISLATURES.items():
    ax.axvline(s, color="k", lw=0.6, ls="--")
    ax.text(s + pd.Timedelta(days=60), len(laws) * 0.97, leg, fontsize=7, va="top")
ax.set_ylabel("enacted laws (sorted by start)")
ax.set_title("(a) Dotted chart of the %d enacted laws" % len(laws))
ax.legend(loc="center left", markerscale=8, fontsize=6.5)
ax.set_ylim(-5, len(laws) + 5)

ax = axes[1]
m = E.assign(month=E.timestamp.dt.to_period("M").dt.to_timestamp())
m = m[(m.month >= "2013-03-01") & (m.month <= "2026-10-01")]
for ch, col, lab_ in [("C", C_CAMERA, "Chamber"), ("S", C_SENATE, "Senate")]:
    s = m[m.chamber == ch].groupby("month").size()
    ax.plot(s.index, s.values, color=col, lw=0.8, label=lab_)
for leg, (s, e) in LEGISLATURES.items():
    ax.axvline(s, color="k", lw=0.6, ls="--")
ax.set_title("(b) Events per month (main log)")
ax.legend(loc="upper right")
ax.set_ylabel("events")
fig.autofmt_xdate(rotation=0, ha="center")
for a in axes:
    a.xaxis.set_major_locator(plt.matplotlib.dates.YearLocator(3))
    a.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%Y"))
fig.tight_layout()
fig.savefig(FIGURES / "fig_dotted.pdf")
print("figure: fig_dotted.pdf")

# trace length / variants summary for the text
tl = E.groupby("case_id").size()
exam_cases = set(E.loc[E.stage.isin(["COMMITTEE", "REPORT", "FLOOR", "APPROVED", "FINAL"]), "case_id"])
record(trace_len_median=int(tl.median()), trace_len_max=int(tl.max()),
       share_cases_le3_events=round(100 * (tl <= 3).mean(), 1),
       share_cases_never_examined=round(100 * (1 - C.case_id.isin(exam_cases).mean()), 1))
# same-day ties (Section 2.3): share of cases with at least two events on the same day, whole log and laws
tie = E.groupby("case_id").timestamp.apply(lambda s: s.duplicated().any())
record(ties_cases_pct=round(100 * tie.mean(), 1), ties_laws_pct=round(100 * tie[C[C.is_law].case_id].mean(), 1))
print("trace length median", tl.median(), "| <=3 events:", round(100 * (tl <= 3).mean(), 1), "%")

# number of distinct source labels (for the text of section 2.2)
src_states = E_all.groupby(E_all.source.str.split("/").str[0] + "/" + E_all.source.str.split("/").str[1].str[:8]) \
    .activity_it.nunique()
record(n_labels_camera_states=int(E_all[E_all.source == "camera/statoIter"].activity_it.nunique()),
       n_labels_senate_states=int(E_all[E_all.source.str.contains("statoDdl")].activity_it.nunique()),
       n_labels_total=int(E_all.activity_it.nunique()),
       consultative_share=round(100 * E_all.is_consultative.mean(), 1))
