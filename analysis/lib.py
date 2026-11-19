"""Shared helpers for the analysis scripts (paths, loading, plotting style, number registry).

Every script in analysis/ is run from the repository root, e.g.  python3 analysis/02_profile.py
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_CAMERA = ROOT / "data" / "raw" / "camera"
RAW_SENATO = ROOT / "data" / "raw" / "senato"
PROCESSED = ROOT / "data" / "processed"
EN = PROCESSED / "en"                      # English, enriched logs (built by 01_build_logs.py)
RESULTS = ROOT / "results"                 # tables (csv) and numbers.json
FIGURES = ROOT / "report" / "figures"      # figures used by the LaTeX report
for d in (EN, RESULTS, FIGURES):
    d.mkdir(parents=True, exist_ok=True)

# Legislature start dates (first sitting) and end dates (dissolution / end of term).
LEGISLATURES = {
    "XVII": (pd.Timestamp("2013-03-15"), pd.Timestamp("2018-03-22")),
    "XVIII": (pd.Timestamp("2018-03-23"), pd.Timestamp("2022-10-12")),
    "XIX": (pd.Timestamp("2022-10-13"), pd.Timestamp("2026-11-03")),  # still running: data retrieval date
}
RETRIEVAL_DATE = pd.Timestamp("2026-11-03")


# ---------------------------------------------------------------- loading
def load_events(main: bool = True) -> pd.DataFrame:
    """Stage-level English event log. main=True drops consultative-opinion events (see DATA_NOTES)."""
    df = pd.read_csv(EN / "events_en.csv", parse_dates=["timestamp"], low_memory=False)
    if main:
        df = df[~df["is_consultative"]].copy()
    return df


def load_cases() -> pd.DataFrame:
    date_cols = ["start", "end", "presented", "law_date", "gazette_date", "dl_date", "final_approval"]
    df = pd.read_csv(EN / "cases_en.csv", low_memory=False)
    for c in date_cols:
        if c in df.columns:
            df[c] = pd.to_datetime(df[c])
    return df


def load_readings() -> pd.DataFrame:
    df = pd.read_csv(EN / "readings_en.csv", low_memory=False)
    for c in ("start", "end"):
        df[c] = pd.to_datetime(df[c])
    return df


def to_pm4py(df: pd.DataFrame, activity: str = "activity"):
    import pm4py
    out = df.rename(columns={"case_id": "case:concept:name", activity: "concept:name",
                             "timestamp": "time:timestamp"})
    if activity != "activity" and "activity" in out.columns:
        out = out.drop(columns=["activity"])
    out = out.sort_values(["case:concept:name", "time:timestamp", "order"], kind="stable")
    return pm4py.format_dataframe(out, case_id="case:concept:name", activity_key="concept:name",
                                  timestamp_key="time:timestamp")


# ---------------------------------------------------------------- numbers registry
NUMBERS_FILE = RESULTS / "numbers.json"


def record(**kw):
    """Store numbers quoted in the report (results/numbers.json -> report/numbers.tex)."""
    data = json.loads(NUMBERS_FILE.read_text()) if NUMBERS_FILE.exists() else {}
    for k, v in kw.items():
        if hasattr(v, "item"):
            v = v.item()
        data[k] = v
    NUMBERS_FILE.write_text(json.dumps(data, indent=1, sort_keys=True, default=str))


def fmt_int(x) -> str:
    return f"{int(round(x)):,}"


# ---------------------------------------------------------------- plotting
def setup_mpl():
    import matplotlib as mpl
    mpl.rcParams.update({
        "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
        "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
        "grid.linewidth": 0.5, "lines.linewidth": 1.2,
    })


# Colour roles used consistently across figures
C_CAMERA = "#1f5fa8"   # Chamber of Deputies
C_SENATE = "#b5432f"   # Senate
C_NEUTRAL = "#6b6b6b"
C_LAW = "#2e7d32"
TYPE_COLORS = {"Ordinary": "#1f5fa8", "Decree-law conversion": "#c77c02",
               "Constitutional": "#7b3fa0", "Budget": "#2e7d32"}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
