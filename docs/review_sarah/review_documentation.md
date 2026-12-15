# Review Documentation – Reviewer B

**Course project:** PODS, "How a Bill Becomes Law in Italy" (process mining of the Italian legislative process)
**Reviewer:** Sarah Marcos Garces, reviewer B
**My part of the report:** Abstract, §4 (de jure model), §5.1 (discovery), §5.2 (conformance), §7, slides 7–8 (and 12)

## 1. Why this document exists

The first draft of the project (code, data, report) was made with an AI assistant. Our review guide therefore says: nothing is trusted until someone re-ran it. This document shows what I checked myself, how, and what came out of it. I checked in two independent ways:

| | Python review | Disco review |
|---|---|---|
| Idea | Re-run the team's scripts, read the code behind my numbers, test claims with my own small checks | Rebuild key claims in a different tool (Disco), without our scripts |
| Question answered | Do the scripts give the numbers in the report? | Are the numbers in the report right, seen from outside? |
| Covers | §4, §5.1, §5.2 (scripts `03`, `04`, `08`, `99`) | Log size, laws, discovery (Fig. 3), nine conformance rules, main hot-spot |
| Cannot cover | Whether the data itself is right | Fitness, precision, alignments (Disco does not have them) |

I used an AI assistant to help with this review (the course allows it). It suggested the filters and check code. I ran everything myself, in my terminal and in Disco, and I decided what goes into the report. Where the assistant only analysed something, I say so.

**Result in one paragraph.** The numbers in my part are reproducible. Disco matches the report exactly for the log size, the laws (1,069 cases, 113 variants), all 16 activity counts of Fig. 3, the start arcs, and rules R1, R3, R4, R5, R8. Disco and Python together found several things that changed the report text (Section 4). They also found open points that I report but could not close (Section 5).

---

## 2. Python review

### 2.1 What I did

| # | Step | Result |
|---|---|---|
| P1 | Installed the environment on Windows (Python, PM4Py, Graphviz) and re-ran `03_discovery.py`, `04_conformance.py`, `08_export_models.py`, `99_numbers_tex.py` with `PYTHONHASHSEED=0` | Runs. Graphviz had to be installed separately. `03` took about 65 minutes, the README says 30. |
| P2 | Compared my numbers with the report. Ran `04` twice | 95.5 % fit, fitness 0.988, 0.726, 52, 33, 18, 12, 6, 2 are identical in both runs and in the report. **One number differs: 556 instead of 555** ("Approved and transmitted (unexpected)"). |
| P3 | Looked at why | The seed does not explain it. Even with the same seed, one single count flips between runs (run 1: "Absorbed (unexpected)" 1, run 2: "Rejected (unexpected)" 1). Optimal alignments are not unique. The report's 555 probably comes from another machine or PM4Py version. |
| P4 | Decision with the team (E6) | Keep the reference numbers 555 / 482 / 73. The difference is documented here, not in the report. Do **not** commit my local results. |
| P5 | Diagnosed the biggest deviation outside the main hot-spots: "Final approval (unexpected)", 52 cases | 46 of the 52 are the 46 enacted laws without publication record (45 of them also without promulgation). The old explanation in the report (31 laws with more than two readings) was wrong. |
| P6 | Why the alignment says "Final approval unexpected" and not "Promulgation missing" | Hand-computed cost on the de jure tree: one log move on "Final approval" costs 1, adding the two missing steps costs at least 2. So the cheaper move is chosen. |
| P7 | Checked the 556 deviations of the main hot-spot | 482 merged bills + 74 others (73 in the report run). Of the 74, 60 end at the end of a legislature and 14 became law. |
| P8 | Checked the precision claim for the Inductive Miner (0.193) on the discovered tree with 9 test traces | The tree accepts traces without any entry point, with both entry points, without promulgation and publication, and many swapped orders. A fully reversed trace costs 3 deviations, so "almost any order" is too strong, "many implausible orders" is right. |
| P9 | Read the code of rule R6 (`04_conformance.py`, lines 240–251) after Disco found a 62-day case | R6 measures from the presentation date to the Gazette date. For `L18_iter47765` the script's presentation date is 2019-05-02, so 60 days; Disco counts from the decree date (2019-04-30), so 62 days. Not an error in the report. |
| P10 | Read the de jure tree (`04_conformance.py`, lines 57–59) | The tree contains `Removed from agenda` as an exit, the log never uses it. The model description in the report is correct. |
| P11 | Constitutional laws | 10 laws, all with at least four readings, 5 fit the model. The others deviate because of recording gaps, not because of art. 138. |

### 2.2 How to reproduce

```powershell
pip install -r requirements.txt            # Graphviz must be installed separately
$env:PYTHONHASHSEED=0
python analysis/04_conformance.py          # runs in a few minutes
python analysis/99_numbers_tex.py          # writes report/numbers.tex
```

Checks for P9 (no output means no R6 violation in the script):

```python
import pandas as pd
d = pd.read_csv('results/dl_conversions.csv')
print(d[d.days_presented > 60].to_string())        # result: Empty DataFrame
c = pd.read_csv('data/processed/en/cases_en.csv')
print(c[c.case_id == 'L18_iter47765'].T)           # presented 2019-05-02, start 2019-04-30, gazette_date 2019-07-01
```

### 2.3 Output of the R6 check (copied from my terminal)

```
Empty DataFrame
Columns: [case_id, dl_date, presented, final_approval, law_date, gazette_date, days_decree, days_presented, first_chamber, n_readings, legislature]
Index: []
```

`L18_iter47765`: `presented` 2019-05-02, `start` 2019-04-30, `dl_date` 2019-04-30, `law_date` 2019-06-25, `gazette_date` 2019-07-01, `duration_days` 62, `bill_type` Decree-law conversion.

---

## 3. Disco review

**Tool:** Disco (Fluxicon). **Logs:** the three exports of the project: `disco_log.csv` (all 18,337 cases), `laws_log.csv` (1,069 enacted laws), `macro_log.csv` (17 abstract activities for conformance).
**Tool version:** Disco 5.0.14
**Method:** each test re-computes one claim of the report with Disco filters and compares it with the report. Statuses: ✅ exact match, ⚠️ deviation (explained or open).
**Screenshots:** `screenshots/disco/<ID>_<description>.png`, at least one per test. File names are listed below. The full protocol with every filter and every result is in `disco_review_protocol.md`.

### 3.1 Results

| ID | Claim checked (report) | Expected | Disco | Status | Screenshot |
|---|---|---|---|---|---|
| I1 | Log size (§2.3) | 18,337 cases / 55,857 events / 35 activities | identical | ✅ | `I1_import_disco_log.png` |
| I2 | Laws sub-log | 1,069 cases | 1,069 cases, 12,474 events, 21 activities | ✅ | `I2_import_laws_log.png` |
| I3 | Macro log | 17 activities | 17 activities, 18,337 cases | ✅ | `I3_import_macro_log.png` |
| A1 | Headline numbers | 287 variants | 287 | ✅ | `A1_statistics_total.png` |
| A2 | Per legislature (Table 6): cases, laws, decree-law conversions, government bills | XVII, XVIII, XIX | all 12 screenshots match | ✅ | `A2_xvii_1..4.png`, `A2_xviii_1..4.png`, `A2_xix_1..4.png` |
| A3 | Validation against official statistics, XVIII | 315 laws, 104 decree-law laws, 41 lapsed, 4 constitutional | 316, 104, 41, 4 | ⚠️ | `A3_xviii_2_decree.png`, `A3_xviii_3_lapsed.png`, `A3_xviii_4_constitutional.png`, `A3_xviii_5_timeframe.png` |
| A5 | "Examined" bills (§5.2) | 5,072 cases | 5,072, but only with the two "Approved, sent to …" activities in the filter | ✅ | `A5_1_not_pending.png`, `A5_2b_examined_with_approved.png`, `A5_3b_examined_closed_with_approved.png` |
| A6 | No consultative opinions in main log | 35 activities | 35, none consultative | ✅ | `A6_activity_list1.png`, `A6_activity_list2.png` |
| A7 | Example case (Delrio law, Table 7) | 17 events, 230 days | identical event by event | ✅ | `A7_case_delrio.png` |
| A8 | Same-day order of events | legal order | correct in 3 cases | ✅ | `A8_case_38765.png`, `A8_case_38770.png` |
| B1 | Variants of the laws | 113, top 36.9 %, top five 80.4 % | 113, 36.86 %, 80.36 % | ✅ | `B1_variants_laws_cases.png` |
| B2 | Activity counts of Fig. 3 | 16 values | all 16 identical | ✅ | `B2_laws_activities.png` |
| B3 | Start arcs of Fig. 3 | 548 (Chamber), 520 (Senate) | 548, 520, plus 1 anomalous case | ✅ | `B3_start_committee_referral_case.png` |
| B4 | Structure and arc numbers of Fig. 3 | same map | same activities and arcs, 2 extra arcs with frequency 1 | ✅ | `B4_map_paths_filtered.png` |
| B5 | Self-loop of the Senate's committee referral appears in the top five variants (why Alpha fails) | yes | yes (27 cases with the loop) | ✅ | `B5_1_follower_s_referral_loop.png`, `B5_2_top5_map.png` |
| C1 | Macro log: 9 regular activities, 8 exits | as in §5.2 | 17 activities, but exit "Sent back by the President" instead of "Removed from agenda" | ⚠️ | `C1_macro_activities.png` |
| C2 | R1: both chambers approve | 1,067 of 1,069 | 1,067 | ✅ | `C2_R1.png` |
| C3 | R2: committee before floor | violations exist, rare | 2 + 0 + 16 cases (case level, script counts readings) | ⚠️ | `C3_1…3_*.png` |
| C4 | R3: deliberating seat | 0 violations, 101 bills, 59 laws | 0, 101 (103 with 2 pending), 59 | ✅ | `C4_0…4_*.png` |
| C5 | R4: promulgation within one month | 0 non-constitutional, 2 recording errors | 0 and 2 | ✅ | `C5_1…3_*.png` |
| C6 | R5: publication within 30 days | 14 | 14 (over 31 days; 21 over 30 days, explained by time-change artefact) | ✅ | `C6_1_*.png`, `C6_2_*.png` |
| C7 | R6: decree-law conversion within 60 days | 0 violations | 1 case at 62 days (counted from decree date, see Python P9) | ⚠️ | `C7_1…4_*.png` |
| C8 | R7 / constitutional laws | 10 laws | 10 laws, all with at least 4 readings | ✅ | `C8_1_*.png`, `C8_2_*.png` |
| C9 | R8: chambers alternate | 0 violations | 0 | ✅ | `C9_1_*.png`, `C9_2_*.png` |
| C10 | R9: approval without reception | at most 70 | 556 cases (explained, see C11) | ⚠️ | `C10_R9.png`, `C10_3_case_1.png`, `C10_3_case_2.png` |
| C11 | Main hot-spot: 555 = 482 merged + 73 others | 555 / 482 / 73 | 542 / **482** / 60 | ⚠️ | `C11_1…3_*.png` |
| C12 | "Final approval unexpected" (52) | 52 | 4 / 1 / 8 (case-level filters cannot reproduce alignments) | ⚠️ | `C12_1…3_*.png` |
| C13 | 46 laws without law record | 46 | 1,024 promulgations, 1,023 publications, so 45 without promulgation and 46 without publication | ✅ | `C13_1…3_*.png` |

(A4, the 94 % of bills that never become law, is derived from I1, I2, A2, A5 and needs no own test.)

### 3.2 How to reproduce one test

Example, test C11 (main hot-spot). Clear the filter stack before every test.

1. Import `disco_log.csv`: case ID `case_id`, activity `activity`, timestamp `yyyy-MM-dd HH:mm:ss`, resource `chamber`.
2. Filter → Endpoints → end activity: `C: Approved, sent to Senate`, `S: Approved, sent to Chamber`.
3. Filter → Attribute `outcome`, *Forbidden*: Pending. Read the case count (542).
4. Add Attribute `outcome`, *Mandatory*: Absorbed (482). Replace it by *Forbidden*: Absorbed (60).
5. Screenshots: `C11_1_end_at_approval_closed.png`, `C11_2_absorbed.png`, `C11_3_not_absorbed.png`.

The recipe for every other test (filters, expected value, comments) is in `disco_review_protocol.md`.

### 3.3 Limits of the Disco review

- Disco counts cases, the scripts count readings or transmissions. So for R2, R9 and the hot-spots Disco can only show that such cases exist and are rare.
- Fitness, precision and alignments do not exist in Disco. They were only checked in Python.
- The report therefore does **not** say "everything was reproduced in Disco". It names the points that were checked.

---

## 4. What changed in the report because of my review

| Finding | Source | Change |
|---|---|---|
| The old explanation of the 52 "Final approval unexpected" (31 laws with more than two readings) was wrong, most are the 46 laws above | P5, P6 | §5.2 sentence replaced |
| "The Constitution is followed" is too strong for a permissive model and a test on a few rules | review of §5.2, R7 only three cases, R5 uses our own 30-day limit | H1 "not rejected" in Abstract, §5.2, §7|
| "Allows almost any order" overstated for the Inductive Miner | P8 | §5.1 and slide 7: "many implausible orders" |
| Disco confirms log, laws, Fig. 3 and several rules; the loop of the Senate's committee referral shows up in the top five variants | Block A, B, C | new sentences in §5.1 (and a half-sentence at the Alpha Miner), a shorter one in §5.2, without numbers |
| Disco counts cases, the scripts count readings; fitness, precision and alignments are not in Disco | Disco limits | limitations sentence in §7 |

## 5. Open points I could not close

1. **542 instead of 555 in Disco (C11).** The 482 merged bills match exactly, 13 of the other cases are missing in Disco. I did not find the cause. The report keeps 555 / 482 / 73 (team decision), the difference is listed here.
2. **316 instead of 315 laws in the XVIII legislature (A3).** Not a boundary effect (tested with a time frame). The report already says that one law stays unexplained.
3. **R4 has 1,014 activations (Table 9), but 1,024 promulgations minus 7 constitutional laws is 1,017 (C13).** Difference of 3 unexplained.
4. **`macro_log.csv` has 18,336 "Bill presented" events for 18,337 cases (C1).** Possibly linked to the anomalous case `L18_iter45032`, whose first committee referral is dated four months before the bill was presented (B3). Not checked.
5. **C12:** the 52 deviations cannot be reproduced without alignments. I do not claim that Disco confirmed them.

## 6. Files

| File | Content |
|---|---|
| `disco_review_protocol.md` | Full Disco protocol: every test with filters, expected value, result, discrepancy log D-1 to D-12 |
| `screenshots/` | Screenshots named as in Section 3.1 |
