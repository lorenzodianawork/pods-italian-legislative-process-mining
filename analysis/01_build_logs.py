#!/usr/bin/env python3
"""Build the English, enriched event logs used by every other analysis script.

Inputs  : data/raw/camera/*.rdf.zip (Chamber of Deputies dumps) and data/raw/senato/*.csv (Senate extraction)
Outputs : data/processed/en/
            events_en.csv          stage-level event log (one row per event), English labels
            cases_en.csv           one row per case (= legislative iter) with attributes and outcome
            readings_en.csv        one row per reading (passage of the bill in one chamber)
            activity_mapping.csv   original Italian label -> literal English -> stage -> mining activity
            committees_en.csv      committee labels (Italian) -> English policy area
            disco_log.csv          events + case attributes in one flat file (Disco / Apromore / ProM CSV import)
            log_main.xes.gz        XES of the main log (needs pm4py)
          results/cleaning_steps.csv  every data-preparation step with the number of rows it touched

Run from the repository root:  python3 analysis/01_build_logs.py
Only the standard library + pandas are needed (pm4py optional, for the XES export).
"""
from __future__ import annotations

import collections
import html
import io
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import EN, LEGISLATURES, RAW_CAMERA, RAW_SENATO, RESULTS, record  # noqa: E402

LEGS = {"17": "XVII", "18": "XVIII", "19": "XIX"}
CLEAN = []  # (step, description, rows affected)


def step(name, desc, n):
    CLEAN.append((name, desc, int(n)))
    print(f"[clean] {name:<34} {int(n):>7}  {desc}")


# ============================================================ helpers
LINE = re.compile(r'^<([^>]+)>\t<([^>]+)>\t(.*) \.\s*$')


def triples(fn):
    with zipfile.ZipFile(RAW_CAMERA / (fn + ".zip")) as z, z.open(z.namelist()[0]) as fh:
        for line in io.TextIOWrapper(fh, encoding="utf-8", errors="replace"):
            m = LINE.match(line)
            if m:
                yield m.groups()


def key(p):
    return p.rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def lit(o):
    if o.startswith('"'):
        return o[1:o.rfind('"')] if o.count('"') >= 2 else o.strip('"')
    return o.strip("<>")


def clean_text(s: str) -> str:
    s = re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s or "")
    s = s.replace('\\"', '"').replace("\\", "")
    s = html.unescape(html.unescape(s))
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip(' "')


MONTHS = {m: i for i, m in enumerate(["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
                                      "agosto", "settembre", "ottobre", "novembre", "dicembre"], 1)}


def it_date(text):
    """'10 luglio 2023' / "dell'8 giugno 2018" / '1° settembre 2016' -> Timestamp"""
    m = re.search(r"(\d{1,2})\s*(?:°|º)?\s+([a-zA-Z]+)\s+(\d{4})", text or "")
    if m and m.group(2).lower() in MONTHS:
        return pd.Timestamp(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
    return pd.NaT


def dl_date_from_title(title):
    m = re.search(r"decreto-legge\s+(\d{1,2}\s*(?:°|º)?\s+[a-zA-Z]+\s+\d{4})", title or "", re.I)
    return it_date(m.group(1)) if m else pd.NaT


def ymd(s):
    return pd.to_datetime(s, format="%Y%m%d", errors="coerce")


# ============================================================ committees -> English policy areas
CAMERA_ROMAN = {"I": "Constitutional Affairs", "II": "Justice", "III": "Foreign Affairs", "IV": "Defence",
                "V": "Budget", "VI": "Finance", "VII": "Culture & Education", "VIII": "Environment & Public Works",
                "IX": "Transport & Communications", "X": "Productive Activities", "XI": "Labour",
                "XII": "Social Affairs & Health", "XIII": "Agriculture", "XIV": "EU Policies"}
AREA_RULES = [  # order matters (first match wins); used for Senate labels
    (r"costituzional", "Constitutional Affairs"), (r"giustizia", "Justice"),
    (r"esteri e difesa", "Foreign Affairs & Defence"), (r"ester", "Foreign Affairs"), (r"difesa", "Defence"),
    (r"bilancio", "Budget"), (r"finanz", "Finance"), (r"cultura|istruzione", "Culture & Education"),
    (r"ambiente|lavori pubblici|territorio", "Environment & Public Works"),
    (r"trasporti|comunicazioni", "Transport & Communications"),
    (r"industria e agricoltura|industria, commercio, turismo, agricoltura", "Industry & Agriculture"),
    (r"industria|produttive|commercio", "Productive Activities"), (r"agricoltura", "Agriculture"),
    (r"sanit.? e lavoro|affari sociali, sanit", "Social Affairs, Health & Labour"),
    (r"lavoro", "Labour"), (r"sanit|sociali|igiene", "Social Affairs & Health"),
    (r"unione europea|europe|ue\b", "EU Policies"), (r"questioni regionali|regional", "Regional Affairs (bicameral)"),
    (r"legislazione", "Legislation Committee"), (r"vigilanza|inchiesta|antimafia", "Bicameral/Inquiry Committee"),
]


def senate_area(label: str) -> str:
    low = (label or "").lower()
    for pat, area in AREA_RULES:
        if re.search(pat, low):
            return area
    return "Other"


def camera_committee(title: str) -> tuple[str, str]:
    """'Assegnato alla VIII Commissione Ambiente in sede Referente il ...' -> ('C-VIII', 'Environment & Public Works')"""
    t = clean_text(title)
    joint = re.search(r"Commissioni riunite\s+([IVX]+)\b.*?\be\s+([IVX]+)\b", t)
    if joint:
        a, b = joint.group(1), joint.group(2)
        return f"C-{a}+{b}", f"Joint {CAMERA_ROMAN.get(a, a)} + {CAMERA_ROMAN.get(b, b)}"
    single = re.search(r"alla\s+([IVX]+)\s+Commissione", t)
    if single:
        r = single.group(1)
        return f"C-{r}", CAMERA_ROMAN.get(r, "Other")
    return "C-?", "Other"


# ============================================================ activity mapping
# stage codes -> rank used to order events that share the same (day-level) timestamp (L8 s.12)
STAGE_RANK = {"START": 0, "ASSIGNED": 1, "CONSULTATIVE": 1.5, "COMMITTEE": 2, "REPORT": 3, "REFERRED_BACK": 3.5,
              "FLOOR": 4, "APPROVED": 5, "FINAL": 6, "LAW": 7, "GAZETTE": 8, "ABSORBED": 9, "WITHDRAWN": 9,
              "REJECTED": 9, "DL_LAPSED": 9, "RETURNED": 9, "SPLIT": 9, "INADMISSIBLE": 9, "REMOVED": 9,
              "PRESIDENT_REFERRAL": 6.5}
TERMINAL = {"ABSORBED", "WITHDRAWN", "REJECTED", "DL_LAPSED", "RETURNED", "SPLIT", "INADMISSIBLE", "REMOVED"}

# Chamber of Deputies statoIter labels: Italian -> (literal English, stage, who acts: 'self' or 'S')
CAMERA_STATES = {
    "Da assegnare": ("Awaiting assignment to a committee", "START", "self"),
    "Assegnato": ("Assigned to a committee", "ASSIGNED", "self"),
    "In corso di esame in Commissione": ("Under examination in committee", "COMMITTEE", "self"),
    "Concluso l'esame da parte della Commissione. In stato di relazione":
        ("Committee examination concluded, report stage", "REPORT", "self"),
    "Rinviato dall'Assemblea in Commissione": ("Referred back by the floor to the committee", "REFERRED_BACK", "self"),
    "In discussione": ("Under debate on the floor", "FLOOR", "self"),
    "Approvato. Trasmesso al Senato": ("Approved, transmitted to the Senate", "APPROVED", "self"),
    "Approvato con modificazioni. Trasmesso al Senato":
        ("Approved with amendments, transmitted to the Senate", "APPROVED", "self"),
    "Approvato in testo unificato. Trasmesso al Senato":
        ("Approved as a unified text, transmitted to the Senate", "APPROVED", "self"),
    "Approvato in prima deliberazione. Trasmesso al Senato":
        ("Approved in first deliberation, transmitted to the Senate", "APPROVED", "self"),
    "Approvato in testo unificato in prima deliberazione. Trasmesso al Senato":
        ("Approved as a unified text in first deliberation, transmitted to the Senate", "APPROVED", "self"),
    "Approvato in seconda deliberazione con la maggioranza assoluta dei componenti. Trasmesso al Senato":
        ("Approved in second deliberation (absolute majority), transmitted to the Senate", "APPROVED", "self"),
    "Approvato in seconda deliberazione con la maggioranza dei due terzi dei componenti. Trasmesso al Senato":
        ("Approved in second deliberation (two-thirds majority), transmitted to the Senate", "APPROVED", "self"),
    "Approvato, segue Navette": ("Approved, shuttle to the other chamber follows", "APPROVED", "self"),
    "Approvato definitivamente, non ancora pubblicato": ("Finally approved, not yet published", "FINAL", "self"),
    "Approvato definitivamente in seconda deliberazione con la maggioranza dei due terzi dei componenti, non ancora pubblicato":
        ("Finally approved in second deliberation (two-thirds), not yet published", "FINAL", "self"),
    "Approvato definitivamente in seconda deliberazione con la maggioranza assoluta dei componenti, non ancora promulgato":
        ("Finally approved in second deliberation (absolute majority), not yet promulgated", "FINAL", "self"),
    "Approvato definitivamente. Legge": ("Finally approved. Law", "LAW", "self"),
    "Approvato definitivamente in seconda deliberazione con la maggioranza dei due terzi dei componenti.Legge":
        ("Finally approved in second deliberation (two-thirds). Law", "LAW", "self"),
    "Approvato definitivamente dal Senato, non ancora pubblicato":
        ("Finally approved by the Senate, not yet published", "FINAL", "S"),
    "Approvato definitivamente dal Senato. Legge": ("Finally approved by the Senate. Law", "LAW", "S"),
    "Assorbito dall'approvazione di pdl abbinato": ("Absorbed by the approval of a merged bill", "ABSORBED", "self"),
    "Assorbito dalla reiezione di pdl abbinato": ("Absorbed by the rejection of a merged bill", "ABSORBED", "self"),
    "Ritirato": ("Withdrawn", "WITHDRAWN", "self"),
    "Respinto": ("Rejected", "REJECTED", "self"),
    "Decreto-legge decaduto": ("Decree-law lapsed", "DL_LAPSED", "self"),
    "Restituito al Governo per essere ripresentato all'altro ramo":
        ("Returned to the Government to be re-presented in the other chamber", "RETURNED", "self"),
    "Conclusione anomala per stralcio": ("Anomalous conclusion (split into another bill)", "SPLIT", "self"),
    "Non raggiunto il quorum di firme ex art. 71, comma 2, della Costituzione":
        ("Signature quorum of art. 71(2) not reached", "INADMISSIBLE", "self"),
    "Rinviato alle Camere dal Presidente della Repubblica":
        ("Sent back to Parliament by the President (art. 74)", "PRESIDENT_REFERRAL", "self"),
}
# Senate statoDdl (latest state of each reading, with its date)
SENATE_STATES = {
    "da assegn. a commis.": ("Awaiting assignment to a committee", "START"),
    "da assegnare": ("Awaiting assignment to a committee", "START"),
    "assegnato (no esame)": ("Assigned, examination not started", "ASSIGNED"),
    "Assegnato (non ancora iniziato l'esame)": ("Assigned, examination not started", "ASSIGNED"),
    "esame in comm.": ("Under examination in committee", "COMMITTEE"),
    "in relazione": ("Report stage", "REPORT"),
    "concluso l'esame": ("Committee examination concluded", "REPORT"),
    "rinviato ass.->comm.": ("Referred back by the floor to the committee", "REFERRED_BACK"),
    "all'esame assemblea": ("Under debate on the floor", "FLOOR"),
    "rimesso assemblea": ("Remitted from committee to the floor", "FLOOR"),
    "approvato": ("Approved, transmitted to the Chamber", "APPROVED"),
    "appr. con modificaz": ("Approved with amendments, transmitted to the Chamber", "APPROVED"),
    "appr. in t.u.": ("Approved as a unified text, transmitted to the Chamber", "APPROVED"),
    "appr. definit. Legge": ("Finally approved. Law", "FINAL"),
    "appr. def. non pubbl": ("Finally approved, not yet published", "FINAL"),
    "assorbito": ("Absorbed by another bill", "ABSORBED"),
    "ritirato": ("Withdrawn", "WITHDRAWN"),
    "respinto": ("Rejected", "REJECTED"),
    "appr. quest. preg.": ("Rejected by a preliminary question", "REJECTED"),
    "appr. non pass. art.": ("Rejected (vote not to pass to the articles)", "REJECTED"),
    "D-L decaduto": ("Decree-law lapsed", "DL_LAPSED"),
    "restit. al Governo": ("Returned to the Government", "RETURNED"),
    "concl. anomala stral": ("Anomalous conclusion (split into another bill)", "SPLIT"),
    "cancellato dall'OdG": ("Removed from the agenda", "REMOVED"),
    "insussistenza quorum": ("Quorum requirement not met", "INADMISSIBLE"),
    "rinviato camere PdR": ("Sent back to Parliament by the President (art. 74)", "PRESIDENT_REFERRAL"),
}
CH_NAME = {"C": "Chamber", "S": "Senate"}
OTHER = {"C": "S", "S": "C"}


def mining_activity(stage, ch, seat="", received=False):
    """Stage-level activity used for discovery/conformance (chamber-specific, English)."""
    other = CH_NAME[OTHER[ch]] if ch in OTHER else ""
    if stage == "START":
        return f"{ch}: Received from {other}" if received else f"{ch}: Bill presented"
    if stage == "ASSIGNED":
        return f"{ch}: Committee referral (deliberating seat)" if seat in ("deliberante", "Legislativa", "legislativa") \
            else f"{ch}: Committee referral"
    names = {"CONSULTATIVE": "Consultative opinion requested", "COMMITTEE": "Committee examination",
             "REPORT": "Committee report", "REFERRED_BACK": "Referred back to committee",
             "FLOOR": "Floor debate", "APPROVED": f"Approved, sent to {other}", "FINAL": "Final approval",
             "ABSORBED": "Absorbed into another bill", "WITHDRAWN": "Withdrawn", "REJECTED": "Rejected",
             "DL_LAPSED": "Decree-law lapsed", "RETURNED": "Returned to Government", "SPLIT": "Split off",
             "INADMISSIBLE": "Inadmissible", "REMOVED": "Removed from agenda",
             "PRESIDENT_REFERRAL": "Sent back by the President"}
    if stage == "LAW":
        return "Law promulgated"
    if stage == "GAZETTE":
        return "Published in Official Gazette"
    return f"{ch}: {names[stage]}"


# ============================================================ 1. Chamber of Deputies dumps
print("Parsing Chamber of Deputies dumps ...")
ATTO_KEEP = {"rif_leg", "rif_natura", "iniziativa", "date", "title", "description", "identifier", "rif_statoIter",
             "rif_assegnazione", "rif_trasmissione", "rif_abbinamento", "rif_relatore", "altro_firmatario"}
atti = collections.defaultdict(lambda: collections.defaultdict(list))
for fn in ("atto.rdf", "atto-19.rdf"):
    for s, p, o in triples(fn):
        k = key(p)
        if k in ATTO_KEEP:
            atti[s.rsplit("/", 1)[-1]][k].append(lit(o))
atti = {a: d for a, d in atti.items()
        if re.match(r"^ac\d+_", a) and d.get("rif_leg") and d["rif_leg"][0].rsplit("_", 1)[-1] in LEGS}
print("  atti (XVII-XIX):", len(atti))


def load_resources(fns, wanted):
    out = collections.defaultdict(dict)
    multi = collections.defaultdict(list)
    for fn in fns:
        for s, p, o in triples(fn):
            k = key(p)
            if k == "rif_organo":
                multi[s].append(lit(o))
            elif k in wanted and not p.endswith("22-rdf-syntax-ns#type"):
                out[s].setdefault(k, lit(o))
    return out, multi


stato, _ = load_resources(("statoIter.rdf", "statoIter-19.rdf"), {"type", "date"})
assegn, assegn_org = load_resources(("assegnazione.rdf", "assegnazione-19.rdf"), {"date", "sede", "title"})
trasm, _ = load_resources(("trasmissione.rdf", "trasmissione-19.rdf"), {"date", "provenance", "title"})

camera_rows = []
for a, d in atti.items():
    leg = d["rif_leg"][0].rsplit("_", 1)[-1]
    natura = d["rif_natura"][0].rsplit("/", 1)[-1] if d.get("rif_natura") else ""
    desc = clean_text(d["description"][0]) if d.get("description") else ""
    law = re.match(r"Legge\s+(\d+)\s+(?:del|dell'|dell’)\s*(.*?)\s+pubblicata nella Gazzetta Ufficiale n\.\s*(\d+)"
                   r"\s+(?:del|dell'|dell’)\s*(.*)", desc)
    camera_rows.append(dict(
        atto=a, leg=leg, number=a.split("_", 1)[1], natura=natura,
        initiative=(d.get("iniziativa") or [""])[0], presented=ymd((d.get("date") or [""])[0]),
        title=clean_text((d.get("title") or [""])[0]),
        law_no=int(law.group(1)) if law else None, law_date=it_date(law.group(2)) if law else pd.NaT,
        gazette_date=it_date(law.group(4)) if law else pd.NaT,
        n_merged=len(d.get("rif_abbinamento", [])), n_rapporteurs=len(d.get("rif_relatore", [])),
        n_cosponsors=len(d.get("altro_firmatario", [])),
        statoIter=d.get("rif_statoIter", []), assegn=d.get("rif_assegnazione", []),
        trasm=d.get("rif_trasmissione", [])))
CAM = pd.DataFrame(camera_rows).set_index("atto")
print("  atti with a law description:", int(CAM.law_no.notna().sum()))

# ============================================================ 2. Senate extraction
print("Loading Senate extraction ...")
DDL = pd.read_csv(RAW_SENATO / "ddl.csv", dtype=str)
DDL = DDL[DDL.legislatura.isin(LEGS)].copy()
DDL["dataPresentazione"] = pd.to_datetime(DDL.dataPresentazione, errors="coerce")
DDL["dataStatoDdl"] = pd.to_datetime(DDL.dataStatoDdl, errors="coerce")
FASE = re.compile(r"^([CS])\.(\d+)(-[A-Za-z]+)?$")


def suffix_rank(fase):
    m = re.search(r"-([A-Z]+)$", fase or "")
    return 0 if not m or m.group(1) == "BIS" else (ord(m.group(1)[0]) - ord("A"))


DDL["suf"] = DDL.fase.map(suffix_rank)
DDL = DDL.sort_values(["idDdl", "dataPresentazione", "suf", "ramo"])
DDL["reading_no"] = DDL.groupby("idDdl").cumcount() + 1
DDL["n_readings"] = DDL.groupby("idDdl").idDdl.transform("size")
step("senate_reading_order", "reading order recomputed from presentation dates (progressivoIter is unreliable)",
     (DDL.reading_no.astype(str) != DDL.progressivoIter).sum())

ASS = pd.read_csv(RAW_SENATO / "assegnazioni.csv", dtype=str)
ASS["dataAssegnazione"] = pd.to_datetime(ASS.dataAssegnazione, errors="coerce")
ASS["label"] = ASS.label.fillna("").map(clean_text)
ASS = ASS[ASS.ddl.isin(DDL.ddl)]
ASS = ASS.drop_duplicates()

# ============================================================ 3. map Camera atti to Senate readings
DDL["camera_atto"] = None
is_c = DDL.ramo == "C"
cand = "ac" + DDL.legislatura + "_" + DDL.fase.str[2:].str.upper()
DDL.loc[is_c, "camera_atto"] = cand[is_c].where(cand[is_c].isin(CAM.index))
matched = DDL.camera_atto.dropna()
unmatched_atti = sorted(set(CAM.index) - set(matched))
step("camera_atti_matched", "Camera bills attached to a Senate iter via (legislature, bill number)", len(matched))
step("camera_atti_unmatched", "Camera bills that could not be attached to an iter (excluded)", len(unmatched_atti))
step("camera_readings_without_dump", "Chamber readings known only from Senate data (Senate fallback used)",
     (is_c & DDL.camera_atto.isna()).sum())

# ============================================================ 4. events
ev = []  # dicts


def add(case_iter, reading, ch, ts, stage, it, en, source, seat="", resource="", resource_area="", received=False,
        fase=""):
    if pd.isna(ts):
        return
    ev.append(dict(idDdl=case_iter, reading_no=reading, chamber=ch, timestamp=ts, stage=stage,
                   activity=mining_activity(stage, ch, seat, received), activity_en=en, activity_it=it,
                   source=source, seat=seat, resource=resource, resource_area=resource_area, fase=fase,
                   is_consultative=(stage == "CONSULTATIVE")))


rd_by_iter = {k: g for k, g in DDL.groupby("idDdl")}
n_dup_reception = 0
for _, r in DDL.iterrows():
    it_, rn, ch, received = r.idDdl, r.reading_no, r.ramo, (r.presentatoTrasmesso == "trasmesso")
    if ch == "C" and isinstance(r.camera_atto, str):
        A = CAM.loc[r.camera_atto]
        starts = []
        for sid in A.statoIter:
            s = stato.get(sid)
            if not s or "type" not in s:
                continue
            it_lab = s["type"].strip()
            en, stage, who = CAMERA_STATES.get(it_lab, (it_lab, "OTHER", "self"))
            ts = ymd(s.get("date", ""))
            if stage == "OTHER":
                continue
            actor = "S" if who == "S" else "C"
            rno = rn
            if actor == "S":  # event about the Senate recorded in the Chamber's file -> next Senate reading
                later = rd_by_iter[it_].query("ramo == 'S' and reading_no > @rn")
                rno = int(later.reading_no.min()) if len(later) else rn + 0.5
            add(it_, rno, actor, ts, stage, it_lab, en, "camera/statoIter", received=received and stage == "START",
                fase=r.fase)
            if stage == "START":
                starts.append(ts)
        for aid in A.assegn:
            s = assegn.get(aid)
            if not s:
                continue
            seat = s.get("sede", "")
            code, area = camera_committee(s.get("title", ""))
            add(it_, rn, "C", ymd(s.get("date", "")), "ASSIGNED",
                f"Assegnazione in Commissione (sede {seat})", f"Assigned to committee ({seat.lower()} seat)",
                "camera/assegnazione", seat=seat, resource=code, resource_area=area, fase=r.fase)
        for tid in A.trasm:
            s = trasm.get(tid)
            if not s:
                continue
            ts = ymd(s.get("date", ""))
            if s.get("provenance") == "Senato":
                # reception at the Chamber: redundant with 'Da assegnare' of the received reading unless missing
                if starts:
                    n_dup_reception += 1
                    continue
                add(it_, rn, "C", ts, "START", "Navetta: trasmesso dal Senato", "Received from the Senate",
                    "camera/trasmissione", received=True, fase=r.fase)
            # transmissions sent by the Chamber are recorded again as reception by the Senate -> skipped
    else:
        src = "senato/ddl" if ch == "S" else "senato/ddl (fallback for Chamber reading)"
        add(it_, rn, ch, r.dataPresentazione, "START",
            "Presentazione" if not received else "Presa in carico (trasmesso)",
            "Bill presented" if not received else f"Received from the {CH_NAME[OTHER[ch]]}", src,
            received=received, fase=r.fase)
        st = SENATE_STATES.get(str(r.statoDdl))
        if st:
            add(it_, rn, ch, r.dataStatoDdl, st[1], f"Stato: {r.statoDdl}", st[0], src.replace("ddl", "statoDdl"),
                received=received and st[1] == "START", fase=r.fase)
step("camera_reception_records_dropped", "Chamber transmission records duplicating the reception of a reading",
     n_dup_reception)
step("camera_sent_records_dropped", "Chamber 'transmitted by the Chamber' records (same date as Senate reception)",
     sum(1 for a in matched for t in CAM.loc[a].trasm if trasm.get(t, {}).get("provenance") == "Camera"))

# Senate committee assignments (vectorised)
SR = DDL[DDL.ramo == "S"][["ddl", "idDdl", "reading_no", "fase"]]
A2 = ASS.merge(SR, on="ddl")
A2["primary"] = A2.tipoCommissione.eq("primaria")
for _, a in A2.iterrows():
    seat = a.sede if isinstance(a.sede, str) else ""
    stage = "ASSIGNED" if a.primary else "CONSULTATIVE"
    it_lab = f"Assegnazione ({a.tipoCommissione}{', sede ' + seat if seat else ''})"
    en = (f"Assigned to committee ({seat or 'primary'} seat)" if a.primary else "Consultative opinion requested")
    num = re.match(r"(\d+)", a.label or "")
    add(a.idDdl, a.reading_no, "S", a.dataAssegnazione, stage, it_lab, en, "senato/assegnazioni", seat=seat,
        resource=f"S-{num.group(1)}" if num else "S-" + (a.label or "?")[:20],
        resource_area=senate_area(a.label), fase=a.fase)

E = pd.DataFrame(ev)
step("events_raw", "events generated from the two sources before cleaning", len(E))

# ---- bills merged into a unified text (testo unificato) that is carried by ANOTHER iter.
# The Chamber records the final approval of the unified text on every merged bill, so these iters show a
# final approval in a chamber where they never had a reading. Convergence problem of the single case notion
# (L12 s.38-39): we keep the iter but drop the borrowed final-approval/law events and set outcome 'Absorbed'.
has_reading = DDL.groupby("idDdl").ramo.agg(set)
fin_ev = E[E.stage.isin(["FINAL", "LAW"])]
borrowed = fin_ev[[ch not in has_reading.get(i, set()) for i, ch in zip(fin_ev.idDdl, fin_ev.chamber)]]
merged_iters = set(borrowed.idDdl)
step("merged_iters_detected", "iters whose final approval belongs to a unified text carried by another iter",
     len(merged_iters))
before = len(E)
E = E[~(E.idDdl.isin(merged_iters) & E.stage.isin(["FINAL", "LAW"]))]
step("borrowed_final_events_dropped", "final-approval/law events dropped from merged iters", before - len(E))

# ---- law promulgation / publication from the Chamber 'description' field
law_info = (DDL.dropna(subset=["camera_atto"]).merge(CAM[["law_no", "law_date", "gazette_date"]],
                                                       left_on="camera_atto", right_index=True))
law_info = law_info.dropna(subset=["law_no"]).sort_values("reading_no").groupby("idDdl").first()
iters_with_desc = set(law_info.index)
merged_desc = law_info[law_info.index.isin(merged_iters)][["law_no"]].assign(year=lambda d: law_info.law_date.dt.year)
law_info = law_info[~law_info.index.isin(merged_iters)]
# repair: a promulgation date after the Gazette publication is impossible (typo in the year of the source record)
bad = law_info.law_date > law_info.gazette_date
fixed = law_info.loc[bad, "law_date"].apply(lambda d: d)  # keep for the log
law_info.loc[bad, "law_date"] = [d.replace(year=g.year) if d.replace(year=g.year) <= g else pd.NaT
                                 for d, g in zip(law_info.loc[bad, "law_date"], law_info.loc[bad, "gazette_date"])]
step("law_date_repaired", "promulgation dates later than the Gazette date (year typo in the source) repaired",
     bad.sum())
# The same law record is attached to every bill merged into it (abbinamento): keep it only on the iter that
# carried the final text (the one with a final-approval event, else the longest iter). The others are
# merged bills -> outcome 'Absorbed' (a convergence effect of the single case notion, L12 s.38-39).
fin_iters = set(E.loc[E.stage == "FINAL", "idDdl"])
law_info["year"] = law_info.law_date.dt.year
law_info["has_final"] = law_info.index.isin(fin_iters)
law_info["nread"] = DDL.groupby("idDdl").reading_no.max().reindex(law_info.index)
law_info = law_info.sort_values(["has_final", "nread"], ascending=False)
dupl = law_info.duplicated(subset=["year", "law_no"], keep="first")
merged_into_law = pd.concat([law_info[dupl][["law_no", "year"]], merged_desc])
law_info = law_info[~dupl]
for i in merged_iters - set(merged_into_law.index):
    merged_into_law.loc[i, ["law_no", "year"]] = [None, None]
step("law_records_on_merged_bills", "law records found on bills merged into another iter (moved to the carrier iter)",
     len(merged_into_law))
before = len(E)
E = E[~((E.stage == "LAW") & E.idDdl.isin(iters_with_desc))]
step("law_status_replaced", "'...Legge' status events replaced by promulgation/publication dates of the law record",
     before - len(E))
lr = []
for it_, r in law_info.iterrows():
    last = rd_by_iter[it_].reading_no.max()
    lr.append(dict(idDdl=it_, reading_no=last + 0.9, chamber="P", timestamp=r.law_date, stage="LAW",
                   activity="Law promulgated", activity_en=f"Law no. {int(r.law_no)} promulgated",
                   activity_it="Promulgazione (descrizione atto)", source="camera/atto.description", seat="",
                   resource="President of the Republic", resource_area="", fase="", is_consultative=False))
    lr.append(dict(idDdl=it_, reading_no=last + 0.95, chamber="P", timestamp=r.gazette_date, stage="GAZETTE",
                   activity="Published in Official Gazette", activity_en="Published in the Official Gazette",
                   activity_it="Pubblicazione in Gazzetta Ufficiale", source="camera/atto.description", seat="",
                   resource="Official Gazette", resource_area="", fase="", is_consultative=False))
E = pd.concat([E, pd.DataFrame(lr).dropna(subset=["timestamp"])], ignore_index=True)
E.loc[E.stage == "LAW", "chamber"] = "P"
step("law_events_added", "promulgation + Gazette publication events from law records", len(lr))

# ---- duplicates: same iter, reading, day and mining activity (e.g. 'Assegnato' status + assignment record)
E["order"] = E.stage.map(STAGE_RANK)
E = E.sort_values(["idDdl", "timestamp", "reading_no", "order", "resource"], ascending=[True, True, True, True, False])
dup = E.duplicated(subset=["idDdl", "reading_no", "timestamp", "activity", "resource"], keep="first") & ~E.is_consultative
step("exact_duplicates_dropped", "duplicate events (same iter, reading, day, activity, resource)", dup.sum())
E = E[~dup]
# same-day referral recorded twice (status without committee + assignment with committee): keep the informative one
E["has_res"] = E.resource.fillna("").ne("")
ref = E[E.stage == "ASSIGNED"]
grp = ref.groupby(["idDdl", "reading_no", "timestamp"])
drop_idx = []
for _, g in grp:
    if len(g) > 1 and g.has_res.any():
        drop_idx += list(g[~g.has_res].index)
step("referral_status_merged", "referral status without committee merged into the same-day assignment record",
     len(drop_idx))
E = E.drop(index=drop_idx)
# same-day START duplicates (presentation + 'awaiting assignment' status)
d2 = E.duplicated(subset=["idDdl", "reading_no", "timestamp", "stage"], keep="first") & E.stage.eq("START")
step("start_duplicates_dropped", "same-day duplicate start-of-reading events", d2.sum())
E = E[~d2]
# Senate final approval recorded by both chambers: keep one per iter/day
d3 = E.duplicated(subset=["idDdl", "timestamp", "activity"], keep="first") & E.stage.eq("FINAL")
step("final_approval_duplicates", "final approval recorded by both chambers on the same day", d3.sum())
E = E[~d3]

# ============================================================ 5. cases
DDL["natura_en"] = DDL.natura.map({"ordinaria": "Ordinary", "costituzionale": "Constitutional",
                                   "di conversione di decreto-legge": "Decree-law conversion",
                                   "di approvazione di bilancio": "Budget"}).fillna("Ordinary")
first = DDL.sort_values("reading_no").groupby("idDdl").first()
cam_by_iter = (DDL.dropna(subset=["camera_atto"]).merge(CAM, left_on="camera_atto", right_index=True)
               .sort_values("reading_no").groupby("idDdl"))
INIT = {"Parlamentare": "Parliament", "Governo": "Government", "Regioni": "Regions", "CNEL": "CNEL",
        "Popolare": "Popular", "Mista (Governo, Parlamentare, Regioni)": "Mixed",
        "Mista (Governo, Parlamentare)": "Mixed"}
cam_first = cam_by_iter.first()
E = E.sort_values(["idDdl", "timestamp", "reading_no", "order"], kind="stable")
grp = E.groupby("idDdl")
cases = pd.DataFrame(index=first.index)
cases["legislature"] = first.legislatura.map(LEGS)
cases["case_id"] = "L" + first.legislatura + "_iter" + first.index.astype(str)
cases["bill_type"] = first.natura_en
cases["first_chamber"] = first.ramo
cases["n_readings"] = first.n_readings
cases["n_shuttles"] = cases.n_readings - 1
cases["chambers"] = DDL.groupby("idDdl").ramo.agg(lambda s: "".join(sorted(set(s))))
cases["initiative"] = cam_first.initiative.map(INIT).reindex(cases.index)
cases.loc[cases.initiative.isna() & cases.bill_type.isin(["Decree-law conversion", "Budget"]), "initiative"] = "Government"
cases["initiative"] = cases.initiative.fillna("Unknown (Senate only)")
cases["title_it"] = cam_first.title.reindex(cases.index).fillna(first.titolo.map(clean_text))
cases["presented"] = first.dataPresentazione
cases["start"] = grp.timestamp.min()
cases["end"] = grp.timestamp.max()
cases["n_events"] = grp.size()
cases["duration_days"] = (cases.end - cases.start).dt.days
cases["n_merged_links"] = cam_by_iter.n_merged.max().reindex(cases.index).fillna(0).astype(int)
cases["n_cosponsors"] = cam_first.n_cosponsors.reindex(cases.index)
cases["n_rapporteurs"] = cam_by_iter.n_rapporteurs.max().reindex(cases.index)
cases["law_no"] = law_info.law_no.reindex(cases.index)
cases["law_date"] = law_info.law_date.reindex(cases.index)
cases["gazette_date"] = law_info.gazette_date.reindex(cases.index)
fin = E[E.stage == "FINAL"].groupby("idDdl").timestamp.max()   # last final approval (a few iters carry two)
cases["final_approval"] = fin.reindex(cases.index)
cases["final_chamber"] = E[E.stage == "FINAL"].groupby("idDdl").chamber.first().reindex(cases.index)
cases["dl_date"] = cases.title_it.map(dl_date_from_title)
cases.loc[cases.bill_type != "Decree-law conversion", "dl_date"] = pd.NaT
# outcome (priority: law > terminal state of the last reading > pending)
last_reading = DDL.groupby("idDdl").reading_no.max()
has_law = E[E.stage.isin(["LAW", "GAZETTE", "FINAL"])].idDdl.unique()
term = E[E.stage.isin(TERMINAL)].sort_values(["idDdl", "reading_no", "timestamp"]).groupby("idDdl").last()
OUT = {"ABSORBED": "Absorbed", "WITHDRAWN": "Withdrawn", "REJECTED": "Rejected", "DL_LAPSED": "Decree-law lapsed",
       "RETURNED": "Returned to Government", "SPLIT": "Split off", "INADMISSIBLE": "Inadmissible",
       "REMOVED": "Removed from agenda"}
cases["outcome"] = None
cases.loc[cases.index.isin(has_law), "outcome"] = "Law"
t_ok = term[term.reading_no >= last_reading.reindex(term.index) - 0.01]
cases.loc[cases.outcome.isna() & cases.index.isin(t_ok.index), "outcome"] = t_ok.stage.map(OUT)
open_mask = cases.outcome.isna()
cases.loc[open_mask & cases.legislature.isin(["XVII", "XVIII"]), "outcome"] = "Lapsed at end of legislature"
cases.loc[open_mask & cases.legislature.eq("XIX"), "outcome"] = "Pending (XIX in progress)"
mi = cases.index.isin(merged_into_law.index) & cases.outcome.ne("Law")
cases.loc[mi, "outcome"] = "Absorbed"
cases["merged_into_law"] = merged_into_law.law_no.reindex(cases.index)
# bills approved as part of a unified text (testo unificato) whose next reading is filed under ANOTHER iter:
# the iter ends with the approval and no reception (convergence, L12 s.38-39) -> merged, outcome 'Absorbed'
lastr = DDL.groupby("idDdl").reading_no.max()
apv = E[E.stage == "APPROVED"]
apv_last = apv[apv.reading_no >= apv.idDdl.map(lastr)]
tu_iters = set(apv_last[apv_last.activity_it.str.contains(r"unificato|t\.u\.", regex=True, na=False)].idDdl)
mtu = cases.index.isin(tu_iters) & cases.outcome.ne("Law")
step("merged_unified_text", "bills approved inside a unified text carried by another iter: outcome 'Absorbed'",
     mtu.sum())
cases.loc[mtu, "outcome"] = "Absorbed"
cases["merged"] = cases.index.isin(tu_iters) | cases.index.isin(merged_iters)
step("merged_bills_outcome", "bills merged into a bill that became law: outcome set to 'Absorbed'", mi.sum())
# Constitutional bills: the final parliamentary approval can be followed by a confirmatory referendum (art. 138).
# The data do not record referendums; the only rejection in our period is the 2016 reform (referendum of
# 4 December 2016), relabelled by hand. Key = idDdl of the iter.
REFERENDUM_REJECTED = {"40899": "Rejected by referendum"}
for k, v in REFERENDUM_REJECTED.items():
    if k in cases.index:
        cases.loc[k, "outcome"] = v
step("manual_outcome_referendum", "constitutional reform approved by Parliament but rejected by referendum (2016)",
     sum(k in cases.index for k in REFERENDUM_REJECTED))
cases["is_law"] = cases.outcome.eq("Law")
leg_start = cases.legislature.map(lambda l: LEGISLATURES[l][0])
cases["months_into_legislature"] = ((cases.presented - leg_start).dt.days / 30.44).round(1)
cases["carried_over"] = (cases.start - leg_start).dt.days < -1
step("cases_carried_over_flagged", "cases whose first event precedes the legislature (old popular/regional bills)",
     cases.carried_over.sum())

# first primary committee of the first reading (resource for root-cause analysis)
ref1 = E[(E.stage == "ASSIGNED") & E.resource.fillna("").ne("")].merge(
    first[["reading_no"]].rename(columns={"reading_no": "r1"}), left_on="idDdl", right_index=True)
ref1 = ref1[ref1.reading_no == ref1.r1].sort_values("timestamp").groupby("idDdl").first()
cases["first_committee"] = ref1.resource.reindex(cases.index)
cases["first_committee_area"] = ref1.resource_area.reindex(cases.index)
cases["n_consultative"] = E[E.is_consultative].groupby("idDdl").size().reindex(cases.index).fillna(0).astype(int)
cases = cases.reset_index()

# ============================================================ 6. readings
R = DDL[["idDdl", "reading_no", "ramo", "fase", "presentatoTrasmesso", "dataPresentazione", "statoDdl"]].copy()
R = R.rename(columns={"ramo": "chamber", "presentatoTrasmesso": "presented_or_received",
                      "dataPresentazione": "start", "statoDdl": "senate_state"})
Eint = E[E.reading_no.isin(R.reading_no.unique()) & E.chamber.isin(["C", "S"])]
end_stage = (Eint[Eint.stage.isin(["APPROVED", "FINAL"] + sorted(TERMINAL))]
             .sort_values("timestamp").groupby(["idDdl", "reading_no"]).agg(end=("timestamp", "first"),
                                                                             end_stage=("stage", "first")))
st = Eint[Eint.stage == "START"].groupby(["idDdl", "reading_no"]).timestamp.min().rename("start_ev")
R = R.merge(end_stage, left_on=["idDdl", "reading_no"], right_index=True, how="left") \
     .merge(st, left_on=["idDdl", "reading_no"], right_index=True, how="left")
R["start"] = R.start_ev.fillna(R.start)
R["duration_days"] = (R.end - R.start).dt.days
R = R.merge(cases[["idDdl", "case_id", "legislature", "bill_type", "initiative", "outcome", "n_readings"]],
            on="idDdl")
R = R.drop(columns=["start_ev"])

# ============================================================ 7. write
E = E.merge(cases[["idDdl", "case_id", "legislature"]], on="idDdl")
E["order"] = E.stage.map(STAGE_RANK)
E = E.sort_values(["case_id", "timestamp", "reading_no", "order"], kind="stable")
E["order"] = E.groupby("case_id").cumcount()
cols = ["case_id", "legislature", "timestamp", "activity", "chamber", "reading_no", "stage", "resource",
        "resource_area", "seat", "activity_en", "activity_it", "source", "fase", "is_consultative", "order"]
E[cols].to_csv(EN / "events_en.csv", index=False)
cases.to_csv(EN / "cases_en.csv", index=False)
R.to_csv(EN / "readings_en.csv", index=False)
amap = (E.groupby(["activity_it", "activity_en", "stage", "activity", "source"]).size().rename("events")
        .reset_index().sort_values(["stage", "activity", "events"], ascending=[True, True, False]))
amap.to_csv(EN / "activity_mapping.csv", index=False)
cm = E[E.resource.fillna("").str.match(r"^[CS]-")].groupby(["chamber", "resource", "resource_area"]).size() \
      .rename("events").reset_index()
cm.to_csv(EN / "committees_en.csv", index=False)
step("events_final", "events in the final English log (incl. consultative opinions)", len(E))
step("events_main", "events in the main log (consultative opinions excluded)", (~E.is_consultative).sum())

# flat file for Disco / Apromore (<= 25 columns) and ProM (XES)
flat = E[~E.is_consultative][["case_id", "timestamp", "activity", "chamber", "reading_no", "resource",
                                "resource_area", "seat", "activity_en"]].merge(
    cases[["case_id", "legislature", "bill_type", "initiative", "first_chamber", "n_readings", "outcome",
           "duration_days", "first_committee_area", "months_into_legislature"]], on="case_id")
# Disco/Apromore/ProM sort events by timestamp: encode the reconstructed same-day order as minutes after midnight
# (timestamp repair by known ordering, L8 s.12). Durations below one day are therefore meaningless.
flat = flat.sort_values(["case_id", "timestamp"], kind="stable")
flat["timestamp"] = flat.timestamp + pd.to_timedelta(flat.groupby(["case_id", "timestamp"]).cumcount(), unit="m")
flat["timestamp"] = flat.timestamp.dt.strftime("%Y-%m-%d %H:%M:%S")
flat.to_csv(EN / "disco_log.csv", index=False)
try:
    import pm4py
    df = flat.rename(columns={"case_id": "case:concept:name", "activity": "concept:name", "timestamp": "time:timestamp"})
    df["time:timestamp"] = pd.to_datetime(df["time:timestamp"])
    for c in ["legislature", "bill_type", "initiative", "first_chamber", "outcome"]:
        df = df.rename(columns={c: "case:" + c})
    df = pm4py.format_dataframe(df, case_id="case:concept:name", activity_key="concept:name",
                                timestamp_key="time:timestamp")
    pm4py.write_xes(df, str(EN / "log_main.xes"))
    import gzip, shutil
    with open(EN / "log_main.xes", "rb") as fi, gzip.open(EN / "log_main.xes.gz", "wb") as fo:
        shutil.copyfileobj(fi, fo)
    (EN / "log_main.xes").unlink()
    print("XES written: data/processed/en/log_main.xes.gz")
except Exception as ex:  # pragma: no cover
    print("XES not written:", ex)

pd.DataFrame(CLEAN, columns=["step", "description", "rows"]).to_csv(RESULTS / "cleaning_steps.csv", index=False)
main = E[~E.is_consultative]
record(n_cases=len(cases), n_events_all=len(E), n_events_main=len(main),
       n_activities_main=main.activity.nunique(), n_camera_atti=len(CAM), n_senate_ddl=len(DDL),
       n_camera_unmatched=len(unmatched_atti), n_laws=int(cases.is_law.sum()))
print("\nDONE.", len(cases), "cases |", len(E), "events |", main.activity.nunique(), "activities (main log)")
print(cases.outcome.value_counts().to_string())
