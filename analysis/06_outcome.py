#!/usr/bin/env python3
"""RQ5 - Why do bills become law (or die)? Variant/attrition analysis and outcome prediction.

* Attrition funnel per initiative (variant analysis of where cases leave the process, L8 s.17, L10 s.6-7).
* Outcome-oriented predictive process monitoring (L10 s.13-22) with an interpretable decision tree, i.e. decision
  mining on the 'enacted?' outcome (L9 s.27-47). Prefix = presentation + first committee referral, so only
  information available early in the case is used (no leakage from later events).
Population: bills first presented in the Chamber of Deputies (initiative and co-sponsors known at presentation).
Outputs: results/outcome_*.csv, report/tables/outcome_models.tex, report/figures/fig_outcome.pdf
Run:  python3 analysis/06_outcome.py
"""
import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import C_CAMERA, C_LAW, C_NEUTRAL, C_SENATE, FIGURES, RESULTS, ROOT, load_cases, load_events, record, setup_mpl

warnings.filterwarnings("ignore")
setup_mpl()
TAB = ROOT / "report" / "tables"
E = load_events(main=True)
C = load_cases()

# ------------------------------------------------------------ attrition funnel (first reading in the Chamber)
cf = C[(C.first_chamber == "C") & ~C.carried_over].copy()
r1 = E[(E.case_id.isin(cf.case_id)) & (E.reading_no == 1) & (E.chamber == "C")]
reached = r1.groupby("case_id").stage.agg(set)
cf["referred"] = cf.case_id.map(lambda c: "ASSIGNED" in reached.get(c, set()))
cf["examined"] = cf.case_id.map(lambda c: bool({"COMMITTEE", "REPORT"} & reached.get(c, set())))
cf["floor"] = cf.case_id.map(lambda c: "FLOOR" in reached.get(c, set()))
cf["approved1"] = cf.case_id.map(lambda c: bool({"APPROVED", "FINAL"} & reached.get(c, set())))
cf["init_grp"] = cf.initiative.where(cf.initiative.isin(["Government", "Parliament"]), "Other")
steps = ["referred", "examined", "floor", "approved1", "is_law"]
labels = ["referred", "examined", "floor", "approved\n(1st ch.)", "enacted"]
F = cf[cf.legislature.isin(["XVII", "XVIII"])].groupby("init_grp")[steps].mean().mul(100).round(1)
F["n"] = cf[cf.legislature.isin(["XVII", "XVIII"])].groupby("init_grp").size()
F.to_csv(RESULTS / "outcome_funnel.csv")
print(F)
for g, r in F.iterrows():
    for s_ in steps:
        record(**{f"funnel_{g.lower()}_{s_}": float(r[s_])})
    record(**{f"funnel_{g.lower()}_n": int(r.n)})

# ------------------------------------------------------------ features at the prefix 'presentation + first referral'
ref = r1[r1.stage == "ASSIGNED"].groupby("case_id").timestamp.min()
X = pd.DataFrame(index=cf.case_id)
X["government"] = (cf.initiative == "Government").values
X["other_initiative"] = (~cf.initiative.isin(["Government", "Parliament"])).values
X["decree_law"] = (cf.bill_type == "Decree-law conversion").values
X["constitutional"] = (cf.bill_type == "Constitutional").values
X["budget"] = (cf.bill_type == "Budget").values
X["ratification"] = cf.title_it.str.contains(r"[Rr]atifica|[Aa]desione", na=False).values
X["delegation"] = cf.title_it.str.contains(r"[Dd]elega al Governo", na=False).values
X["months_into_leg"] = cf.months_into_legislature.values
X["log_cosponsors"] = np.log1p(cf.n_cosponsors.fillna(0)).values
X["referral_delay_days"] = (pd.to_datetime(cf.case_id.map(ref)) - cf.presented).dt.days.clip(lower=0).fillna(999).values
X["joint_committee"] = cf.first_committee.fillna("").str.contains(r"\+").values
X["title_words"] = cf.title_it.fillna("").str.split().str.len().values
for area in ["Constitutional Affairs", "Justice", "Foreign Affairs", "Budget", "Finance", "Culture & Education",
             "Environment & Public Works", "Labour", "Social Affairs & Health", "Productive Activities"]:
    X["committee_" + area.split()[0].lower()] = (cf.first_committee_area == area).values
y = cf.is_law.values
leg = cf.legislature.values
X = X.astype(float)
record(outcome_population=len(X), outcome_positive=int(y.sum()))

train = np.isin(leg, ["XVII", "XVIII"])
Xt, yt = X[train], y[train]
record(outcome_train_n=int(train.sum()), outcome_train_positive=int(yt.sum()))
models = {
    "Decision tree (depth 4)": DecisionTreeClassifier(max_depth=4, min_samples_leaf=40, class_weight="balanced",
                                                      random_state=0),
    "Logistic regression": LogisticRegression(max_iter=2000, class_weight="balanced"),
    "Gradient boosting": GradientBoostingClassifier(random_state=0),
}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
rows = []
for name, mdl in models.items():
    Xs = (Xt - Xt.mean()) / (Xt.std() + 1e-9) if "Logistic" in name else Xt
    p = cross_val_predict(mdl, Xs, yt, cv=cv, method="predict_proba")[:, 1]
    # temporal validation: train on XVII, test on XVIII (concept drift check, L10 s.8)
    a, b = leg[train] == "XVII", leg[train] == "XVIII"
    m2 = mdl.fit(Xs[a], yt[a])
    p2 = m2.predict_proba(Xs[b])[:, 1]
    rows.append(dict(model=name, auc_cv=roc_auc_score(yt, p), ap_cv=average_precision_score(yt, p),
                     bacc_cv=balanced_accuracy_score(yt, p >= (0.5 if "boost" not in name else yt.mean())),
                     auc_temporal=roc_auc_score(yt[b], p2)))
Mo = pd.DataFrame(rows)
Mo.to_csv(RESULTS / "outcome_models.csv", index=False)
print(Mo.round(3).to_string(index=False))
record(base_rate=round(100 * yt.mean(), 2))
for _, r in Mo.iterrows():
    k = r.model.split()[0].lower()
    record(**{f"auc_{k}": round(r.auc_cv, 3), f"auct_{k}": round(r.auc_temporal, 3), f"ap_{k}": round(r.ap_cv, 3),
              f"bacc_{k}": round(r.bacc_cv, 3)})
lines = [r"\begin{tabular}{lcccc}", r"\toprule",
         r"Model & ROC AUC (5-fold CV) & Avg. precision & Bal. accuracy & ROC AUC (XVII$\rightarrow$XVIII) \\",
         r"\midrule"]
for _, r in Mo.iterrows():
    lines.append(f"{r.model} & {r.auc_cv:.3f} & {r.ap_cv:.3f} & {r.bacc_cv:.3f} & {r.auc_temporal:.3f} \\\\")
lines += [r"\bottomrule", r"\end{tabular}"]
(TAB / "outcome_models.tex").write_text("\n".join(lines))

# interpretable tree on XVII+XVIII, permutation importance of the boosting model
tree = DecisionTreeClassifier(max_depth=3, min_samples_leaf=40, class_weight="balanced", random_state=0).fit(Xt, yt)
(RESULTS / "outcome_tree.txt").write_text(export_text(tree, feature_names=list(X.columns), show_weights=True))
gb = GradientBoostingClassifier(random_state=0).fit(Xt, yt)
pi = permutation_importance(gb, Xt, yt, scoring="roc_auc", n_repeats=5, random_state=0)
imp = pd.Series(pi.importances_mean, index=X.columns).sort_values(ascending=False)
imp.to_csv(RESULTS / "outcome_importance.csv")
print(imp.head(10).round(4))
for k, v in imp.head(5).items():
    record(**{f"imp_{k}": round(float(v), 4)})
# enactment rate by simple segments (for the text)
seg = pd.DataFrame({"gov": X.government[train], "rat": X.ratification[train], "law": yt})
for (g_, r_), d in seg.groupby(["gov", "rat"]):
    record(**{f"rate_gov{int(g_)}_rat{int(r_)}": round(100 * d.law.mean(), 1), f"n_gov{int(g_)}_rat{int(r_)}": len(d)})
mi = pd.cut(X.months_into_leg[train], [-1, 12, 24, 36, 48, 80])
rate_m = pd.Series(yt).groupby(mi.values).mean().mul(100).round(2)
rate_m.to_csv(RESULTS / "outcome_rate_by_month.csv")
record(rate_last_year=float(rate_m.iloc[-1]), rate_first_year=float(rate_m.iloc[0]),
       rate_year2=float(rate_m.iloc[1]))
print(rate_m)

# ------------------------------------------------------------ figure
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6), gridspec_kw={"width_ratios": [1, 1.25]})
ax = axes[0]
xs = np.arange(len(steps))
for g, col in [("Government", C_CAMERA), ("Parliament", C_SENATE), ("Other", C_NEUTRAL)]:
    if g in F.index:
        ax.plot(xs, F.loc[g, steps], marker="o", ms=3, color=col, label=f"{g} (n={int(F.loc[g, 'n']):,})")
        ax.text(xs[-1] + 0.1, F.loc[g, "is_law"], f"{F.loc[g, 'is_law']:.1f}%", va="center", fontsize=6.5, color=col)
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=6.3)
ax.set_ylabel("% of bills reaching the stage")
ax.set_ylim(0, 105)
ax.set_xlim(-0.2, len(steps) - 0.4)
ax.set_title("(a) Attrition of Chamber-first bills (XVII-XVIII)")
ax.legend(loc="upper right", fontsize=6.3)
ax = axes[1]
nice = {"government": "government initiative", "ratification": "treaty ratification", "decree_law": "decree-law",
        "months_into_leg": "months into legislature", "log_cosponsors": "log(1+co-sponsors)",
        "referral_delay_days": "days to committee referral", "title_words": "title length (words)",
        "budget": "budget bill", "delegation": "delegation to Government", "joint_committee": "joint committees",
        "constitutional": "constitutional bill", "other_initiative": "regions/CNEL/popular"}
top = imp.head(8)[::-1]
ax.barh([nice.get(k, k.replace("committee_", "committee: ")) for k in top.index], top.values, color=C_CAMERA)
ax.set_xlabel("permutation importance (drop in ROC AUC)")
ax.set_title("(b) What predicts enactment at referral time")
fig.tight_layout()
fig.savefig(FIGURES / "fig_outcome.pdf")
print(export_text(tree, feature_names=list(X.columns), show_weights=True))
