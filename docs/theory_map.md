# Theory map: PODS course material → this project

This file links every technique used in the project to the course material where it was taught,
so the report can cite it and reviewers can study it. Citation format used in the report:
**[Lx, s.y]** = slide *y* of PODS lecture *x* (J. Carmona, UPC, Fall 2026). Slide numbers are the
PDF page numbers of the lecture decks in the course folder.

| Key | Deck (course folder) | Topic |
|---|---|---|
| L1 | `Introduction/PODS-Lecture-1.pdf` | Course intro, BPM context, events and event logs |
| L2 | `M1 - Process Mining Overview/PODS-Lecture-2.pdf` | Transition systems, Petri nets, workflow models |
| L3 | `M1 - Process Mining Overview/PODS-Lecture-3.pdf` | Soundness, Petri-net properties, free-choice / block-structured nets |
| L4 | `M2 - Discovery/PODS-Lecture-4.pdf` | Quality dimensions, alpha-family discovery |
| L5 | `M2 - Discovery/PODS-Lecture-5.pdf` | Noise, Heuristics Miner, Fuzzy Miner |
| L6 | `M2 - Discovery/PODS-Lecture-6.pdf` | Representational bias, process trees, Inductive Miner |
| L7 | `M3 - Conformance Checking/07 - conformance_checking.pdf` | Rule checking, token replay, alignments, precision |
| L8 | `M3.5/08 - project_management.pdf` | PM² methodology, event-log extraction and quality issues |
| L9 | `M4 - Process Enhancement/09 - process_enhancement.pdf` | Repair/extension, decision mining, bottlenecks, social networks |
| L10 | `M4 - Process Enhancement/10 - process_enhancement_examples.pdf` | Variant analysis, drift, performance mining, predictive monitoring |
| L11 | `M4 - Process Enhancement/11 - multiperspective_pm.pdf` | Multi-perspective (data/resource/time) conformance |
| L12 | `M4 - Process Enhancement/12 - object-centric-pm.pdf` | Object-centric process mining, flattening problems |

Readings: R-PM² = van Eck et al., *PM²: a process mining project methodology* (CAiSE 2015, `M3.5/pm_methodology.pdf`);
R-QD = Carmona et al., *Conformance Checking*, ch. 3 "Quality dimensions" (`M3/quality_dimensiosn.pdf`);
R-CC = same book, ch. 4 "A first take on conformance checking" (`M3/cc_reading.pdf`);
R-CACM = van der Aalst, *Process mining*, CACM 55(8), 2012 (`Introduction/Process_Mining_Reading.pdf`).

## Concept → slides

### Event data and process models (M1)
- Event = activity + case + timestamp (+ attributes): **L1 s.28–29**; events may carry attributes, cases may carry attributes: **L9 s.16–17**.
- Petri net (P,T,F), enabling and firing rule: **L2 s.19–22**. Workflow net, proper start/end: **L2 s.33–35**, **L7 s.10**.
- Silent (τ) transitions and duplicate labels: **L2 s.41**; case state vs system state: **L2 s.42–45**.
- Soundness (option to complete, proper completion, no dead transitions): **L3 s.6–7, s.19–20**, **L4 s.63–70**.
- Free-choice and block-structured nets (basis of BPMN and of the Inductive Miner output): **L3 s.23–27**.

### Discovery (M2)
- Four quality dimensions and the "four forces" (fitness, precision, generalisation, simplicity): **L4 s.6–8**, examples **s.9–29**; reading R-QD.
- Alpha algorithm, ordering relations (>, →, ||, #): **L4 s.41–57**; log completeness **s.58–59**; short loops are a problem **s.71–79**; α is not robust to noise **L4 s.41, s.84**, **L5 s.4**.
- Noise and its impact: **L5 s.5–10**.
- Heuristics Miner (dependency measure, frequency thresholds, local split/join, may be unsound): **L5 s.11–22**.
- Fuzzy Miner / map metaphor (significance, correlation, edge filtering, aggregation) — the idea behind Disco/Apromore process maps: **L5 s.23–38**.
- Representational bias: **L6 s.7–10**. Process trees (→, ×, ∧, ↺): **L6 s.13–16**.
- Inductive Miner (cuts on the DFG, sound and fitting, flower model fallback): **L6 s.17–25**.

### Conformance (M3)
- Conformance checking = deviations between observed and modelled behaviour; token replay vs alignments: **L7 s.7**.
- Rule checking (cardinality, precedence/response, ordering, exclusiveness; rule-based fitness; association of violations): **L7 s.13–28**; exercises in `M3/RULE_CHECKING_EXERCISES.pdf`.
- Token-based replay (missing/remaining tokens, aggregated hotspots, fitness ratio, limitations): **L7 s.29–39**.
- Alignments (synchronous/log/model moves, A* on the synchronous product, cost function): **L7 s.51–74**; normalised fitness **s.75–77**.
- Precision with escaping edges (ETC) and its alignment-based version: **L7 s.78–80**.
- Multi-perspective conformance (data, resource and **time** constraints, e.g. "at most one week between X and Y"): **L11 s.4–10**; multi-perspective alignments **s.11–22**; data Petri nets **s.29–37**.

### Methodology (M3.5)
- PM² stages (problem framing, data collection, process analysis, interpretation, impact): **L8 s.4–21**; reading R-PM².
- Process-selection criteria (health, importance, feasibility, data): **L8 s.6**.
- Event-log extraction: case id, milestones, case vs event attributes: **L8 s.7–8**.
- Log quality issues: case-id correlation **s.11**, **coarse timestamp granularity and repair by known ordering** **s.12**, start/complete states **s.13**, **activity relabelling (keep the original label in a column)** **s.14**, incomplete cases, noise, concept drift, missing values **s.15**.
- Analysis workflow (discover → sanity checks → conformance or performance → variant analysis): **L8 s.17**; use cases incl. **temporal compliance** **s.19**; validation with statistical tests **s.20**.

### Enhancement (M4)
- Model repair vs extension, perspectives (time, resource, data, cost): **L9 s.4–18**.
- Replay to project times/frequencies onto a model: **L9 s.20–26**.
- Decision mining with decision trees, predictor variables incl. context (e.g. changes in legislation): **L9 s.27–47** (context **s.38**).
- Bottlenecks: waiting time, service time, routing probabilities via timed replay: **L9 s.48–62**.
- Organisational mining: resource–activity matrix **s.64–67**, social networks and centrality **s.68–71**, handover of work **s.72–79**, profiles/clustering **s.80–82**.
- Variant analysis / log delta analysis: **L10 s.6–7**. Concept drift detection: **L10 s.8–9**.
- Performance mining: dotted charts, timeline diagrams, performance-annotated dependency graphs: **L10 s.11**.
- Predictive process monitoring (outcome prediction, aggregation and index-based encodings, prefix bucketing): **L10 s.13–23**.
- Object-centric process mining: single case notion assumption **L12 s.23**, objects and relations **s.24–33**, flattening **s.34–37**, deficiency / convergence / divergence **s.38–42**, OCEL in PM4Py **s.44–46**.

### Tools seen in the labs
- Disco: process map (frequency/performance), filters (performance, follower, attribute, variation), animation — `Lab1/DISCOTutorial_*.pdf`, `Lab5/.../DISCOTutorial_Compliance.pdf`.
- Apromore: Process Discoverer (map ↔ BPMN via Split Miner), filters (Case > Path with time interval = temporal compliance; Case > Performance = SLA; Rework & repetition), handoff analysis with the resource perspective — `Lab2/Tutorial Apromore Automated discovery.pdf`, `Lab5/Apromore Compliance checking.pdf`, `Lab8/.../Apromore What-If Exercises.pdf`.
- ProM Lite 1.4: Inductive Miner, alignments ("Replay a Log on Petri Net for Conformance Analysis"), social network miner — `Lab3/prom-lite-1.4-all-platforms`.
- PM4Py: all of the above in Python (`M4/OCEL_PM4PY.ipynb` for OCEL).
