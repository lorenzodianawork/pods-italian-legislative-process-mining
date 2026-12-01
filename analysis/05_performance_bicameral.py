#!/usr/bin/env python3
"""RQ3 performance, RQ4 bicameral shuttle (navetta), RQ6 decree-law deadline (M4: L9 s.48-62, L10 s.11).

Outputs: results/perf_*.csv, results/bicameral_*.csv, report/figures/fig_performance.pdf,
         report/figures/fig_bicameral.pdf, report/figures/fig_decree.pdf, numbers.json entries.
Run:  python3 analysis/05_performance_bicameral.py
"""
import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import (C_CAMERA, C_LAW, C_NEUTRAL, C_SENATE, FIGURES, LEGISLATURES, RESULTS, RETRIEVAL_DATE, TYPE_COLORS,
                 load_cases, load_events, load_readings, record, setup_mpl)

warnings.filterwarnings("ignore")
setup_mpl()
E = load_events(main=True)
C = load_cases()
R = load_readings()
# Times and the shuttle are measured on the two closed legislatures (XVII-XVIII): in the XIX the bills still pending
# would bias every duration downwards. The decree-law analysis (RQ6) uses all three legislatures (closed cases).
CLOSED = ["XVII", "XVIII"]
laws = C[C.is_law & C.legislature.isin(CLOSED)].copy()
record(n_laws_closed=len(laws))
laws["enact_days"] = (laws.final_approval - laws.presented).dt.days
laws["total_days"] = (laws.gazette_date - laws.presented).dt.days
laws["group"] = np.select(
    [laws.bill_type.eq("Decree-law conversion"), laws.bill_type.eq("Budget"), laws.bill_type.eq("Constitutional"),
     laws.initiative.eq("Government"), laws.initiative.eq("Parliament")],
    ["Decree-law conv.", "Budget", "Constitutional", "Ordinary, Government", "Ordinary, Parliament"],
    "Ordinary, other initiative")

# ------------------------------------------------------------ RQ3: enactment time
g = laws.groupby("group").enact_days.describe(percentiles=[.25, .5, .75])[["count", "25%", "50%", "75%", "mean"]]
g.round(0).to_csv(RESULTS / "perf_enactment_by_group.csv")
print(g.round(0))
for k, r in g.iterrows():
    key = "".join(ch for ch in k.lower() if ch.isalnum())
    record(**{f"enact_{key}_median": int(r["50%"]), f"enact_{key}_n": int(r["count"]),
              f"enact_{key}_mean": int(round(r["mean"]))})
# comparison with the official XVIII averages (Camera dei deputati): Parliament 489 d, Government 333 d, DL 43 d
x18 = laws[laws.legislature == "XVIII"]
cmp = {"Parliament": x18[x18.group == "Ordinary, Parliament"].enact_days.mean(),
       "Government": x18[x18.group == "Ordinary, Government"].enact_days.mean(),
       "DL": x18[x18.group == "Decree-law conv."].enact_days.mean()}
record(x18_mean_parl=int(round(cmp["Parliament"])), x18_mean_gov=int(round(cmp["Government"])),
       x18_mean_dl=int(round(cmp["DL"])), x18_official_parl=489, x18_official_gov=333)
print("XVIII means (ours):", {k: round(v) for k, v in cmp.items()}, "| official: 489 / 333 / 43")

# within-reading bottlenecks in the Chamber (rich data): median days between consecutive stages
ST = ["START", "ASSIGNED", "COMMITTEE", "REPORT", "FLOOR", "APPROVED"]
cam = E[(E.chamber == "C") & E.stage.isin(ST) & E.case_id.isin(C[C.legislature.isin(CLOSED)].case_id)] \
    .sort_values(["case_id", "order"])
first_ts = cam.groupby(["case_id", "reading_no", "stage"]).timestamp.min().unstack()
lawset = set(laws.case_id)
first_ts["is_law"] = [c in lawset for c in first_ts.index.get_level_values(0)]
segs = [("START", "ASSIGNED", "presented -> referral"), ("ASSIGNED", "COMMITTEE", "referral -> examination"),
        ("COMMITTEE", "REPORT", "examination -> report"), ("REPORT", "FLOOR", "report -> floor"),
        ("FLOOR", "APPROVED", "floor -> approval")]
rows = []
for a, b, lab in segs:
    for lw, d in first_ts.groupby("is_law"):
        x = (d[b] - d[a]).dt.days.dropna()
        x = x[x >= 0]
        rows.append(dict(segment=lab, enacted=lw, n=len(x), median=x.median(), mean=x.mean(), p75=x.quantile(.75)))
B = pd.DataFrame(rows)
B.round(1).to_csv(RESULTS / "perf_chamber_segments.csv", index=False)
print(B.round(1).to_string(index=False))
for _, r in B.iterrows():
    key = r.segment.split(" -> ")[0][:4] + "_" + r.segment.split(" -> ")[1][:4]
    record(**{f"seg_{key}_{'law' if r.enacted else 'all'}_median": float(r["median"]),
              f"seg_{key}_{'law' if r.enacted else 'all'}_n": int(r.n)})
# examination waiting time for non-enacted bills (how long a bill waits after referral before being examined)
nl = first_ts[~first_ts.is_law]
never_exam = nl.COMMITTEE.isna() & nl.ASSIGNED.notna()
record(camera_readings_referred_never_examined_pct=round(100 * never_exam.sum() / nl.ASSIGNED.notna().sum(), 1))

# ------------------------------------------------------------ share of bills enacted (closed legislatures)
# Bills first presented in the Chamber in XVII-XVIII (same population as the attrition funnel of RQ5): share enacted
# within 12 months of the presentation and share enacted at all. Every case is closed, so no censoring is needed.
S = C[(C.first_chamber == "C") & ~C.carried_over & C.legislature.isin(CLOSED)].copy()
S["days"] = (S.final_approval - S.presented).dt.days
grp = {"Government": S.initiative.eq("Government"), "Parliament": S.initiative.eq("Parliament"),
       "Other": ~S.initiative.isin(["Government", "Parliament"])}
share = {}
for name, mask in grp.items():
    d = S[mask]
    w12 = 100 * (d.is_law & (d.days <= 365)).mean()
    tot = 100 * d.is_law.mean()
    share[name] = (w12, tot, len(d))
    record(**{f"enacted_{name.lower()}_12m": round(w12, 1), f"enacted_{name.lower()}_total": round(tot, 1),
              f"enacted_{name.lower()}_n": len(d)})
    print(f"{name}: n={len(d)} enacted within 12 months {w12:.1f}% | in total {tot:.1f}%")

# ------------------------------------------------------------ figure: performance
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6), gridspec_kw={"width_ratios": [1.5, 1]})
ax = axes[0]
order = ["Decree-law conv.", "Budget", "Ordinary, Government", "Ordinary, Parliament", "Ordinary, other initiative",
         "Constitutional"]
data = [laws.loc[laws.group == o, "enact_days"].dropna().clip(lower=1) for o in order]
record(n_laws_closed_with_dates=int(sum(len(d) for d in data)))
bp = ax.boxplot(data, vert=False, widths=0.6, showfliers=True, patch_artist=True,
                flierprops=dict(markersize=1.5, alpha=0.4), medianprops=dict(color="k"))
cols = [TYPE_COLORS["Decree-law conversion"], TYPE_COLORS["Budget"], "#1f5fa8", "#6fa0d8", "#a9c5e8",
        TYPE_COLORS["Constitutional"]]
for patch, c in zip(bp["boxes"], cols):
    patch.set_facecolor(c)
    patch.set_alpha(0.75)
ax.set_xscale("log")
ax.set_yticks(range(1, len(order) + 1))
ax.set_yticklabels([f"{o} (n={len(d)})" for o, d in zip(order, data)])
ax.axvline(60, color="k", ls=":", lw=0.8)
ax.text(62, 0.55, "60 days", fontsize=6.5)
ax.set_xlabel("days from presentation to final approval (log scale)")
ax.set_title("(a) Enactment time of the %d laws of XVII-XVIII" % sum(len(d) for d in data))
ax = axes[1]
names = list(share)
yy = np.arange(len(names))
ax.barh(yy + 0.18, [share[n][1] for n in names], height=0.36, color=C_CAMERA, label="enacted (total)")
ax.barh(yy - 0.18, [share[n][0] for n in names], height=0.36, color="#9fb7d4", label="within 12 months")
for y_, n in zip(yy, names):
    ax.text(share[n][1] + 1, y_ + 0.18, f"{share[n][1]:.1f}%", va="center", fontsize=6.5)
    ax.text(share[n][0] + 1, y_ - 0.18, f"{share[n][0]:.1f}%", va="center", fontsize=6.5)
ax.set_yticks(yy)
ax.set_yticklabels([f"{n}\n(n={share[n][2]:,})" for n in names])
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel("% of bills enacted")
ax.set_title("(b) Chamber-first bills, XVII-XVIII")
ax.legend(loc="lower right", fontsize=6.3)
fig.tight_layout()
fig.savefig(FIGURES / "fig_performance.pdf")

# ------------------------------------------------------------ RQ4: bicameral shuttle among enacted laws
# a law needs at least two readings; the few laws with one recorded reading are a data gap and are left out
record(laws_one_reading=int((laws.n_readings < 2).sum()))
lw2 = laws[laws.n_readings >= 2]
laws["readings_cat"] = laws.n_readings.clip(upper=4).map({2: "2 (no shuttle back)", 3: "3", 4: "4+"})
nr = laws.groupby(["legislature", "readings_cat"]).size().unstack(fill_value=0)
nr = nr.reindex(CLOSED)
nr.to_csv(RESULTS / "bicameral_readings_by_leg.csv")
share2 = (lw2.n_readings == 2).mean()
record(laws_two_readings_pct=round(100 * share2, 1), laws_three_plus=int((lw2.n_readings >= 3).sum()),
       laws_shuttle_n=len(lw2))
for l in CLOSED:
    record(**{f"laws_two_readings_{l}": round(100 * (lw2[lw2.legislature == l].n_readings == 2).mean(), 1)})
print("share of laws with exactly two readings:", round(100 * share2, 1))
# reading durations of enacted laws: first vs second vs later readings
RL = R[R.case_id.isin(laws.case_id) & R.duration_days.notna() & (R.duration_days >= 0)].merge(
    laws[["case_id", "group"]], on="case_id")
RL["pos"] = np.where(RL.reading_no == 1, "1st reading", np.where(RL.reading_no == 2, "2nd reading", "3rd+ reading"))
rd = RL.groupby(["group", "pos"]).duration_days.median().unstack()
rd.to_csv(RESULTS / "bicameral_reading_medians.csv")
print(rd)
for grp, row in rd.iterrows():
    key = "".join(ch for ch in grp.lower() if ch.isalnum())
    for pos, v in row.items():
        if pd.notna(v):
            record(**{f"rd_{key}_{pos[:3]}": float(v)})
two = RL[RL.n_readings == 2] if "n_readings" in RL else RL
sec = RL[(RL.pos == "2nd reading") & RL.case_id.isin(laws[laws.n_readings == 2].case_id)]
record(second_reading_le7_pct=round(100 * (sec.duration_days <= 7).mean(), 1),
       second_reading_median_all=float(sec.duration_days.median()))
dl_sec = sec[sec.group == "Decree-law conv."]
record(dl_second_reading_median=float(dl_sec.duration_days.median()),
       dl_second_reading_le7_pct=round(100 * (dl_sec.duration_days <= 7).mean(), 1))
# handover (approval in one chamber -> reception in the other)
ap = E[(E.stage == "APPROVED") & E.case_id.isin(laws.case_id)][["case_id", "reading_no", "timestamp"]]
rc = E[(E.stage == "START") & E.activity.str.contains("Received")][["case_id", "reading_no", "timestamp"]]
rc = rc.assign(reading_no=rc.reading_no - 1)
ho = ap.merge(rc, on=["case_id", "reading_no"], suffixes=("_ap", "_rc"))
hd = (ho.timestamp_rc - ho.timestamp_ap).dt.days
record(handover_median=float(hd.median()), handover_le2_pct=round(100 * (hd <= 2).mean(), 1), handover_n=len(hd))
# first chamber by type (decree-laws alternate between chambers)
fc = laws.groupby(["group", "first_chamber"]).size().unstack(fill_value=0)
fc.to_csv(RESULTS / "bicameral_first_chamber.csv")
for grp, r in fc.iterrows():
    key = "".join(ch for ch in grp.lower() if ch.isalnum())
    record(**{f"first_C_{key}": int(r.get("C", 0)), f"first_S_{key}": int(r.get("S", 0))})

fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.5), gridspec_kw={"width_ratios": [0.8, 1.2]})
ax = axes[0]
pct = nr.div(nr.sum(axis=1), axis=0) * 100
bottom = np.zeros(len(pct))
for col_, c in zip(pct.columns, ["#9fb7d4", "#e0a458", "#b5432f"]):
    ax.bar(pct.index, pct[col_], bottom=bottom, color=c, label=col_, width=0.6)
    for i, v in enumerate(pct[col_]):
        if v > 6:
            ax.text(i, bottom[i] + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=6.5)
    bottom += pct[col_].values
ax.set_ylabel("% of enacted laws")
ax.set_title("(a) Readings per enacted law")
ax.legend(title="readings", loc="lower center", bbox_to_anchor=(0.5, -0.48), ncol=3, fontsize=6.3, title_fontsize=6.5)
ax.set_ylim(0, 100)
ax = axes[1]
groups = ["Decree-law conv.", "Budget", "Ordinary, Government", "Ordinary, Parliament"]
y = np.arange(len(groups))
for j, (pos, col_) in enumerate([("1st reading", C_CAMERA), ("2nd reading", C_SENATE), ("3rd+ reading", C_NEUTRAL)]):
    vals = [rd.loc[g_, pos] if (g_ in rd.index and pos in rd.columns) else np.nan for g_ in groups]
    ax.barh(y + (j - 1) * 0.26, vals, height=0.26, color=col_, label=pos)
    for yy, v in zip(y + (j - 1) * 0.26, vals):
        if pd.notna(v):
            ax.text(v, yy, f" {v:.0f}", va="center", fontsize=6)
ax.set_yticks(y)
ax.set_yticklabels(groups)
ax.set_xscale("symlog", linthresh=10)
ax.set_xlabel("median days in the reading (log scale above 10 days, linear below)")
ax.set_title("(b) Time spent in each reading (enacted laws)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.33), ncol=3, fontsize=6.3)
fig.tight_layout()
fig.savefig(FIGURES / "fig_bicameral.pdf")

# ------------------------------------------------------------ RQ6: decree-law conversion deadline
dl = C[C.bill_type == "Decree-law conversion"].copy()
conv = dl[dl.is_law].copy()
conv["days"] = (conv.gazette_date - conv.presented).dt.days
r1 = R[R.case_id.isin(conv.case_id)]
first_end = r1[r1.reading_no == 1].set_index("case_id").end
conv["first_ch_days"] = (conv.set_index("case_id").index.map(first_end) - conv.presented.values)
conv["first_ch_days"] = pd.to_timedelta(conv["first_ch_days"]).dt.days
conv["rest_days"] = (conv.final_approval - conv.presented).dt.days - conv.first_ch_days
conv["prom_days"] = (conv.gazette_date - conv.final_approval).dt.days
# second reading of the conversions approved with two readings (all legislatures)
r2c = R[R.case_id.isin(conv[conv.n_readings == 2].case_id) & (R.reading_no == 2) & (R.duration_days >= 0)]
record(dl_second_reading_median_all=float(r2c.duration_days.median()),
       dl_second_reading_le7_pct_all=round(100 * (r2c.duration_days <= 7).mean(), 1))
dl_pending = int(dl.outcome.astype(str).str.startswith("Pending").sum())
dl_lapsed_n = int((dl.outcome == "Decree-law lapsed").sum())
record(dl_returned=int((dl.outcome == "Returned to Government").sum()), dl_pending=dl_pending,
       dl_other=int(len(dl) - len(conv) - dl_lapsed_n - (dl.outcome == "Returned to Government").sum() - dl_pending),
       dl_conv_rate_closed=round(100 * len(conv) / (len(dl) - dl_pending), 1),
       dl_first_of60_pct=round(100 * conv.first_ch_days.median() / 60, 1))
record(dl_total=len(dl), dl_converted=len(conv), dl_lapsed=int((dl.outcome == "Decree-law lapsed").sum()),
       dl_conversion_rate=round(100 * len(conv) / len(dl), 1),
       dl_first_ch_median=float(conv.first_ch_days.median()), dl_rest_median=float(conv.rest_days.median()),
       dl_prom_median=float(conv.prom_days.median()), dl_days_median=float(conv.days.median()),
       dl_ge55_pct=round(100 * (conv.days >= 55).mean(), 1), dl_day60_pct=round(100 * (conv.days == 60).mean(), 1),
       dl_first_share_pct=round(100 * (conv.first_ch_days / conv.days).median(), 1),
       dl_three_plus_readings=int((conv.n_readings >= 3).sum()))
lapsed = dl.groupby("legislature").apply(lambda d: pd.Series({"decrees": len(d), "converted": int(d.is_law.sum()),
                                                              "lapsed": int((d.outcome == "Decree-law lapsed").sum())}))
lapsed.to_csv(RESULTS / "dl_by_legislature.csv")
print(lapsed)
for l, r in lapsed.iterrows():
    record(**{f"dl_{l}_n": int(r.decrees), f"dl_{l}_conv": int(r.converted), f"dl_{l}_lapsed": int(r.lapsed)})

fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.4), gridspec_kw={"width_ratios": [1.3, 1]})
ax = axes[0]
bins = np.arange(29.5, conv.days.max() + 1.5, 1)
ax.hist(conv.days.clip(lower=30), bins=bins, color=TYPE_COLORS["Decree-law conversion"], edgecolor="white", lw=0.3)
ax.axvline(60.5, color="k", ls="--", lw=0.9)
ax.text(57.5, ax.get_ylim()[1] * 0.80, "constitutional\nlimit (art. 77)", ha="right", fontsize=6.5)
ax.set_xlim(29.5, 62)
record(dl_conv_below30=int((conv.days < 30).sum()))
ax.set_ylabel("converted decree-laws")
ax.set_title(f"(a) {len(conv)} conversions: {100 * (conv.days >= 55).mean():.0f}% published in the last 6 days")
ax.set_xlabel("days from presentation to Gazette publication (values < 30 shown at 30)")
ax = axes[1]
med = conv.groupby("legislature")[["first_ch_days", "rest_days", "prom_days"]].median().reindex(["XVII", "XVIII", "XIX"])
left = np.zeros(len(med))
for col_, c, lab_ in [("first_ch_days", C_CAMERA, "1st chamber"), ("rest_days", C_SENATE, "2nd chamber (+shuttle)"),
                      ("prom_days", C_LAW, "promulgation + publication")]:
    ax.barh(med.index, med[col_], left=left, color=c, label=lab_, height=0.55)
    for i, v in enumerate(med[col_]):
        ax.text(left[i] + v / 2, i, f"{v:.0f}", ha="center", va="center", fontsize=6.5, color="white")
    left += med[col_].values
ax.axvline(60, color="k", ls="--", lw=0.9)
ax.set_xlabel("median days")
ax.set_title("(b) Median days per phase (medians do not add up)")
ax.invert_yaxis()
h, l_ = ax.get_legend_handles_labels()
fig.legend(h, l_, loc="lower right", ncol=3, fontsize=6.3, bbox_to_anchor=(0.99, 0.0))
fig.tight_layout(rect=[0, 0.07, 1, 1])
fig.savefig(FIGURES / "fig_decree.pdf")
print("figures written")

# ------------------------------------------------------------ resource perspective: committees (L9 s.63-83)
# The Chamber assignment records carry the committee only for a biased subset (mostly examined bills), while the
# Senate records the primary committee of every reading: the resource analysis uses Senate first readings.
TAB = FIGURES.parent / "tables"
EXAMINED = {"esame in comm.", "in relazione", "concluso l'esame", "all'esame assemblea", "rimesso assemblea",
            "rinviato ass.->comm.", "approvato", "appr. con modificaz", "appr. in t.u.", "appr. definit. Legge",
            "appr. def. non pubbl", "respinto", "appr. quest. preg.", "appr. non pass. art."}
s1 = R[(R.chamber == "S") & (R.reading_no == 1) & (R.presented_or_received == "presentato")
       & R.legislature.isin(["XVII", "XVIII"])][["case_id", "senate_state", "start", "end", "end_stage"]]
ref = E[(E.chamber == "S") & (E.stage == "ASSIGNED") & (E.reading_no == 1) & E.resource.fillna("").str.match(r"^S-")] \
    .sort_values("order").groupby("case_id").first()[["resource", "resource_area"]]
K = s1.merge(ref, left_on="case_id", right_index=True, how="left").merge(C[["case_id", "is_law"]], on="case_id")
record(comm_unassigned=int(K.resource.isna().sum()), comm_unassigned_laws=int(K[K.resource.isna()].is_law.sum()))
K["area"] = np.where(K.resource.fillna("").str.contains("riunite", case=False), "Joint committees", K.resource_area)
K["area"] = K["area"].fillna("(no committee assigned)")
K["examined"] = K.senate_state.isin(EXAMINED) | K.end_stage.isin(["APPROVED", "FINAL"])
K["days_to_approval"] = np.where(K.end_stage.isin(["APPROVED", "FINAL"]), (K.end - K.start).dt.days, np.nan)
T = K.groupby("area").agg(bills=("is_law", "size"), examined=("examined", lambda s: 100 * s.mean()),
                          enacted=("is_law", lambda s: 100 * s.mean()), n_appr=("days_to_approval", "count"),
                          days=("days_to_approval", "median")).sort_values("bills", ascending=False)
T.loc[T.n_appr < 10, "days"] = np.nan    # medians on fewer than 10 approved readings are not shown
T.round(1).to_csv(RESULTS / "committees_senate.csv")
print(T.round(1))
top = T[(T.bills >= 100) & (T.index != "(no committee assigned)")]
esc = lambda x: str(x).replace("&", r"\&")
lines = [r"\begin{tabular}{@{}lrrrr@{}}", r"\toprule",
         r"Senate committee (first reading) & Bills & Examined (\%) & Enacted (\%) & Days to approval \\",
         r"\midrule"]
for a, r in top.iterrows():
    lines.append(f"{esc(a)} & {int(r.bills):,} & {r.examined:.1f} & {r.enacted:.1f} & "
                 f"{'--' if pd.isna(r.days) else int(r.days)} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "committees.tex").write_text("\n".join(lines))
big = top
record(comm_n_readings=int(len(K)), comm_n_rows=len(top), comm_n_assigned=int(K.resource.notna().sum()), comm_max_bills_area=big.index[0], comm_max_bills=int(big.bills.iloc[0]),
       comm_max_bills_examined=round(float(big.examined.iloc[0]), 1),
       comm_best_enacted_area=big.enacted.idxmax(), comm_best_enacted=round(float(big.enacted.max()), 1),
       comm_exam_min=round(float(big.examined.min()), 1), comm_exam_max=round(float(big.examined.max()), 1),
       comm_exam_min_area=big.examined.idxmin(), comm_exam_max_area=big.examined.idxmax(),
       comm_overall_examined=round(100 * float(K.examined.mean()), 1))
