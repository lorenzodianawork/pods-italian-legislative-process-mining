# Disco Cross-Check: Review Protocol

**Project:** PODS, "How a Bill Becomes Law in Italy"
**Scope (Reviewer B):** Discovery and conformance (§4, §5.1, §5.2), plus control numbers from §2 and §5.5
**Tool:** Disco (Fluxicon), version: ___
**Date / Tester:** ___ / ___
**What this protocol does:** The report was produced with AI help and with Python/PM4Py scripts. Disco is an independent tool. Each test re-computes one claim of the report in Disco and compares it with the number in the report. Agreement means the claim is reproducible without our own scripts. A mismatch means either the report, the script or the log is wrong, or the test is set up wrongly.

**Status codes:** ⬜ open · ✅ matches exactly · ⚠️ deviation, explained · ❌ deviation, unexplained

**Screenshot convention:** `screenshots/disco/<TestID>_<short_description>.png`, e.g. `A1_statistics_total.png`. At least one screenshot per test, plus one of the filter stack on any deviation.

**Test card format.** Every test states:
- **Reviews:** which claim of the report is checked, and what a pass tells us.
- **Does not review:** what the test cannot show (where relevant).
- **Setup:** log and Disco filters.
- **Expected:** the number or pattern the report claims.

---

## 1. Import (tests I1–I3)

**Reviews:** that the three exported logs can be read by an independent tool with the intended mapping, and that the size of each log equals the report's numbers. **Does not review:** the content of the events (that is Block A onward).

Observed import results (Disco, 2026-12-14). No warnings in any import.

| ID | File | Case ID | Activity | Resource | Timestamp pattern | Expected | Observed | Status | Screenshot |
|---|---|---|---|---|---|---|---|---|---|
| I1 | `disco_log.csv` | `case_id` | `activity` | `chamber` | `yyyy-MM-dd`, re-imported with `yyyy-MM-dd HH:mm:ss` (see finding 1) | 18,337 cases / 55,857 events / 35 activities | 55,857 events / 18,337 cases / 35 activities | ✅ | `I1_import_disco_log.png` |
| I2 | `laws_log.csv` | `case_id` | `activity` | `chamber` | `yyyy-MM-dd` | 1,069 cases (Review Guide says 1,070, see D-1) | 12,474 events / 1,069 cases / 21 activities | ✅ (see D-1) | `I2_import_laws_log.png` |
| I3 | `macro_log.csv` | `case_id` | `macro` | `chamber` | `yyyy-MM-dd` | 17 activities; cases 18,337 or 14,351? | 52,488 events / 18,337 cases / 17 activities | ✅ (open question answered: 18,337) | `I3_import_macro_log.png` |

Other attributes imported:
- `disco_log.csv`: reading_no, resource, resource_area, seat, activity_en, legislature, bill_type, initiative, first_chamber, n_readings, outcome, duration_days, first_committee_area, months_into_legislature.
- `laws_log.csv`: legislature, reading_no, stage, resource, resource_area, seat, activity_en, activity_it, source, fase, is_consultative, order.
- `macro_log.csv`: reading_no, order only.

Findings from the import (to follow up, none is a failure of the import itself):
1. **Timestamps.** The first import of `disco_log.csv` used `yyyy-MM-dd` (date only), so the Time column was 00:00:00 everywhere. A re-import with `yyyy-MM-dd HH:mm:ss` works: the file does contain minute offsets for same-day events (e.g. 00:01), the log still has 18,337 cases and 287 variants, and durations now carry the minutes (case `L17_iter38775`: "230 days, 1 min"). **Consequence:** pitfall 1 applies to `disco_log.csv`, and the A7/A8 screenshots are taken from the re-import. **`laws_log.csv` and `macro_log.csv` cannot be imported with a time**, so they have dates only. There same-day order falls back to file order, and durations are whole days without minute offsets (thresholds like "> 30 d" are then exact).
2. **`macro_log.csv` has 18,337 cases, so it includes pending (open) bills, and it has no `outcome` attribute.** Rules R2 and R9 on this log therefore also cover open cases. See pitfall 4 and tests C3, C10, C11.
3. **`laws_log.csv` has an `is_consultative` attribute and 21 activities.** Check in B2 whether consultative opinions are in this log, and whether the 21 activities are all in Fig. 3.
4. **`macro_log.csv` order:** `order` was imported as an attribute, not used for sorting. Disco orders equal timestamps by file order. Check that the file is sorted by `case_id`, then `order`. Result: ___

---

## 2. Disco recipes and pitfalls

### Recipes
- **Frequencies:** Map → *Absolute frequency* counts events (this is how Fig. 3 counts). *Case frequency* counts cases.
- **Attribute filter** (activity or case attribute): *Mandatory* keeps cases with the chosen values, *Forbidden* removes them. Several values are possible.
- **Endpoints filter:** by start and end activity.
- **Follower filter:** "A eventually/directly followed by B", keep or remove, optionally with a time condition. This is the tool for the temporal rules R4 to R6.
- **Performance filter:** case duration above/below a threshold.
- **Variation filter:** top-N variants only.
- **Statistics tab:** cases, events, activities, variants, case duration, attributes. **Cases tab:** variants and single cases.
- **Export:** filtered logs can be exported as CSV, so on a deviation the case IDs can be compared with the script results in pandas.
- **Clear the filter stack before every test.** Filters combine with AND.

### Pitfalls (note in the comment when one applies)
1. **Minute offsets (only `disco_log.csv`, imported with `HH:mm:ss`).** Same-day order is encoded as minutes, so durations are "N days + a few minutes". Set thresholds with margin (">61 d" instead of ">60 d") and look at the borderline cases ("exactly 60 days") separately. `laws_log.csv` and `macro_log.csv` have dates only, so there durations are whole days and same-day order is the file order. See import finding 1.
2. **Path slider ≠ 3 % threshold.** Fig. 3 filters edges with ≥ 33 occurrences (3 % of the laws). Disco's paths slider works differently. Compare node and edge counts at 100 %, and compare the structure qualitatively.
3. **Case level vs. reading level.** R2 and R9 count readings or transmissions, Disco counts cases. Disco is then systematically ≤ the script number, without being an error.
4. **`macro_log.csv` has no `outcome` attribute (confirmed at import).** Open XIX cases are included. Compare via `disco_log.csv` with `outcome ≠ Pending`.
5. **Daylight-saving shift.** Disco shows durations such as "252 days, 1 hour" for date-only logs when a case spans the change between summer and winter time (e.g. 13.07.2018 to 22.03.2019 in `L18_iter45032`). The extra hour is not data. For thresholds (R4 to R6) use margin, and compare only whole days.
6. **Alignments, fitness and precision do not exist in Disco.** Alpha, Heuristics and IM (Table 8) and the alignment fitness (95.5 %) can only be reproduced in ProM or Apromore.

---

## 3. Tests

### Block A: Log statistics and validation (Report §2.3, Table 6)

#### A1 – Overall statistics
- **Reviews:** the headline numbers of the report (Table 6, abstract) against an independent count. **Does not review:** whether the log is semantically right.
- **Setup:** `disco_log.csv`, no filter.
- **Expected:** 18,337 cases · 55,857 events · 35 activities · 287 variants · mean 3.05 events/case, median 2 (§4).
- **Result:** 18,337 cases · 55,857 events · 35 activities · 287 variants, all visible in the I1 screenshot. Mean 3.05 computed (55,857 / 18,337 = 3.046). Median 2 only roughly readable from the events-per-case chart, not as an exact figure. · **Status:** ✅
- **Screenshot:** `A1_statistics_total.png` (also visible in `I1_import_disco_log.png`)

#### A2 – Numbers per legislature
- **Reviews:** that the per-legislature split in Table 6 is consistent with the log, including the counts of laws, decree-law conversions and government-initiative bills.
- **Setup:** `disco_log.csv`, attribute filter `legislature` = one legislature at a time.
- **Expected (Table 6):**

| | Cases | Events | Activities | Variants | Enacted laws (outcome=Law) | Decree-law conv. (bill_type) | Gov. initiative (initiative) |
|---|---|---|---|---|---|---|---|
| XVII | 7,443 | 23,083 | 32 | 179 | 380 | 105 | 350 |
| XVIII | 6,059 | 17,334 | 33 | 120 | 316 | 150 | 323 |
| XIX | 4,835 | 15,440 | 33 | 141 | 373 | 161 | 366 |

- **Result:** XVII, XVIII and XIX all confirmed against Table 6 (values as in the table above). · **Status:** ✅
- **Screenshots (12, four per legislature):** `A2_xvii_1.png` to `A2_xvii_4.png`, `A2_xviii_1.png` to `A2_xviii_4.png`, `A2_xix_1.png` to `A2_xix_4.png`. Suffix 1 = all cases of the legislature, suffixes 2 to 4 = the three subsets (laws, decree-law conversions, government initiative). The exact assignment of 2 to 4 is ___ (to be confirmed).

#### A3 – Validation against official statistics (XVIII)
- **Reviews:** the report's claim that the log reproduces the official number of laws of the XVIII legislature (316 vs. 315 official), and the decree-law and constitutional subsets.
- **Filters used.** Clear the filter stack before each step. Base filter for all steps: Attribute filter `legislature` = XVIII.

| Step | Additional filters | Expected | Official | Result | Screenshot |
|---|---|---|---|---|---|
| 1 | Attribute `outcome` = Law | 316 | 315 | 316 ✅ (already confirmed in A2, XVIII laws subset) | `A2_xviii_*.png` (the Law subset) |
| 2 | Attribute `outcome` = Law + Attribute `bill_type` = Decree-law conversion | 104 | 104 | 104 ✅ | `A3_xviii_2_decree.png` |
| 3 | No outcome filter; Activity filter "Decree-law lapsed" *Mandatory* | 41 | 41 | 41 ✅ | `A3_xviii_3_lapsed.png` |
| 4 | Attribute `outcome` = Law + Attribute `bill_type` = Constitutional | 4 | 4 | 4 ✅ | `A3_xviii_4_constitutional.png` |
| 5 | Step 1 filters + Timeframe filter 2018-03-23 to 2022-10-12 | 316 stays? | | 316 stays ✅ | `A3_xviii_5_timeframe.png` |

- **Status:** ⚠️ steps 2 to 4 match the official numbers exactly. Step 1 is 316 against 315 official, and the timeframe filter does not remove the extra law, so it is not a boundary effect. One extra law remains unexplained (the report states this as well, see D-4).

#### A4 – Outcome distribution (no separate Disco test, derived)
- **Reviews:** the claim that about 94 % of bills never become law.
- **Why no separate test:** all inputs are already checked elsewhere.
  - Total 18,337 cases: I1 (`I1_import_disco_log.png`) and A1 (`A1_statistics_total.png`).
  - Laws 1,069: I2 (`I2_import_laws_log.png`, `laws_log.csv` has 1,069 cases) and A2 (380 + 316 + 373 = 1,069, screenshots `A2_*`).
  - Pending 3,986: checked in A5 (the case count after removing `outcome` = Pending must be 18,337 − 3,986 = 14,351).
- **Calculation:** 1,069 / 18,337 = 5.8 % become law, so 94.2 % never do. Not-law and not-pending: 18,337 − 1,069 − 3,986 = 13,282 (72.4 %).
- **Note:** The Statistics tab chart for `outcome` counts events, not cases, because `outcome` is imported as an event attribute. It must not be used for these numbers.
- **Status:** ✅ (derived, no screenshot of its own)

#### A5 – "Examined" sub-log
- **Reviews:** how many bills are examined at all, i.e. the base of the claim that 70.5 % of closed cases are never examined (§5.2). **Does not review:** whether the definition of "examined" is sensible.
- **Filters used (clear the stack before each step):**

| Step | Filters | Expected | Screenshot |
|---|---|---|---|
| 1 | Attribute `outcome` *Forbidden* = Pending (checks the Pending count used in A4) | 14,351 cases (18,337 − 3,986) | `A5_1_not_pending.png` |
| 2 | Activity filter *Mandatory*, all activities for committee examination / report / floor debate / approval (list visible in the screenshot) | 5,072 cases (§4) | `A5_2_examined.png` |
| 3 | Step 2 filter + Attribute `outcome` *Forbidden* = Pending | about 4,231 cases (14,351 − 4,231 = 70.5 % never examined) | `A5_3_examined_closed.png` |

- **Expected:** see table.
- **Result:** step 1 = 14,351 ✅. With the first selection (8 activities, without the two "Approved" activities) step 2 gave 4,920, i.e. 152 cases too few. After adding **C: Approved, sent to Senate** and **S: Approved, sent to Chamber** (10 activities in total) both numbers match: 5,072 (step 2b) and about 4,231 (step 3b). · **Status:** ✅
- **Final filter for step 2b/3b:** Activity filter *Mandatory* with C/S: Committee examination, C/S: Committee report, C/S: Floor debate, C/S: Final approval, C: Approved, sent to Senate, S: Approved, sent to Chamber. Step 3b adds `outcome` *Forbidden* = Pending.
- **Screenshots:** `A5_1_not_pending.png`, `A5_2_examined.png` and `A5_3_examined_closed.png` (first attempt, 4,920), `A5_2b_examined_with_approved.png`, `A5_3b_examined_closed_with_approved.png` (final, matches)
- **Comment:** The deviation was caused by the activity list, as suspected. The report's "approval" means the two "Approved, sent to ..." activities, not only "Final approval". Worth stating the exact activity list in the report where the 5,072 is introduced.

#### A6 – Consultative opinions are not in the main log
- **Reviews:** that the main log contains no consultative opinions (they are in a side log, 34,328 events), as the report states.
- **Setup:** `disco_log.csv`, no filter, Statistics → Activity → All activities.
- **Expected:** exactly 35 activities, none named "opinion"/"consultative".
- **Result:** 35 activities ✅. None is an opinion/consultative activity. Full list (events): C: Bill presented 11,178 · C: Committee referral 10,930 · S: Committee referral 7,629 · S: Bill presented 7,163 · C: Committee examination 3,912 · C: Committee report 2,618 · C: Floor debate 2,507 · S: Committee examination 1,250 · C: Approved, sent to Senate 1,197 · Law promulgated 1,024 · Published in Official Gazette 1,023 · S: Approved, sent to Chamber 828 · S: Received from Chamber 769 · C: Received from Senate 695 · C: Absorbed into another bill 690 · S: Final approval 554 · C: Final approval 523 · S: Absorbed into another bill 395 · C: Withdrawn 255 · C: Referred back to committee 197 · S: Withdrawn 139 · S: Committee referral (deliberating seat) 108 · S: Committee report 92 · C: Split off 39 · S: Decree-law lapsed 38 · C: Decree-law lapsed 33 · C: Rejected 17 · S: Floor debate 14 · C: Returned to Government 14 · C: Inadmissible 11 · S: Returned to Government 7 · S: Referred back to committee 4 · S: Rejected 2 · C: Sent back by the President 1 · C: Committee referral (deliberating seat) 1. · **Status:** ✅
- **Screenshots:** `A6_activity_list1.png`, `A6_activity_list2.png`
- **Comment:** Still to check in B2 whether `laws_log.csv` (21 activities, has `is_consultative`) contains consultative events. Side observations for later: the log has only 6 start activities, and "Law promulgated" 1,024 vs "Published" 1,023 matches the open point C13.

#### A7 – Example case: Delrio law
- **Reviews:** that a single case matches Table 7 event by event, so the event log is right at case level.
- **Setup:** `disco_log.csv` (imported with `yyyy-MM-dd HH:mm:ss`), no filter, Cases tab, case `L17_iter38775`, Table view.
- **Expected (Table 7):** 17 events, 2013-08-20 → 2014-04-07 (230 days), in the order listed in Table 7.
- **Result:** 17 events, start 20.08.2013, duration "230 days, 1 min" ✅ (the extra minute is the offset on the last event). Order and dates: Bill presented 20.08.2013 · Committee referral 05.09.2013 · Committee examination 09.10.2013 · Committee report 28.11.2013 · Floor debate 02.12.2013 · Approved, sent to Senate 21.12.2013 · S: Received from Chamber 27.12.2013 · S: Committee referral 03.01.2014 · S: Approved, sent to Chamber 26.03.2014 · C: Received from Senate 27.03.2014 00:00 · Committee referral 27.03.2014 00:01 · Committee examination 01.04.2014 00:00 · Committee report 01.04.2014 00:01 · Floor debate 02.04.2014 · Final approval 03.04.2014 · Law promulgated 07.04.2014 00:00 · Published in Official Gazette 07.04.2014 00:01. Identical to Table 7. · **Status:** ✅
- **Screenshot:** `A7_case_delrio.png` (taken after the re-import with time)

#### A8 – Order of events on the same day
- **Reviews:** that events on the same date are in the legal order (presentation < referral < examination < report < floor < approval; Received before Referral; Promulgated before Published). In `disco_log.csv` this order is encoded in minutes.
- **Setup:** `disco_log.csv` (with `HH:mm:ss`), no filter, Cases tab, table view of `L17_iter38775`, `L17_iter38765` (13 events) and `L17_iter38770` (11 events).
- **Expected:** on shared dates the events follow the legal order, with increasing minutes.
- **Result:** all three cases ✅.
  - `L17_iter38775`: 27.03.2014 Received 00:00 → Referral 00:01 · 01.04.2014 Examination 00:00 → Report 00:01 · 07.04.2014 Promulgated 00:00 → Published 00:01.
  - `L17_iter38765` (13 events, 09.08.2013 to 20.01.2017, 3 years 165 days): 02.11.2016 C: Committee referral 00:00 → C: Committee examination 00:01. Other dates are unique.
  - `L17_iter38770` (11 events, 12.08.2013 to 08.10.2013, 57 days): 26.09.2013 C: Received from Senate 00:00 → C: Committee referral 00:01 · 01.10.2013 Committee report 00:00 → Floor debate 00:01.
- **Status:** ✅
- **Screenshots:** `A7_case_delrio.png`, `A8_case_38765.png`, `A8_case_38770.png`
- **Comment:** Side observation: `L17_iter38765` goes from Committee examination straight to Approved, sent to Senate, with no Committee report or Floor debate in the first reading. Relevant for the conformance rules in Block C.


---

### Block B: Discovery (Report §5.1, Fig. 3, Table 8)

#### B1 – Variants of the laws
- **Reviews:** the variant statistics of the laws sub-log (113 variants, top variant 36.9 %, top 5 = 80.4 %).
- **Setup:** `laws_log.csv`, no filter.
- **Expected:** 1,069 cases · 113 variants · top variant 36.9 % (≈ 394 cases) · top 5 together 80.4 % (≈ 860 cases).
- **Result:** cases 1,069 ✅ (I2). Top 5 variants: 36.86 % · 35.55 % · 4.02 % · 2.90 % · 1.03 %. Variant 1 = 36.86 % (≈ 394 cases) ✅ (report: 36.9 %). Top 5 sum = 80.36 % (≈ 859 cases) ✅ (report: 80.4 %). Number of variants (header of the Cases tab): 113 ✅. · **Status:** ✅
- **Screenshot:** `B1_variants_laws_cases.png` (Cases tab with variant list; the variant count is in its header)
- **Comment:** The review guide says 1,070 laws and 114 variants, the report says 1,069 and 113. Disco shows 1,069 and 113, so the report is right and the guide is outdated (D-1).

#### B2 – Activity frequencies against Fig. 3
- **Reviews:** that the event counts shown on the nodes of Fig. 3 are correct.
- **Setup:** `laws_log.csv`, no filter, Statistics → Activity (the list gives the same event counts as the map with Activities 100 % / Absolute frequency, and is easier to read).
- **Expected (events):**
  - C: Bill presented 549 · S: Bill presented 520
  - C: Committee referral 1,163 · S: Committee referral 1,164 · S: Committee referral (deliberating seat) 64
  - C: Committee examination 1,178 · C: Committee report 1,110 · C: Floor debate 1,085
  - C: Approved, sent to Senate 641 · S: Received from Chamber 632
  - S: Approved, sent to Chamber 603 · C: Received from Senate 603
  - C: Final approval 522 · S: Final approval 554
  - Law promulgated 1,024 · Published in Official Gazette 1,023
- **Result:** all 16 expected frequencies match exactly ✅ (Statistics → Activity list of `laws_log`): C: Bill presented 549 · S: Bill presented 520 · C: Committee referral 1,163 · S: Committee referral 1,164 · S: Committee referral (deliberating seat) 64 · C: Committee examination 1,178 · C: Committee report 1,110 · C: Floor debate 1,085 · C: Approved, sent to Senate 641 · S: Received from Chamber 632 · S: Approved, sent to Chamber 603 · C: Received from Senate 603 · C: Final approval 522 · S: Final approval 554 · Law promulgated 1,024 · Published in Official Gazette 1,023.
- **Activities in Disco that are not in Fig. 3 (5 of the 21):** C: Referred back to committee 35 · C: Sent back by the President 1 · S: Committee report 1 · C: Committee referral (deliberating seat) 1 · S: Committee examination 1. None is an opinion/consultative activity. They are rare and are removed by the 3 % filter of Fig. 3.
- **Open check:** the attribute `is_consultative` exists in this log. Statistics → `is_consultative` shows only the value "false" ✅, so no consultative events are in `laws_log`. (No screenshot taken, read directly in Disco.)
- **Event total:** the 21 activity frequencies add up to 12,474 events (also 21 × mean 594). The earlier note of 12,420 in the import protocol was a typo, the old import screenshot also showed 12,474 ✅ (see D-9).
- **Status:** ✅
- **Screenshot:** `B2_laws_activities.png` (Statistics → Activity list, all 21 activities visible)

#### B3 – Start activities
- **Reviews:** the claim of two entry points of almost equal weight (Chamber and Senate bill presentation), including the two start arcs of Fig. 3.
- **Setup:** `laws_log.csv`, no filter, Map (start arcs) and Statistics → Activity → tab "First in case".
- **Expected (from Fig. 3):** start arc to C: Bill presented **548**, start arc to S: Bill presented **520**. The numbers in the node boxes (549 and 520) are events, not starts. (An earlier version of this protocol wrongly expected 549 + 520 = 1,069 starts.)
- **Result:** start counts in the Disco map: S: Bill presented 520, C: Bill presented 548, C: Committee referral 1. 520 + 548 + 1 = 1,069 = number of cases ✅. 520 and 548 match the start arcs of Fig. 3 ✅. The single start at C: Committee referral is below the 3 % threshold, so Fig. 3 does not show it. The "First in case" tab lists 3 activities for the same reason. · **Status:** ✅ (with one data anomaly, see below)
- **Anomaly (case `L18_iter45032`):** the one case that starts with C: Committee referral has 8 events. Table: C: Committee referral 13.07.2018 (stage ASSIGNED, resource C-II, area Justice, seat "Referente") · C: Bill presented 08.11.2018 (stage START) · C: Committee referral 13.11.2018 (stage ASSIGNED, no resource) · C: Committee examination 28.11.2018 · C: Committee report 07.02.2019 · C: Floor debate 11.03.2019 · C: Final approval 12.03.2019 · Law promulgated 22.03.2019. So the first referral is dated almost 4 months before the presentation, and there is a second referral after it. This is a data anomaly in the source (or the log build), one case of 1,069. It also explains why C: Bill presented has 549 events but only 548 starts. Consequence for the report: none for Fig. 3, but the legal order "presentation before referral" is violated in this case, which is relevant to the conformance checks.
- **Screenshot:** `B3_start_committee_referral_case.png`. No screenshot of the map start counts (read directly from the map).

#### B4 – Process map, comparison with Fig. 3
- **Reviews:** that the structure and the arc numbers of Fig. 3 (entry, readings, hand-over, end) are what the data shows. Fig. 3 keeps 18 of 74 arcs (arcs with at least 33 occurrences). **Does not review:** the exact choice of the 3 % filter (Disco's slider works differently, pitfall 2).
- **Setup:** `laws_log.csv`, no filter, Map with Activities 100 %. Set the Paths slider so that about 18 arcs are visible (slider value: Activities 50 %, Paths 0 %). Optionally first set Paths to 100 % and count the arcs (expected 74, Fig. 3 caption).
- **Expected structure:** two start arcs (S: Bill presented 520, C: Bill presented 548), one reading each, hand-over via Approved → Received, end Final approval → Law promulgated → Published → end. Chamber is more detailed (Committee examination, report, floor debate), Senate only referral and final state.
- **Expected arc numbers (Fig. 3), at least 5 to compare:** start → C: Bill presented 548 · start → S: Bill presented 520 · C: Committee referral → C: Committee examination 1,135 · C: Committee examination → C: Committee report 1,096 · C: Committee report → C: Floor debate 1,058 · Law promulgated → Published in Official Gazette 1,021 · Published in Official Gazette → end 1,022.
- **Result:** Disco's slider cannot be set to exactly the 3 % filter of Fig. 3. With **Activities 50 %** and **Paths 0 %** Disco shows the same activities as Fig. 3 and the arcs of Fig. 3, plus **2 additional arcs, both with frequency 1**. The arc numbers compared with Fig. 3 match ✅. The 2 extra arcs are far below the 33 threshold and are therefore not in Fig. 3 (one is probably the single start at C: Committee referral from B3, the other was not identified). · **Status:** ✅ (explained deviation: slider vs. 3 % filter, pitfall 2)
- **Not done:** arc count at Paths 100 % (74 in the Fig. 3 caption).
- **Screenshots:** `B4_map_paths_100.png` (optional, to count the arcs), `B4_map_paths_filtered.png` (about 18 arcs visible, with arc numbers readable)

#### B5 – Self-loop "S: Committee referral" (reason why Alpha fails)
- **Reviews:** the report's statement (§5.1) that the loop of length 1 already appears within the top-5 variants (80.4 %).
- **Setup:** `laws_log.csv`. Filter A: Follower, S: Committee referral *directly followed by* S: Committee referral. Filter B: Variation, top 5 variants only, then look at the map.
- **Expected:** the loop appears in the top 5.
- **Result:** filter A: **27 cases** have S: Committee referral directly followed by S: Committee referral. The top 5 variants cover **859 cases** ✅ (expected about 859). The map of the top 5 variants shows the self-edge ✅, so the report's statement is correct. · **Status:** ✅
- **Screenshots:** `B5_1_follower_s_referral_loop.png` (filter A with case count), `B5_2_top5_map.png` (filter B, map of the top 5 variants)
- **Comment:** If the loop is not in the top 5, the sentence in the report must be changed.

---

### Block C: Conformance proxies (Report §5.2, Table 9, Fig. 4)

Block C re-computes the rule violations of the de jure model with Disco filters. Disco counts cases, the scripts count readings or transmissions, so Disco numbers can be lower (pitfall 3). A test passes if the Disco number is equal to the script number, or lower in the way explained in the test.

#### C1 – Statistics of `macro_log.csv`
- **Reviews:** the abstraction used for conformance checking (17 activities: 9 regular and 8 exits) and the exit list of the de jure model in §5.2.
- **Setup:** `macro_log.csv`, no filter, Statistics → Overview and Activity.
- **Expected:** 17 activities; 9 regular, 8 exits (Withdrawn, Absorbed, Rejected, Decree-law lapsed, Returned to Government, Split off, Inadmissible, Removed from agenda); case count 18,337 or 14,351.
- **Result:** 17 activities ✅, 18,337 cases (includes pending bills), 52,488 events (Overview not photographed, numbers from the import, I3). The 17 activity frequencies sum to 52,488 ✅.
  - 9 regular: Bill presented 18,336 · Committee referral 18,095 · Committee stage 5,292 · Floor debate 2,515 · Approved and transmitted 2,025 · Received by other chamber 1,464 · Final approval 1,073 · Promulgation 1,024 · Publication 1,023.
  - 8 exits: Absorbed 1,085 · Withdrawn 394 · Decree-law lapsed 71 · Split off 39 · Returned to Government 21 · Rejected 19 · Inadmissible 11 · **Sent back by the President 1**.
  - Differences to the expectation: **"Removed from agenda" does not exist** in the log, **"Sent back by the President"** (1 event) takes its place as the 8th exit (see D-11). "Committee stage" merges examination and report. Promulgation 1,024 and Publication 1,023 match `laws_log` (see C13).
  - "Bill presented" has 18,336 events for 18,337 cases, so one case has no Bill presented event (probably related to the anomaly of B3, to be checked).
  - The tab "First in case" shows 4 start activities, "Last in case" shows 16.
- **Status:** ⚠️ (activity set correct except the name of one exit)
- **Screenshot:** `C1_macro_activities.png` (no overview screenshot, see I3)

#### C2 – R1: both chambers approved (laws_log)
- **Reviews:** that every enacted law has approval in both chambers.
- **Setup:** (1) activity *Mandatory* {C: Approved sent to Senate, C: Final approval}; (2) on top, *Mandatory* {S: Approved sent to Chamber, S: Final approval}.
- **Expected:** 1,069 − 2 = 1,067 cases remain. The 2 exceptions are laws where one approval sits under another iter.
- **Filters used (clear the stack first):** two Activity filters in one stack. Filter 1: *Mandatory* {C: Approved, sent to Senate, C: Final approval} (at least one of them). Filter 2: *Mandatory* {S: Approved, sent to Chamber, S: Final approval}. Only the end result of both filters together is read; the intermediate count after filter 1 is not needed.
- **Result:** 1,067 cases ✅ (so 2 of the 1,069 laws lack an approval in one chamber, as stated in R1). · **Status:** ✅
- **Screenshot:** `C2_R1.png` (filter stack and case count visible)

#### C3 – R2: committee before floor/approval (macro_log)
- **Reviews:** rule R2 (Art. 72(1), Table 9: 3,809 activations, 50 violations): a reading reaches the floor or an approval only after a committee referral. **Does not review:** the count of 50 itself, because the script counts readings and Disco counts cases (pitfall 3). A pass means Disco finds violating cases of the same order of magnitude (≤ 50).
- **Setup:** `macro_log.csv` (includes pending bills, pitfall 4). Clear the stack before each step.
  1. Filter **Follower**: "Committee referral" *eventually followed by* "Floor debate", *Forbidden* (removes cases with this pattern). Then Filter **Activity** *Mandatory* "Floor debate". Result = cases with a floor debate but no preceding referral.
  2. Same with "Final approval" in place of "Floor debate" (Follower *Forbidden* Committee referral → Final approval, then Activity *Mandatory* Final approval).
- **Expected:** script: 50 readings (42 Chamber, 8 Senate). Alignments: 33 cases with a missing referral (Fig. 4). Disco cases ≤ 50 for each step.
- **Result so far:** step 1 (Floor debate without a preceding referral): **2 cases**. Step 2 (Final approval without a preceding referral): **0 cases**. Both are ≤ 50, but far below the 50 readings of the script. This is expected for a case-level filter: a bill with several readings is hidden as soon as any earlier reading had a referral, and R2 also counts "approval", which includes **Approved and transmitted** (step 3). Step 3: **16 cases** (Approved and transmitted without a preceding referral). Together at most 18 cases (2 + 0 + 16, overlaps not checked), which is ≤ 50 ✅. · **Status:** ⚠️ partially reproduced. Disco confirms that violations of R2 exist and are rare, and the case-level count stays below the 50 readings. It cannot reproduce the exact number 50 (readings) or the 33 alignment cases. A reading-level check via `reading_no` would be possible but is not done.
  3. Follower *Forbidden*: Committee referral *eventually followed by* Approved and transmitted, then Activity *Mandatory* Approved and transmitted. Expected: most of the remaining violations.
- **Screenshots:** `C3_1_floor_without_referral.png`, `C3_2_final_without_referral.png`, `C3_3_transmitted_without_referral.png`

#### C4 – R3: deliberating seat (disco_log)
- **Reviews:** rule R3 (Art. 72(4), Table 9: 1,706 activations, 0 violations): no bill of a type that may not use the deliberating seat (constitutional, budget, decree-law conversion; ratification if recognisable) was sent to a committee in deliberating seat, while 101 other bills were, 59 of which became law.
- **Setup:** `disco_log.csv`, clear the stack before each step.
  0. Statistics → `bill_type`: list all values (is "Ratification" among them?).
  1. Activity filter *Mandatory* {S: Committee referral (deliberating seat), C: Committee referral (deliberating seat)}.
  2. Step 1 + Attribute filter `bill_type` *Mandatory* {Constitutional, Budget, Decree-law conversion (and Ratification, if it exists)}.
  3. Step 1 + Attribute filter `outcome` *Mandatory* Law (instead of the `bill_type` filter of step 2).
- **Expected:** step 1: 101 cases · step 2: 0 cases · step 3: 59 cases.
- **Result:** step 0: `bill_type` has 4 values (event counts): Ordinary 48,974 · Decree-law conversion 3,950 · Constitutional 2,396 · Budget 537. **There is no "Ratification" value**, so ratification bills cannot be checked in Disco (they are Ordinary there). Step 1: **103 cases** (expected 101, 2 more). Step 2: **0 cases** ✅ (R3 has no violation). Step 3: **59 cases** ✅. · **Status:** ✅ (103 vs 101 explained by 2 pending cases)
- **Check for the 2 extra cases:** Table 9 counts closed cases only. Hypothesis: 2 of the 103 cases are pending. Step 4: step 1 + Attribute filter `outcome` *Forbidden* Pending. Expected 101. Result: **101 cases** ✅. So the 103 contain 2 pending bills, and Table 9 counts closed cases only. · Screenshot: `C4_4_deliberating_seat_closed.png`
- **Screenshots:** `C4_0_bill_types.png`, `C4_1_deliberating_seat.png`, `C4_2_restricted_types.png`, `C4_3_deliberating_seat_law.png`
- **Comment:** "Ratification" may not exist as a `bill_type` value (it is recognised via the title in the scripts). Note it.

#### C5 – R4: promulgation within one month (disco_log)
- **Reviews:** rule R4 (Art. 73(1), Table 9: 1,014 activations, 2 violations): the President promulgates a non-constitutional law within one month of its final approval; median 6 days, maximum 30. The only 2 violations are laws with a promulgation date earlier than the final approval (recording errors). **Why `disco_log`:** `laws_log.csv` has no `bill_type`, so constitutional laws cannot be excluded there, and `disco_log.csv` has minute offsets.
- **Setup:** `disco_log.csv`, clear the stack before each step.
  1. Filter **Follower** *Mandatory*: {C: Final approval, S: Final approval} *directly followed by* Law promulgated, duration **> 31 days**. (Directly, so that the last final approval before the promulgation is used, not an earlier "final approval" of a text that was amended.)
  2. Step 1 + Attribute filter `bill_type` *Forbidden* Constitutional.
  3. Filter **Follower** *Mandatory*: Law promulgated *eventually followed by* {C: Final approval, S: Final approval} (promulgation before final approval).
- **Expected:** step 1: only constitutional laws (at most 10, they wait three months for a possible referendum, art. 138) · step 2: **0 cases** · step 3: **2 cases**.
- **Result:** step 1 with *directly followed*: **1 case** (> 31 d), `L18_iter45411`, bill_type Constitutional ✅. For comparison with *eventually followed*: 3 cases, because an earlier "final approval" of an amended text also counts there. Step 2: **0 cases** ✅. Step 3: **2 cases** ✅ (the two laws whose promulgation date is before the final approval). · **Status:** ✅
- **Observation:** only 1 of the 10 constitutional laws has more than 31 days between final approval and promulgation. The report exempts all 10 because of the three-month referendum wait (art. 138), but in the data 9 of them would pass R4 anyway.
- **Screenshots:** `C5_1_promulgation_over_31d.png` (directly followed version, the one used for the test), `C5_2_promulgation_over_31d_not_constitutional.png`, `C5_3_promulgation_before_final.png`

#### C6 – R5: publication within 30 days (laws_log)
- **Reviews:** rule R5 (Art. 73(3), Table 9: 1,023 activations, 14 violations): publication in the Gazette within 30 days of the promulgation (the 30-day limit is the authors', the Constitution says "immediately"); median 11 days.
- **Setup:** `laws_log.csv` (dates only), clear the stack first. Filter **Follower** *Mandatory*: Law promulgated *directly followed by* Published in Official Gazette, duration **> 30 days**. Then change the duration to **> 31 days** for comparison.
- **Expected:** > 30 d: 14 cases. The difference to > 31 d are cases with exactly 31 days or, across a summer/winter time change, 30 days plus 1 hour (pitfall 5).
- **Result:** > 30 d: **21 cases** · > 31 d: **14 cases** ✅ (the report's 14 matches the > 31 d count). The 7 cases in between are most likely laws published after exactly 30 days that Disco shows as "30 days, 1 hour" because the summer/winter time change (end of October) falls between the two dates (pitfall 5). 30 days is allowed, so they are not violations. · **Status:** ✅ (DST explanation not verified, check skipped)
- **Screenshots:** `C6_1_publication_over_30d.png`, `C6_2_publication_over_31d.png`

#### C7 – R6: decree-law conversion within 60 days (disco_log)
- **Reviews:** rule R6 (Art. 77(3), Table 9: 312 activations, 0 violations): a decree-law lapses if it is not converted within 60 days, so no conversion law may be published more than 60 days after the conversion bill was presented (proxy: presentation instead of the decree's publication). Disco measures case duration from the first to the last event, i.e. presentation to Gazette for laws that end with "Published".
- **Setup:** `disco_log.csv` (with minutes), clear the stack first. Filter 1: Attribute `bill_type` *Mandatory* Decree-law conversion. Filter 2: Attribute `outcome` *Mandatory* Law. Then add one **Performance** filter (case duration) after the other, always changing only the threshold.
- **Expected:** filters 1 + 2: **312 cases** · duration > 61 d: **0** · duration > 60 d: about 144 (46.2 %, the cases converted on exactly day 60 plus minute offsets) · duration > 54 d (i.e. at least 55 d): about 256 (82.1 %).
- **Result:** 312 ✅ · > 61 d: **2 cases** (expected 0) · > 60 d: **121** (expected about 144) · > 54 d: **265** (expected about 256). · **Status:** ⚠️ deviation, to be explained
- **Interpretation so far:** the filter itself is fine (312 matches). The Disco case duration is first to last event with minute offsets and summer/winter time shifts, while the report counts whole days from presentation to publication and calls the 60th day "day 60". So the thresholds 60 d and 54 d separate the report's groups only approximately (121 vs 144, 265 vs 256). The real finding is the **2 cases above 61 days**: the report says no conversion law was published later than 60 days after presentation (R6).
- **The 2 cases above 61 days (opened in the Cases tab, table view):**
  - `L17_iter41183` (19 events): Bill presented 24.06.2014, Published in Official Gazette 18.08.2014, so **55 days** from presentation to publication ✅. Disco shows "129 days, 1 hour" only because the case has one more event **after** the publication: a further "C: Approved, sent to Senate" (reading_no 1.0) dated 31.10.2014. The last event is therefore not the publication, and the Disco case duration overestimates (the 1 hour is the summer/winter time shift).
  - `L18_iter47765` (11 events): Bill presented 30.04.2019, Law promulgated 25.06.2019 (56 d), Published in Official Gazette 01.07.2019, so **62 days** from presentation to publication. This is a real exceedance of 60 days by 2 days if R6 is measured presentation → publication, as the report states.
- **Finding:** the report says no conversion law was published later than 60 days after the presentation (R6, 0 violations, and in §5.5). Disco finds one counterexample, `L18_iter47765` (62 days). Possible explanations: the script measures to promulgation (56 d) or to another event, or the case is not counted as a decree-law conversion with a 60-day clock. To clarify with the team (see D-12). The second case is only a Disco artefact.
- **Status:** ⚠️ (R6 mostly confirmed, one counterexample)
- **Screenshots:** `C7_2_over_61d_1.png` (`L17_iter41183`), `C7_2_over_61d_2.png` (`L18_iter47765`)
- **Screenshots:** `C7_1_decree_laws.png`, `C7_2_over_61d_1.png`, `C7_2_over_61d_2.png`, `C7_3_over_60d.png`, `C7_4_over_54d.png`

#### C8 – R7: constitutional laws (Art. 138, disco_log)
- **Reviews:** rule R7 (Table 9: 3 activations, 0 violations) and the report's statement that only 3 constitutional bills have both Chamber votes recorded and can be checked; it is only a demonstration. Also the number of constitutional laws (10), which R4 exempts.
- **Setup:** `disco_log.csv`, clear the stack first. Filter 1: Attribute `bill_type` *Mandatory* Constitutional. Filter 2: Attribute `outcome` *Mandatory* Law. Then Statistics → Activity.
- **Expected:** 10 cases. Art. 138 needs two deliberations per chamber at least three months apart; the report can check this only for 3 bills.
- **Result:** **10 cases** ✅ (the 10 constitutional laws exempted in R4) · **8 variants** · with the additional filter `n_readings` ≥ 4 still **10 cases**, so all 10 laws have at least 4 readings · **Status:** ✅ for the counts. Activity frequencies of the 10 laws (events, 197 in total): C: Committee referral 20 · C: Committee examination 20 · C: Committee report 20 · C: Floor debate 20 · S: Committee referral 20 · S: Approved, sent to Chamber 16 · C: Received from Senate 16 · C: Approved, sent to Senate 15 · S: Received from Chamber 15 · C: Final approval 7 · Law promulgated 7 · Published in Official Gazette 7 · C: Bill presented 5 · S: Bill presented 5 · S: Final approval 4.
- **Reading of the activity list:** 20 Chamber referrals/examinations/reports/floor debates and 20 Senate referrals for 10 laws fit two Chamber and two Senate readings per law, as Art. 138 requires. Only **7 of the 10** constitutional laws have Law promulgated and Published events, so 3 end at a final approval (see C13). **Not checked in Disco:** the interval of at least three months between the two deliberations, and which 3 bills have both Chamber votes recorded (R7 in the report); this needs the dates per case.
- **Screenshots:** `C8_1_constitutional_laws.png` (case count), `C8_2_constitutional_activities.png` (activity list)
- **Comment:** Linked to the open point "constitutional laws: fit 50 %". Do they fit the de jure model (at least two readings, any number more)? ___

#### C9 – R8: chambers alternate (laws_log)
- **Reviews:** rule R8 (Art. 70, Table 9: 1,392 activations, 0 violations): consecutive readings of a bill take place in different chambers, so a chamber never receives a bill it has just sent on.
- **Setup:** `laws_log.csv`, clear the stack before each step. Filter **Follower** *Mandatory*, *directly followed by*:
  1. C: Approved, sent to Senate → C: Received from Senate
  2. S: Approved, sent to Chamber → S: Received from Chamber
- **Expected:** 0 cases in both steps.
- **Result:** step 1: **0 cases** ✅ · step 2: **0 cases** ✅ (R8 holds in Disco) · **Status:** ✅
- **Screenshots:** `C9_1_chamber_to_chamber.png`, `C9_2_senate_to_senate.png`

#### C10 – R9: Approved and transmitted → Received (macro_log)
- **Reviews:** rule R9 (Art. 70, Table 9: 1,458 activations, 70 violations): every approval-and-transmission is followed by a reception in the other chamber (median 1 day). 70 transmissions have no reception, 11 for bills that later became law and 59 for XVII bills approved by the Chamber that never appear in the Senate data. **Does not review:** the exact count of 70 (transmissions vs. cases, pitfall 3).
- **Setup:** `macro_log.csv` (includes pending bills), clear the stack first. Filter 1: **Follower** *Forbidden*: "Approved and transmitted" *directly followed by* "Received by other chamber" (removes cases that have this pair). Filter 2: **Activity** *Mandatory* "Approved and transmitted". Result: cases with a transmission and no pair of this kind.
- **Expected:** at most 70 cases (script: 70 transmissions without reception).
- **Result:** step 1 + 2 (A): **556 cases** (expected ≤ 70). With additionally *Forbidden* Absorbed (B): **556**. With additionally *Forbidden* all 8 exits (C): **556**. The two extra filters remove nothing, so the 556 cases contain none of the exit activities. The number is close to the hotspot "approval followed by nothing" (555, C11) and to 2,025 transmissions − 1,464 receptions = 561 in `macro_log`. The simple hypothesis that the script excludes absorbed bills does not explain the difference. · **Status:** ⚠️ unexplained
- **The 556 cases (Cases tab, 16 variants):** all are XVII cases (`L17_...`). Variant 1 (333 cases, 59.89 %): C: Bill presented → Committee referral → Committee stage → Floor debate → Approved and transmitted, and then nothing, e.g. `L17_iter36562` (presented 15.03.2013, transmitted 17.04.2014). Variant 2 (131 cases, 23.56 %): S: Bill presented → Committee referral → Approved and transmitted, nothing after, e.g. `L17_iter36406` (presented 15.03.2013, transmitted 15.03.2017). So these are bills that were approved and passed on and never received by the other chamber in the data.
- **Explanation (hypothesis, to confirm in C11):** the 482 merged bills of the hotspot (outcome Absorbed) have **no "Absorbed" event** in `macro_log.csv`. They only carry `outcome` = Absorbed in `disco_log.csv`, which `macro_log` does not have (pitfall 4). So Disco cannot exclude them in `macro_log`, and 556 ≈ 555 (hotspot C11). 556 − 482 = 74, close to the 70 of the report, which excludes absorbed bills via the outcome. The script and Disco therefore agree in substance, only the filter population differs. · **Status:** ✅ explained (the 482 absorbed bills are confirmed in C11: 556 − 482 = 74, and 542 − 482 = 60 closed cases, close to the report's 70 and 73)
- **Screenshots:** `C10_R9.png` (steps 1 + 2, filter stack and count), `C10_3_case_1.png` (`L17_iter36562`), `C10_3_case_2.png` (`L17_iter36406`)

#### C11 – Top hotspot: "approval followed by nothing" (555) (disco_log)
- **Reviews:** the biggest hotspot of the conformance analysis (Fig. 4): 555 cases = 482 merged bills (outcome Absorbed) + 73 approved in one chamber and never received by the other. It also tests the explanation of C10.
- **Setup:** `disco_log.csv`, clear the stack first. Filter 1: **Endpoints**, end activity {C: Approved, sent to Senate, S: Approved, sent to Chamber}. Filter 2: Attribute `outcome` *Forbidden* Pending. Read the count. Then add filter 3: Attribute `outcome` *Mandatory* Absorbed (read the count). Then replace filter 3 by Attribute `outcome` *Forbidden* Absorbed (read the count).
- **Expected:** filters 1 + 2: 555 cases · + Absorbed: 482 · without Absorbed: 73.
- **Result:** filters 1 + 2: **542 cases** (expected 555, 13 fewer) · + Absorbed: **482** ✅ (exact) · without Absorbed: **60** (expected 73, 13 fewer; 542 − 482 = 60). · **Status:** ⚠️ the 482 merged bills are confirmed exactly, which also confirms the explanation of C10. The remaining 13 cases are missing in Disco. Possible reason (not verified): Disco's Endpoints filter keeps only cases whose **last** event is the approval, while the alignment hot-spot "Approved and transmitted (unexpected)" can also count cases where something else follows the approval. In `macro_log` the same filter gave 556 cases including open ones, so the populations differ slightly.
- **Screenshots:** `C11_1_end_at_approval_closed.png`, `C11_2_absorbed.png`, `C11_3_not_absorbed.png`
- **Comment:** Report and slides say 555, the review guide says 566/567 elsewhere. The guide itself says hotspot counts are not stable (±1–2). See D-5.

#### C12 – "Final approval unexpected" (52 cases) (macro_log)
- **Reviews:** the hotspot of Fig. 4 where a Final approval is recorded and the bill continues anyway (52 cases; 31 are laws with more than two readings, where a Chamber status "finally approved" was recorded on a text that the Senate then amended). **Does not review:** the 31 laws (macro_log has no `outcome`) and the other 21 cases, which the report did not check by hand.
- **Setup:** `macro_log.csv`, clear the stack before each step. Filter **Follower** *Mandatory*:
  1. "Final approval" *eventually followed by* "Received by other chamber"
  2. "Final approval" *eventually followed by* "Approved and transmitted"
- **Expected:** order of magnitude up to 52 cases (steps 1 and 2 together, overlaps possible).
- **Result:** step 1: **4 cases** · step 2: **1 case**, together at most 5 (expected: order of magnitude 52). The report's 52 are alignment deviations, which are broader than "followed directly by a reception or transmission": a final approval can also be followed by a new reading that starts with a referral. · **Status:** ⚠️ not reproducible with case-level filters: 4, 1 and 8 cases, all far below 52. The 52 are alignment deviations against the de jure model, and the report itself says the other cases beyond the 31 laws were not checked by hand. Disco confirms only that such cases exist and are rare.
  3. Follower *Mandatory*: "Final approval" *eventually followed by* any activity that is not an ending, i.e. {Committee referral, Committee stage, Floor debate, Approved and transmitted, Received by other chamber, Final approval}. Expected: close to 52. Result: **8 cases** · Screenshot: `C12_3_final_then_anything.png`
- **Screenshots:** `C12_1_final_then_received.png`, `C12_2_final_then_transmitted.png`, `C12_3_final_then_anything.png`

#### C13 – OPEN POINT: laws without a law record (46) (laws_log)
- **Reviews:** the report's statement that 46 laws end at Final approval with no promulgation or publication record, and the open question why 1,069 − 46 = 1,023 does not equal the 1,024 promulgations of the map. Also why Fig. 4 shows no "Promulgation (missing)" hotspot although the de jure model requires promulgation and publication.
- **Setup:** `laws_log.csv`, clear the stack before each step.
  1. Filter **Endpoints**, end activity {C: Final approval, S: Final approval}. Expected 46 cases.
  2. Filter **Follower** *Forbidden*: Law promulgated *eventually followed by* Published in Official Gazette, then Activity *Mandatory* Law promulgated. Expected 1 case (promulgated, not published).
  3. Filter **Activity** *Mandatory* Law promulgated. Count the cases (the map shows 1,024 promulgation events). Expected 1,023 or 1,024 cases.
- **Result:** step 1: **43 cases** (expected 46) · step 2: **1 case** ✅ · step 3: **1,024 cases** (one promulgation event per case) · **Status:** ✅ the puzzle is solved (see below), with 3 cases left over in step 1.
- **Resolution of the numbers:** 1,069 laws − 1,024 with a promulgation = **45 laws without promulgation**. The 1,023 publications leave 1,069 − 1,023 = **46 laws without publication**: the 45 without promulgation plus the 1 promulgated but not published (step 2). So the report's "46 laws without promulgation/publication" are the laws without a **publication**, and 45 of them also lack the promulgation. There is no contradiction between 1,023 and 1,024 (D-2). In Disco only 43 of the 45 end with a Final approval; the other 2 end with a different activity (not checked).
- **Side observation:** R4 has 1,014 activations in Table 9. 1,024 promulgated laws minus 7 constitutional laws that have a promulgation (C8) would be 1,017, not 1,014. The difference of 3 is unexplained and can be asked of the authors.
- **Follow-up for §5.2 (already answered by C1):** `macro_log.csv` has Promulgation 1,024 and Publication 1,023 events, the same numbers as `laws_log.csv`. So no promulgation or publication was added artificially for the 46 laws, and they should appear as model moves in the alignments. Fig. 4 has no such hotspot, which stays an open question for the authors (D-3).
- **Screenshots:** `C13_1_laws_ending_at_final_approval.png`, `C13_2_promulgated_not_published.png`, `C13_3_promulgated_cases.png`

---

## 4. Results overview

| ID | Test | Log | Status | Screenshot | Short comment |
|---|---|---|---|---|---|
| I1 | Import `disco_log` | disco_log | ✅ | `I1_import_disco_log.png` | counts match; date-only timestamps |
| I2 | Import `laws_log` | laws_log | ✅ | `I2_import_laws_log.png` | 1,069 cases; 21 activities |
| I3 | Import `macro_log` | macro_log | ✅ | `I3_import_macro_log.png` | 18,337 cases incl. pending |
| A1 | Overall statistics | disco_log | ✅ | `A1_statistics_total.png` | median 2 only roughly visible |
| A2 | Per legislature | disco_log | ✅ | `A2_<xvii/xviii/xix>_1..4.png` | all three match Table 6 |
| A3 | Validation XVIII | disco_log | ⚠️ | `A3_xviii_2_decree.png`, `_3_lapsed`, `_4_constitutional`, `_5_timeframe` | 316 vs. 315 remains, not a boundary effect |
| A4 | Outcome distribution | disco_log | ✅ | none (derived from I1, I2, A2, A5) | no separate test needed |
| A5 | Examined sub-log | disco_log | ✅ | `A5_1_not_pending.png`, `A5_2b_examined_with_approved.png`, `A5_3b_examined_closed_with_approved.png` | needs the 2 "Approved" activities; list should be in the report |
| A6 | No consultative activities | disco_log | ✅ | `A6_activity_list1.png`, `A6_activity_list2.png` | 35 activities, none consultative |
| A7 | Case Delrio | disco_log | ✅ | `A7_case_delrio.png` | identical to Table 7, with minutes |
| A8 | Same-day order | disco_log | ✅ | `A7_case_delrio.png`, `A8_case_38765.png`, `A8_case_38770.png` | 3 cases, order correct via minute offsets |
| B1 | Variants of laws | laws_log | ✅ | `B1_variants_laws_cases.png` | 1,069 / 113 / 36.86 % / 80.36 % |
| B2 | Activity frequencies | laws_log | ✅ | `B2_laws_activities.png` | 16/16 match; 5 extra rare activities; no consultative events |
| B3 | Start activities | laws_log | ✅ | `B3_start_committee_referral_case.png` | starts 520 / 548 / 1 match Fig. 3; 1 anomalous case |
| B4 | Map vs. Fig. 3 | laws_log | ✅ | `B4_map_paths_filtered.png` | same activities and arcs, 2 extra arcs with frequency 1 |
| B5 | Self-loop S-referral | laws_log | ✅ | `B5_1_follower_s_referral_loop.png`, `B5_2_top5_map.png` | 27 cases with the loop; loop is in the top 5 |
| C1 | macro_log statistics | macro_log | ⚠️ | `C1_macro_activities.png` | 17 activities, 8th exit is "Sent back by the President", not "Removed from agenda" |
| C2 | R1 | laws_log | ✅ | `C2_R1.png` | 1,067 of 1,069 |
| C3 | R2 | macro_log | ⚠️ | `C3_1_floor_without_referral.png`, `C3_2_final_without_referral.png`, `C3_3_transmitted_without_referral.png` | |
| C4 | R3 | disco_log | ✅ | `C4_0_bill_types.png`, `C4_1_deliberating_seat.png`, `C4_2_restricted_types.png`, `C4_3_deliberating_seat_law.png`, `C4_4_deliberating_seat_closed.png` | |
| C5 | R4 | disco_log | ✅ | `C5_1_promulgation_over_31d.png`, `C5_2_promulgation_over_31d_not_constitutional.png`, `C5_3_promulgation_before_final.png` | |
| C6 | R5 | laws_log | ✅ | `C6_1_publication_over_30d.png`, `C6_2_publication_over_31d.png` | 21 for > 30 d, 14 for > 31 d |
| C7 | R6 | disco_log | ⚠️ | `C7_1_decree_laws.png`, `C7_2_over_61d_1.png`, `C7_2_over_61d_2.png`, `C7_3_over_60d.png`, `C7_4_over_54d.png` | |
| C8 | R7 / constitutional laws | disco_log | ✅ | `C8_1_constitutional_laws.png`, `C8_2_constitutional_activities.png` | 10 laws, 8 variants, all ≥ 4 readings; 3-month interval not checked |
| C9 | R8 | laws_log | ✅ | `C9_1_chamber_to_chamber.png`, `C9_2_senate_to_senate.png` | |
| C10 | R9 | macro_log | ⬜ | `C10_R9.png`, `C10_3_case_1.png`, `C10_3_case_2.png` | 556 vs 70: absorbed bills have no event in macro_log (see C11) |
| C11 | Hotspot 555 | disco_log | ⚠️ | `C11_1_end_at_approval_closed.png`, `C11_2_absorbed.png`, `C11_3_not_absorbed.png` | 542 vs 555; Absorbed 482 exact; 13 cases unexplained |
| C12 | Final approval unexpected | macro_log | ⚠️ | `C12_1_final_then_received.png`, `C12_2_final_then_transmitted.png`, `C12_3_final_then_anything.png` | 4, 1 and 8 cases; 52 not reproducible without alignments |
| C13 | 46 laws without law record | laws_log | ✅ | `C13_1_laws_ending_at_final_approval.png`, `C13_2_promulgated_not_published.png`, `C13_3_promulgated_cases.png` | 46 = laws without publication (45 + 1); 1,024 promulgations explained |

---

## 5. Discrepancy log

| No. | Test | Expected | Disco | Cause (suspected/proven) | Consequence for report / slides |
|---|---|---|---|---|---|
| D-1 | B1 / I2 | 1,069 laws / 113 variants (report) vs. 1,070 / 114 (review guide) | 1,069 cases, 113 variants | Guide is outdated, report is right | none for the report; correct the guide if it is kept |
| D-2 | C13 | 1,069 − 46 = 1,023 vs. 1,024 promulgations | 1,024 laws have a promulgation, 1 of them has no publication | the 46 are laws without **publication** (45 without promulgation + 1 promulgated, not published) | correct the wording in the report: "46 laws without publication" |
| D-3 | C13 | de jure model requires promulgation, Fig. 4 shows no hotspot for it | `macro_log` has the same 1,024 promulgations and 1,023 publications as `laws_log`, so nothing was added for the 45 laws | open, ask the authors why "Promulgation (missing)" is not a hotspot | explain or add in §5.2 |
| D-4 | A3 | 316 vs. 315 official laws | 316, also with timeframe filter 2018-03-23 to 2022-10-12 | not a boundary effect, still unexplained | keep the report wording that one law stays unexplained |
| D-5 | C11 | 555 (report) vs. 566/567 (guide example) | 542 closed cases end at an approval, of which 482 Absorbed (exact) and 60 others | the report's 73 non-absorbed vs. 60 in Disco, 13 cases difference, cause not verified; the guide's 566/567 is not supported by any count | check the 13 cases with the authors, do not use 566/567 |
| D-8 | I2 | consultative events only in side log | `laws_log.csv` has `is_consultative`, only value "false"; no consultative activity among the 21 | resolved in B2 | none |
| D-9 | I2 / B2 | 12,420 events (typo in the import note) | 12,474 events (activity list, import screenshot) | typing error when copying the import note | none, corrected in I2 |
| D-10 | B3 | start arcs 548 (C) / 520 (S) in Fig. 3; protocol wrongly expected 549 | 548 / 520 / 1 | the 549 are events; 1 case `L18_iter45032` has a referral dated before its presentation | report text "two entry points" is fine, optionally mention the single anomalous case |
| D-11 | C1 | 8 exits incl. "Removed from agenda" (report §5.2 and review guide) | exits: Absorbed, Withdrawn, Decree-law lapsed, Split off, Returned to Government, Rejected, Inadmissible, Sent back by the President (1 event) | the report text names an exit that is not in `macro_log.csv` | correct the exit list in §5.2 (and in the de jure model description if it contains the activity) |
| D-12 | C7 | R6: no conversion law published > 60 d after presentation (report §5.2, §5.5, Table 9) | `L18_iter47765`: presented 30.04.2019, published 01.07.2019 = 62 days | script may measure to promulgation (56 d) or another event; or a data/measurement error | clarify how R6 is computed; if presentation → publication, the claim "no case > 60 d" is false for 1 case |

---

## 6. Sentences for the report and slides (fill in after the tests)

- Report (e.g. §4 or §5.1): "Disco shows the same ___ variants and ___ cases for the laws as the PM4Py script (deviation: ___)."
- Report (§5.2): "We re-computed rules R___ in Disco with follower filters: ___ violations in Disco versus ___ in the script (___)."
- Slides: 1–2 screenshots on slide 7 (process map) and slide 8 (rule checks): `B4_map_paths_filtered.png`, `C5_R4.png` or `C11_hotspot_555.png`.
- Do not claim "all results were reproduced in Disco". Name only the points actually checked (fitness, precision and alignments are outside Disco, see pitfall 6).

## 7. Open points after the tests
- [ ] Clarify the discrepancies from section 5 with Lorenzo and Mario
- [ ] If needed, correct numbers in the report (only via the scripts and `numbers.tex`)
- [ ] Optionally compute fitness/precision of the miners in ProM/Apromore
