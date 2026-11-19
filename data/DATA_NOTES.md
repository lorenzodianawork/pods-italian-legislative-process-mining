# Data notes: how the data was obtained and integrated

Retrieved on **2026-11-03** (UTC). Scope: legislatures XVII (2013), XVIII (2018), XIX (2022–).

## 1. Camera dei Deputati (`data/raw/camera/`)

- The SPARQL endpoint `dati.camera.it/sparql` returned HTTP 502 for every query on the retrieval day, so we used the official **RDF dumps** (N-Triples, zipped) from `https://dati.camera.it/ocd/dump/`.
- Files (one pair per period: XVII–XVIII in the plain file, XIX in the `-19` file): `atto`, `statoIter`, `assegnazione`, `trasmissione`.
- Integrity: `SHA256SUMS.txt`; retrieval time: `RETRIEVED_AT.txt`. The original zips are committed; extracted `.rdf` files are git-ignored.
- `statoIter` has **no link back to the bill**; the link is the property `ocd:rif_statoIter` in the `atto` dump, so `atto` is required.
- Licence: **CC BY-SA 4.0**, © Camera dei Deputati – dati.camera.it.

Script: `scripts/download_all.sh` (download) and `scripts/build_event_log.py` (join → `data/processed/iter_camera.csv`).

## 2. Senato della Repubblica (`data/raw/senato/`)

Extracted from the SPARQL endpoint `https://dati.senato.it/sparql` with `scripts/extract_senato.py`; the exact queries are saved in `queries/`, row counts and timestamps in `MANIFEST.json`.

| File | Content | Rows |
|---|---|---|
| `ddl.csv` | one row per reading of a bill (`fase` = `S.601`, `C.1248-B`...), with `idDdl`, chamber, presented/transmitted, date, last state | 19,801 |
| `assegnazioni.csv` | assignments to committees (date, committee, `sede`: referente / redigente / deliberante / legislativa; `tipoCommissione`) | 109,220 |
| `iter.csv` | membership of readings in an iter (`idDdl`, progressive number) | 20,636 |

Constraints of the endpoint that shaped the extractor (all discovered empirically, see `docs/senato_probe*_output.txt`):

- **Silent cap of 10,000 rows per query** → large tables are fetched with monthly date windows; the script aborts if any window reaches the cap.
- HTTP 403 on POST, on `STR/STRAFTER` filters and on URLs longer than ~4 KB → GET only, date-string filters, short queries.
- **Completeness check**: for each legislature, the rows retrieved are compared with `COUNT(*)`; all checks passed ("OK, completo").
- In legislature XVIII the ddl query returned 6,515 rows for 6,479 distinct ddl (multiple state rows); duplicates removed.
- Licence: Senato open data are released under **CC BY 3.0 (Italy)** – verify the wording at https://dati.senato.it before publishing the report.

## 3. Integration and translation (`analysis/01_build_logs.py`)

The first integration (`scripts/build_unified_log.py`, output `data/processed/unified_log.csv`) is kept for reference.
The log used in the report is built by `analysis/01_build_logs.py` and written to `data/processed/en/`.

- **Case = iter.** The Senate `idDdl` is shared by all readings of the same text in both chambers (18,337 iters; 1,280 with ≥2 readings).
- **Join Chamber ↔ Senate** on (legislature, number): Chamber `ac17_1248` ↔ Senate reading `fase = C.1248`, also for second readings (`ac17_1248-B` ↔ `C.1248-B`). 11,766 Chamber bills attached, 93 not attachable (composite numbers).
- **Reading order** recomputed from presentation dates (the Senate `progressivoIter` is unreliable).
- **Events**: Chamber states (`statoIter`), Chamber assignments (with committee parsed from the title), Senate presentation/reception, Senate assignments (primary = committee referral; consultative = side log, flag `is_consultative`), Senate latest state of each reading, law promulgation and Gazette publication parsed from the Chamber `description` field.
- **Translation**: every event keeps `activity_it` (original label) and gets `activity_en` (literal English) and `activity` (stage-level mining activity with chamber prefix `C:`/`S:`/none). Mapping in `activity_mapping.csv`; committees mapped to English policy areas in `committees_en.csv`.
- **Same-day ordering**: by reading number and stage rank (presentation < referral < examination < report < floor < approval < final approval < promulgation < publication). In `disco_log.csv` and the XES the reconstructed order is encoded as minutes after midnight.
- **Cleaning** (counts in `results/cleaning_steps.csv`): duplicate reception/transmission records, exact duplicates, referral status merged into the assignment record, status-based law events replaced by promulgation/Gazette dates, one promulgation date with a year typo repaired, merged bills (unified texts) detected and labelled *Absorbed*.
- **Outcome** per case: Law (final approval / promulgation) > terminal state of the last reading > *Lapsed at end of legislature* (XVII, XVIII) / *Pending* (XIX). The 2016 constitutional reform, approved by Parliament and rejected by referendum, is relabelled by hand.

Validation against the official statistics of the XVIII legislature (Camera dei deputati, *La produzione normativa nella XVIII legislatura*): 316 laws (official 315), 104 decree-law conversions (104), 41 lapsed decree-laws (41), 4 constitutional laws (4).

## 4. Known limits (please read before analysing)

1. **Day-level timestamps** → the order of same-day events is reconstructed, durations below one day are meaningless.
2. **Senate internal detail is thin**: only presentation date, assignments and the latest state of each reading. Senate examinations and floor debates are mostly invisible.
3. **Most bills never move**: the median case has 2 events (presented, referred). Analyses of the process use sub-logs (enacted laws, examined bills) and say so.
4. **Convergence**: bills merged into a unified text carried by another iter end with an approval and no reception (482 iters flagged `merged`).
5. **Initiative** is known only for bills that have a Chamber reading; Senate-only bills have initiative *Unknown*.
6. **Decree-laws**: the publication date of the decree is not in the data; the decree date (from the title) and the presentation date are used as bounds.
7. Bill **titles** are kept in Italian (`title_it`).
