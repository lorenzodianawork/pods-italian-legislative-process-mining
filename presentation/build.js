// PODS final presentation - Google Slides friendly (Arial only, native shapes/text, charts as PNG)
const pptxgen = require("pptxgenjs");
const SKILL = process.env.PPTX_SKILL_DIR || "."; // folder of the pptx skill (provides scripts/apply_theme.js)
const { applyTheme } = require(SKILL + "/scripts/apply_theme.js");

const THEME = {
  name: "PODS Parliament",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: "1E1E24", lt1: "FFFFFF", dk2: "14213D", lt2: "F2F4F7",
    accent1: "1F5FA8", // Chamber blue
    accent2: "B5432F", // Senate red
    accent3: "2E7D32", // law green
    accent4: "9AA3AF", // grey
    accent5: "C77C02", // decree-law amber
    accent6: "6B7280",
    hlink: "1F5FA8", folHlink: "6B7280",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.author = "Lorenzo Diana, Sarah Marcos Garces, Mario Prisco";
pres.title = "How a Bill Becomes Law in Italy";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.35, w: 8.8, h: 1.5, fontSize: 38, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.0, w: 8.8, h: 0.6, fontSize: 18, color: "CADCFC", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.28, w: 7.6, h: 0.75, fontSize: 24, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.3, y: 5.2, w: 0.4, h: 0.25, fontSize: 9, color: "6B7280", align: "right" },
});
pres.defineSlideMaster({
  title: "CLOSING_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.28, w: 7.6, h: 0.75, fontSize: 24, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
});

// ------------------------------------------------------------ helpers
const SPEAKER_COL = { Lorenzo: C.accent1, Sarah: C.accent3, Mario: C.accent2 };
function speaker(slide, name) {
  slide.addText(name, {
    x: 8.35, y: 0.42, w: 1.15, h: 0.36, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.18,
    fill: { color: SPEAKER_COL[name] }, color: C.background1, fontSize: 11, bold: true, align: "center", valign: "middle",
    margin: 0, isTextBox: true, objectName: "speaker",
  });
}
function box(slide, x, y, w, h, opts = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08, fill: { color: opts.fill || C.background2 },
    line: opts.line ? { color: opts.line, width: 1 } : { type: "none" }, objectName: opts.name || "card",
  });
}
function text(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, fontSize: 14, color: C.text1, valign: "top" }, o));
}
function stat(slide, x, y, w, num, label, col, size) {
  text(slide, num, { x, y, w, h: 0.62, fontSize: size || 34, bold: true, color: col, valign: "bottom", objectName: "stat" });
  text(slide, label, { x, y: y + 0.66, w, h: 0.62, fontSize: 12, color: C.accent6, objectName: "stat-label" });
}
function arrow(slide, x1, y1, x2, y2, col, dash) {
  slide.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    flipH: x2 < x1, flipV: y2 < y1, line: { color: col || "6B7280", width: 1.5, endArrowType: "triangle", dashType: dash || "solid" },
  });
}
function step(slide, x, y, w, label, col) {
  slide.addText(label, {
    x, y, w, h: 0.55, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, fill: { color: col }, color: C.background1,
    fontSize: 11, bold: true, align: "center", valign: "middle", margin: 2, isTextBox: true, objectName: "step",
  });
}
const IMG = __dirname + "/img/";

// ============================================================ 1. title
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Opening" });
s.addText("How a Bill Becomes Law in Italy", { placeholder: "title" });
s.addText("Process mining of the bicameral legislative process, 2013-2026", { placeholder: "body" });
text(s, "Lorenzo Diana  ·  Sarah Marcos Garces  ·  Mario Prisco", { x: 0.6, y: 4.35, w: 8.8, h: 0.35, fontSize: 14, color: C.background1, bold: true });
text(s, "Process-Oriented Data Science (PODS) · MSc Data Science · UPC Barcelona, December 2026", { x: 0.6, y: 4.72, w: 8.8, h: 0.3, fontSize: 11, color: "CADCFC" });
// motif: chamber dots
s.addShape(pres.shapes.OVAL, { x: 0.6, y: 0.75, w: 0.32, h: 0.32, fill: { color: C.accent1 }, line: { type: "none" } });
s.addShape(pres.shapes.OVAL, { x: 1.02, y: 0.75, w: 0.32, h: 0.32, fill: { color: C.accent2 }, line: { type: "none" } });
s.addShape(pres.shapes.OVAL, { x: 1.44, y: 0.75, w: 0.32, h: 0.32, fill: { color: C.accent3 }, line: { type: "none" } });
s.addNotes(
`[LORENZO - 0:10] Good morning. We are Lorenzo, Sarah and Mario, and we studied the Italian legislative process as a business process: every bill is a case, from presentation to law.`);

// ============================================================ 2. domain + problem (Lorenzo)
pres.addSection({ title: "Domain, data and method (Lorenzo)" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Domain, data and method (Lorenzo)" });
s.addText("One text, approved by both chambers", { placeholder: "title" });
speaker(s, "Lorenzo");
// de jure diagram (simplified Figure 1 of the report): chamber A (blue), chamber B (red), law (green)
function seg(x1, y1, x2, y2, col, dash, head) {
  s.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    flipH: x2 < x1, flipV: y2 < y1,
    line: Object.assign({ color: col || "6B7280", width: 1.5, dashType: dash || "solid" }, head ? { endArrowType: "triangle" } : {}),
  });
}
function node(x, y, w, label, col) {
  s.addText(label, {
    x, y, w, h: 0.5, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, fill: { color: col }, color: C.background1,
    fontSize: 9, bold: true, align: "center", valign: "middle", margin: 2, isTextBox: true, objectName: "step",
  });
}
function xor(cx, cy) {
  s.addText("\u00D7", {
    x: cx - 0.16, y: cy - 0.16, w: 0.32, h: 0.32, shape: pres.shapes.DIAMOND, fill: { color: C.background1 },
    line: { color: "6B7280", width: 1.25 }, color: C.text1, fontSize: 10, bold: true, align: "center", valign: "middle",
    margin: 0, isTextBox: true, objectName: "choice",
  });
}
const yA = 1.35, yB = 2.55, bw = 1.2, bg = 0.2, bx0 = 0.5;
const bxs = [0, 1, 2, 3].map((i) => bx0 + i * (bw + bg));        // 0.5, 1.9, 3.3, 4.7
const xdc = bxs[3] + bw + 0.15 + 0.16;                          // centre of the choice diamonds (6.21)
text(s, [
  { text: "Chamber A (blue): where the bill is presented, Chamber or Senate", options: { color: C.accent1, bold: true } },
  { text: "   \u00B7   ", options: { color: C.accent6 } },
  { text: "Chamber B (red): the other one", options: { color: C.accent2, bold: true } },
], { x: 0.5, y: 0.98, w: 8.9, h: 0.25, fontSize: 10 });
["Bill presented", "Committee referral", "Committee examination", "Floor debate and vote"].forEach((t, i) => node(bxs[i], yA, bw, t, C.accent1));
["Received by the other chamber", "Committee referral", "Committee examination", "Floor debate and vote"].forEach((t, i) => node(bxs[i], yB, bw, t, C.accent2));
for (let i = 0; i < 3; i++) { seg(bxs[i] + bw, yA + 0.25, bxs[i + 1], yA + 0.25, null, null, true); seg(bxs[i] + bw, yB + 0.25, bxs[i + 1], yB + 0.25, null, null, true); }
seg(bxs[3] + bw, yA + 0.25, xdc - 0.16, yA + 0.25, null, null, true);
seg(bxs[3] + bw, yB + 0.25, xdc - 0.16, yB + 0.25, null, null, true);
xor(xdc, yA + 0.25); xor(xdc, yB + 0.25);
// approved in A: sent to chamber B
seg(xdc, yA + 0.41, xdc, 2.2, "6B7280"); seg(xdc, 2.2, bxs[0] + bw / 2, 2.2, "6B7280"); seg(bxs[0] + bw / 2, 2.2, bxs[0] + bw / 2, yB, "6B7280", null, true);
text(s, "approved: sent to the other chamber", { x: 1.3, y: 1.95, w: 3.2, h: 0.2, fontSize: 9, color: C.accent6 });
// B: same text -> law
const gx = [6.65, 7.72, 8.79], gw = [0.95, 0.95, 0.71];
["Final approval", "Promulgation", "Gazette"].forEach((t, i) => node(gx[i], yB, gw[i], t, C.accent3));
seg(xdc + 0.16, yB + 0.25, gx[0], yB + 0.25, null, null, true);
seg(gx[0] + gw[0], yB + 0.25, gx[1], yB + 0.25, null, null, true);
seg(gx[1] + gw[1], yB + 0.25, gx[2], yB + 0.25, null, null, true);
text(s, "same text", { x: 6.7, y: 3.1, w: 0.9, h: 0.2, fontSize: 9, color: C.accent6 });
// B amended: shuttle back (the two chambers swap roles)
seg(xdc, yB + 0.41, xdc, 3.4, C.accent2, "dash"); seg(xdc, 3.4, bxs[0] + bw / 2, 3.4, C.accent2, "dash");
seg(bxs[0] + bw / 2, 3.4, bxs[0] + bw / 2, yB + 0.5, C.accent2, "dash", true);
text(s, "amended: shuttle (navetta) back, the two chambers swap roles", { x: 1.3, y: 3.45, w: 4.5, h: 0.22, fontSize: 10, color: C.accent2, italic: true });
// the bill may end in any reading
s.addText("Withdrawn, absorbed, rejected or lapsed: allowed in any reading, not a deviation", {
  x: 6.9, y: 1.9, w: 2.6, h: 0.5, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, fill: { color: C.background1 },
  line: { color: "6B7280", width: 1, dashType: "dash" }, color: C.accent6, fontSize: 9, align: "center", valign: "middle", margin: 3,
  isTextBox: true, objectName: "exits",
});
seg(xdc + 0.14, yA + 0.35, 6.9, 2.0, "6B7280", "dash", true);
seg(xdc + 0.14, yB + 0.15, 6.9, 2.3, "6B7280", "dash", true);
text(s, "Decree-laws (Government): converted within 60 days", { x: 6.9, y: 1.35, w: 2.6, h: 0.45, fontSize: 10, color: C.accent5, bold: true });
// problem strip
box(s, 0.5, 4.05, 9.0, 1.05, { fill: C.background2 });
text(s, "Problem", { x: 0.7, y: 4.17, w: 1.6, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
text(s, "Official reports count laws stage by stage. Nobody follows a bill end to end, failed bills included.", { x: 0.7, y: 4.47, w: 3.6, h: 0.55, fontSize: 11, color: C.text1 });
text(s, [
  { text: "Six questions: ", options: { bold: true } },
  { text: "real process (RQ1) · compliance with the Constitution (RQ2) · where time is lost (RQ3) · the shuttle (RQ4) · the 60-day deadline (RQ5) · which bills become law (RQ6)" },
], { x: 4.6, y: 4.17, w: 4.75, h: 0.85, fontSize: 11, color: C.text1 });
s.addNotes(
`[LORENZO - 0:50] In Italy a law needs the same text approved by both chambers. A bill is presented in one chamber, examined by a committee and voted by the floor, then it moves to the other chamber. If the second chamber changes the text, it goes back: this is the navetta. Then the law is promulgated and published. A bill can also end in any reading, for example withdrawn or lapsed. The Government can also adopt decree-laws, which must be converted within 60 days.
Official reports count laws stage by stage, but nobody follows a bill end to end, failed bills included. So we asked six questions, from what the real process looks like to how the 60-day deadline is used.`);

// ============================================================ 3. data + case notion (Lorenzo)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Domain, data and method (Lorenzo)" });
s.addText("Two open-data sources, one case per bill", { placeholder: "title" });
speaker(s, "Lorenzo");
// sources cards
box(s, 0.5, 1.2, 2.75, 1.2, { fill: C.background2 });
text(s, "Chamber of Deputies", { x: 0.65, y: 1.3, w: 2.5, h: 0.3, fontSize: 13, bold: true, color: C.accent1 });
text(s, "RDF dumps: every state of the procedure, with its date", { x: 0.65, y: 1.62, w: 2.5, h: 0.7, fontSize: 11 });
box(s, 0.5, 2.55, 2.75, 1.2, { fill: C.background2 });
text(s, "Senate", { x: 0.65, y: 2.65, w: 2.5, h: 0.3, fontSize: 13, bold: true, color: C.accent2 });
text(s, "SPARQL endpoint: one row per reading, only its latest state", { x: 0.65, y: 2.97, w: 2.5, h: 0.7, fontSize: 11 });
// running example
text(s, "The same bill changes number at every passage: Law 56/2014", { x: 3.55, y: 1.2, w: 6, h: 0.3, fontSize: 13, bold: true, color: C.text2 });
const ex = [["C.1542", "Chamber", "123 days", C.accent1], ["S.1212", "Senate · amended", "89 days", C.accent2], ["C.1542-B", "Chamber", "7 days", C.accent1]];
ex.forEach((e, i) => {
  const x = 3.55 + i * 1.62;
  s.addText([{ text: e[0], options: { bold: true, fontSize: 14, breakLine: true } }, { text: e[1], options: { fontSize: 9, breakLine: true } }, { text: e[2], options: { fontSize: 9 } }],
    { x, y: 1.6, w: 1.35, h: 0.95, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, fill: { color: e[3] }, color: C.background1, align: "center", valign: "middle", margin: 2, isTextBox: true, objectName: "reading" });
  if (i < 2) arrow(s, x + 1.35, 2.075, x + 1.62, 2.075);
});
arrow(s, 3.55 + 2 * 1.62 + 1.35, 2.075, 8.68, 2.075);
s.addText("Law", { x: 8.68, y: 1.8, w: 0.82, h: 0.55, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, fill: { color: C.accent3 }, color: C.background1, fontSize: 12, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
box(s, 3.55, 2.75, 5.95, 1.0, { fill: "EAF1FA" });
text(s, [
  { text: "Case = iter: ", options: { bold: true, color: C.text2 } },
  { text: "all readings of the same text in both chambers, linked through the Senate iter id. Chamber bills are attached by (legislature, number): 11,766 of 11,859." },
], { x: 3.7, y: 2.85, w: 5.7, h: 0.85, fontSize: 12 });
// stats row
stat(s, 0.5, 3.95, 2.1, "18,337", "cases, legislatures XVII-XIX (2013-2026)", C.text2);
stat(s, 2.75, 3.95, 2.1, "55,857", "events in English, 35 activities", C.text2);
stat(s, 5.0, 3.95, 2.1, "94%", "of the cases never became law: we keep them", C.accent2);
stat(s, 7.25, 3.95, 2.25, "316 vs 315", "laws in the XVIII vs the official report", C.accent3, 28);
s.addNotes(
`[LORENZO - 0:50] We used two open sources: the Chamber publishes every state of the procedure, the Senate only the latest state of each reading.
The key choice was the case notion, because a bill changes number every time it moves: the Delrio law was C.1542, then S.1212 in the Senate, then C.1542-B. Our case is the iter, which groups all these readings.
The result is one English log of 18,337 cases and about 56,000 events. 94% of the cases never became law, and we keep them. Against the official report on the XVIII legislature we count 316 laws instead of 315, and the decree-law figures match.`);

// ============================================================ 4. data quality + method (Lorenzo)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Domain, data and method (Lorenzo)" });
s.addText("Cleaning the log and choosing the tools", { placeholder: "title" });
speaker(s, "Lorenzo");
const issues = [
  ["1", "Merged bills (convergence)", "Five COVID-19 memorial bills merged into one text: the Chamber wrote the same law on all five. 482 iters fixed."],
  ["2", "Same fact recorded twice", "A referral appears as a state and as an assignment record; transmissions in both chambers. Duplicates removed."],
  ["3", "Same-day events", "Day timestamps: ordered by reading and stage (presentation < referral < examination < floor < approval)."],
  ["4", "XIX still running", "3,986 bills still open: times, outcomes and the shuttle use the closed legislatures XVII-XVIII only."],
];
issues.forEach((it, i) => {
  const y = 1.2 + i * 0.92;
  s.addText(it[0], { x: 0.5, y, w: 0.42, h: 0.42, shape: pres.shapes.OVAL, fill: { color: C.accent1 }, color: C.background1, fontSize: 14, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
  text(s, it[1], { x: 1.1, y: y - 0.02, w: 4.6, h: 0.28, fontSize: 13, bold: true, color: C.text2 });
  text(s, it[2], { x: 1.1, y: y + 0.28, w: 4.75, h: 0.58, fontSize: 11 });
});
box(s, 6.05, 1.2, 3.45, 3.3, { fill: C.background2 });
text(s, "Method", { x: 6.25, y: 1.32, w: 3.1, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
text(s, [
  { text: "PM2 methodology", options: { bullet: true, breakLine: true } },
  { text: "Discovery: Alpha, Heuristics, Inductive Miner", options: { bullet: true, breakLine: true } },
  { text: "Conformance: hand-made de jure model, alignments, 9 constitutional rules", options: { bullet: true, breakLine: true } },
  { text: "Performance, shuttle, decision tree on the outcome", options: { bullet: true } },
], { x: 6.25, y: 1.68, w: 3.1, h: 1.75, fontSize: 11, paraSpaceAfter: 4 });
text(s, "Tools", { x: 6.25, y: 3.45, w: 3.1, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
text(s, "Python: PM4Py + scikit-learn. One script reruns everything from the raw data.", { x: 6.25, y: 3.77, w: 3.1, h: 0.65, fontSize: 11 });
s.addNotes(
`[LORENZO - 0:50] The log needed repairs. The most interesting: committees merge similar bills into one text. Five bills on a COVID-19 memorial day were merged, and the Chamber wrote the same law on all five, so it would have been counted five times. We kept it only on the bill that carried the text: 482 iters fixed. We also removed duplicates and ordered same-day events by reading and stage.
The XIX legislature is still running, so times, outcomes and the shuttle use only XVII and XVIII. Everything is scripted in Python with PM4Py and reruns with one command. Sarah will now show the process.`);

// ============================================================ 5. discovery (Sarah)
pres.addSection({ title: "Discovery and conformance (Sarah)" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Discovery and conformance (Sarah)" });
s.addText("The real process: 1,069 laws, 113 variants", { placeholder: "title" });
speaker(s, "Sarah");
s.addImage({ path: IMG + "dfg-1.png", x: 0.75, y: 1.15, w: 3.85 * 0.917, h: 3.85, altText: "Directly-follows graph of the enacted laws" });
text(s, "Process map of the laws (arcs ≥ 3% of the laws)", { x: 0.5, y: 5.08, w: 4.0, h: 0.25, fontSize: 9, color: C.accent6 });
const miners = [
  ["Alpha", "unsound", "Fails already with the 5 most frequent variants: too much variability", C.accent4],
  ["Inductive Miner", "fitness 1.00 · precision 0.19", "Fits every law by construction, but allows almost any order", C.accent1],
  ["Heuristics Miner", "fitness 0.97 · precision 0.79", "Best balance on the laws: sound, 83% of the laws fit exactly", C.accent3],
];
miners.forEach((m, i) => {
  const y = 1.2 + i * 1.12;
  box(s, 4.8, y, 4.7, 0.98, { fill: C.background2 });
  s.addShape(pres.shapes.OVAL, { x: 4.98, y: y + 0.18, w: 0.22, h: 0.22, fill: { color: m[3] }, line: { type: "none" } });
  text(s, m[0], { x: 5.32, y: y + 0.12, w: 1.9, h: 0.3, fontSize: 13, bold: true, color: C.text2 });
  text(s, m[1], { x: 7.1, y: y + 0.14, w: 2.3, h: 0.3, fontSize: 11, bold: true, color: m[3] === C.accent4 ? C.accent6 : m[3], align: "right" });
  text(s, m[2], { x: 5.32, y: y + 0.45, w: 4.05, h: 0.48, fontSize: 11 });
});
text(s, "The map shows the data asymmetry: the Chamber records every stage, the Senate only referral and final state.", { x: 4.8, y: 4.6, w: 4.7, h: 0.5, fontSize: 11, italic: true, color: C.accent6 });
s.addNotes(
`[SARAH - 1:15] This is the map of the 1,069 laws. A law starts in either chamber with similar frequency, passes one reading per chamber, and ends with final approval, promulgation and publication. Note the asymmetry: the Chamber records every stage, the Senate only the referral and the final state.
We compared three miners. Alpha fails, as expected: with our variability it is unsound already with the five most frequent variants. The Inductive Miner fits every law by construction, but its precision is 0.19: it allows almost any order. The Heuristics Miner gives the best balance, fitness 0.97 and precision 0.79 with alignments. For conformance, though, we did not trust a discovered model: we wrote one from the Constitution.`);

// ============================================================ 6. conformance (Sarah)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Discovery and conformance (Sarah)" });
s.addText("The Constitution is followed", { placeholder: "title" });
speaker(s, "Sarah");
stat(s, 0.5, 1.15, 2.6, "95.5%", "of the closed cases fit the de jure model (alignments)", C.accent3);
stat(s, 0.5, 2.5, 2.6, "84.9%", "if we keep only the cases that reached a committee examination", C.text2);
stat(s, 0.5, 3.85, 2.6, "95.8%", "of those, once the merged bills are excluded", C.text2);
box(s, 3.45, 1.2, 2.9, 3.85, { fill: C.background2 });
text(s, "Main deviation", { x: 3.65, y: 1.32, w: 2.6, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
text(s, "555 cases", { x: 3.65, y: 1.68, w: 2.6, h: 0.5, fontSize: 28, bold: true, color: C.accent2 });
text(s, "an approval followed by nothing", { x: 3.65, y: 2.2, w: 2.6, h: 0.3, fontSize: 12 });
text(s, [
  { text: "482 ", options: { bold: true, color: C.accent2 } },
  { text: "are merged bills: the text continues under another iter. An artefact of the case notion, not a violation.", options: { breakLine: true } },
  { text: "73 ", options: { bold: true, color: C.accent2 } },
  { text: "were never received by the other chamber: gaps in the Senate data." },
], { x: 3.65, y: 2.65, w: 2.55, h: 2.3, fontSize: 11, paraSpaceAfter: 6 });
box(s, 6.6, 1.2, 2.9, 3.85, { fill: "EAF1FA" });
text(s, "9 constitutional rules", { x: 6.8, y: 1.32, w: 2.6, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
text(s, [
  { text: "Approved by both chambers (art. 70)", options: { bullet: true, breakLine: true } },
  { text: "Committee before floor (art. 72)", options: { bullet: true, breakLine: true } },
  { text: "No deliberating seat for reserved bills", options: { bullet: true, breakLine: true } },
  { text: "Promulgation within one month (art. 73)", options: { bullet: true, breakLine: true } },
  { text: "Decree-laws in 60 days (art. 77)", options: { bullet: true } },
], { x: 6.8, y: 1.7, w: 2.6, h: 2.0, fontSize: 11, paraSpaceAfter: 4 });
text(s, "98.8% of the rule activations are respected; the few violations are recording errors.", { x: 6.8, y: 3.85, w: 2.6, h: 0.95, fontSize: 11, bold: true, color: C.accent3 });
s.addNotes(
`[SARAH - 1:15] We aligned every closed case with our de jure model, and 95.5% fit. But 70% of the cases were never examined and fit trivially: among the bills that reached a committee, 85% fit, and almost 96% without the merged bills.
The main deviation, an approval followed by nothing, covers 555 cases, and 482 are exactly the merged bills Lorenzo described: an artefact of the case notion, not a violation. The other 73 are transmissions missing from the Senate data.
A model cannot express deadlines, so we also checked nine constitutional rules on the log: 98.8% of the activations are respected, and the few violations are recording errors. The rules hold. Mario will show where the time goes.`);

// ============================================================ 7. bottleneck (Mario)
pres.addSection({ title: "Performance and outcomes (Mario)" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Performance and outcomes (Mario)" });
s.addText("Bills die in committee, before any vote", { placeholder: "title" });
speaker(s, "Mario");
s.addImage({ path: IMG + "waits.png", x: 0.5, y: 1.2, w: 4.35, h: 4.35 / 1.627, altText: "Median waiting days in the Chamber" });
text(s, "Where time is lost (XVII-XVIII, Chamber)", { x: 0.5, y: 3.95, w: 4.35, h: 0.25, fontSize: 10, color: C.accent6 });
s.addImage({ path: IMG + "funnel.png", x: 5.15, y: 1.2, w: 4.35, h: 4.35 / 1.547, altText: "Attrition of Chamber-first bills by initiative" });
text(s, "Who gets through (bills first presented in the Chamber)", { x: 5.15, y: 4.05, w: 4.35, h: 0.25, fontSize: 10, color: C.accent6 });
box(s, 0.5, 4.4, 9.0, 0.75, { fill: C.background2 });
text(s, [
  { text: "73% of the referred bills that do not become law are never examined. ", options: { bold: true, color: C.accent2 } },
  { text: "Once a committee picks a bill, the procedure is fast: the committee agenda is the bottleneck." },
], { x: 0.7, y: 4.5, w: 8.6, h: 0.55, fontSize: 13, valign: "middle" });
s.addNotes(
`[MARIO - 0:50] On the left, the median waits in the Chamber. An enacted law waits six days for its referral and two weeks before the examination. A bill that does not become law waits months at every step, and 73% of those that are referred are never examined. The bottleneck is the committee agenda, not the procedure.
On the right, who gets through: almost every bill is referred, then the curves split. In the end 74% of government bills become law, against 1.3% of parliamentary bills.`);

// ============================================================ 8. shuttle + decree-laws (Mario)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Performance and outcomes (Mario)" });
s.addText("Rare shuttles, decree-laws on the last day", { placeholder: "title" });
speaker(s, "Mario");
stat(s, 0.5, 1.15, 3.6, "84.2%", "of the laws pass each chamber only once: the second chamber approves the text unchanged", C.accent1);
box(s, 0.5, 2.6, 3.6, 2.5, { fill: C.background2 });
text(s, "Median days per reading", { x: 0.7, y: 2.72, w: 3.2, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
const rd = [["Ordinary, Government", "195", "145"], ["Decree-law conversion", "40", "11"]];
text(s, "1st reading", { x: 2.3, y: 3.05, w: 0.85, h: 0.25, fontSize: 10, color: C.accent1, bold: true, align: "center" });
text(s, "2nd reading", { x: 3.15, y: 3.05, w: 0.85, h: 0.25, fontSize: 10, color: C.accent2, bold: true, align: "center" });
rd.forEach((r, i) => {
  const y = 3.38 + i * 0.5;
  text(s, r[0], { x: 0.7, y, w: 1.6, h: 0.4, fontSize: 11, valign: "middle" });
  text(s, r[1], { x: 2.3, y, w: 0.85, h: 0.4, fontSize: 18, bold: true, color: C.accent1, align: "center", valign: "middle" });
  text(s, r[2], { x: 3.15, y, w: 0.85, h: 0.4, fontSize: 18, bold: true, color: C.accent2, align: "center", valign: "middle" });
});
text(s, "One chamber writes, the other approves: changes little, but not always fast.", { x: 0.7, y: 4.42, w: 3.25, h: 0.6, fontSize: 11, italic: true, color: C.accent6 });
s.addImage({ path: IMG + "day60.png", x: 4.45, y: 1.2, w: 5.05, h: 5.05 / 1.583, altText: "Days from presentation to publication of the 312 conversion laws" });
text(s, [
  { text: "46.2% ", options: { bold: true, color: C.accent2, fontSize: 16 } },
  { text: "of the 312 conversion laws are published on the 60th day, the last one allowed (82% in the last six days)." },
], { x: 4.55, y: 4.45, w: 4.95, h: 0.65, fontSize: 12 });
s.addNotes(
`[MARIO - 0:50] The navetta is famous but rare: 84% of the laws pass each chamber once, so the second chamber approves the text unchanged. It changes little, but it is not always fast: almost five months for ordinary government bills.
Decree-laws show the opposite: almost half of the conversion laws are published exactly on the 60th day, and 82% in the last six days. With a week left, the second chamber cannot amend without risking the lapse of the decree. Deadlines, not the procedure, set the pace.`);

// ============================================================ 9. prediction (Mario)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Performance and outcomes (Mario)" });
s.addText("The outcome is predictable at the first referral", { placeholder: "title" });
speaker(s, "Mario");
s.addImage({ path: IMG + "tree.png", x: 0.5, y: 1.15, w: 6.0, h: 6.0 / 1.923, altText: "Decision tree of depth 3 on the enactment outcome" });
text(s, "Decision tree (depth 3) on 8,190 Chamber-first bills, XVII-XVIII", { x: 0.5, y: 4.35, w: 6.0, h: 0.25, fontSize: 10, color: C.accent6 });
stat(s, 6.85, 1.2, 2.65, "74.2% vs 1.3%", "enacted: government vs other bills, the first split of the tree", C.accent1, 24);
stat(s, 6.85, 2.5, 2.65, "0.92", "ROC AUC of a logistic regression (cross-validation); 0.95 trained on XVII, tested on XVIII", C.text2);
box(s, 6.85, 3.95, 2.65, 0.95, { fill: C.background2 });
text(s, "No committee feature: in the data it is known almost only for examined bills, so it would leak the future.", { x: 7.0, y: 4.03, w: 2.4, h: 0.8, fontSize: 11, color: C.text1 });
s.addNotes(
`[MARIO - 0:45] Can we predict which bills become law? A decision tree on what is known at the first referral splits first on the initiative: 74% of government bills pass, against 1.3% of the others. Timing comes next: bills presented late in the legislature succeed less. A logistic regression reaches an AUC of 0.92, and 0.95 from one legislature to the next. We removed the committee as a feature, because in the data it is known almost only for examined bills.`);

// ============================================================ 10. conclusions (Mario)
pres.addSection({ title: "Conclusions" });
s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: "Conclusions" });
s.addText("What we learned", { placeholder: "title" });
const take = [
  ["The procedure is followed", "95.5% of the closed cases fit the Constitution; most deviations come from the case notion."],
  ["Selection happens before any vote", "Committees examine almost all government bills and a quarter of parliamentary ones."],
  ["Deadlines set the pace", "One chamber writes, the other approves; decree-laws use their 60 days to the last."],
];
take.forEach((t, i) => {
  const x = 0.5 + i * 3.05;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.25, w: 2.85, h: 2.2, rectRadius: 0.08, fill: { color: "22325A" }, line: { type: "none" } });
  s.addText(String(i + 1), { x: x + 0.2, y: 1.42, w: 0.42, h: 0.42, shape: pres.shapes.OVAL, fill: { color: [C.accent3, C.accent1, C.accent2][i] }, color: C.background1, fontSize: 14, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
  text(s, t[0], { x: x + 0.2, y: 1.98, w: 2.5, h: 0.55, fontSize: 14, bold: true, color: C.background1 });
  text(s, t[1], { x: x + 0.2, y: 2.6, w: 2.5, h: 0.8, fontSize: 11, color: "CADCFC" });
});
text(s, "Lesson on data: the same bill has a different number in every reading. The case notion shaped every result.", { x: 0.5, y: 3.7, w: 9.0, h: 0.55, fontSize: 13, bold: true, color: C.background1 });
text(s, [
  { text: "Future work: ", options: { bold: true, color: C.background1 } },
  { text: "an object-centric log (iters, readings, committees, merged bills) to remove convergence and divergence; votes and amendments; what-if simulation of the decree-law deadline." },
], { x: 0.5, y: 4.35, w: 9.0, h: 0.6, fontSize: 12, color: "CADCFC" });
text(s, "Thank you · questions welcome", { x: 0.5, y: 5.05, w: 9.0, h: 0.3, fontSize: 11, color: "CADCFC", italic: true });
s.addNotes(
`[MARIO - 0:30] To conclude: the procedure is followed, and selection happens before any vote, in the committees, while deadlines set the pace. Our main lesson is about data: the case notion shaped every result. Next, an object-centric log would handle merged bills naturally. Thank you, we are happy to take questions.`);

(async () => {
  await pres.writeFile({ fileName: __dirname + "/PODS_presentation.pptx" });
  await applyTheme(__dirname + "/PODS_presentation.pptx", THEME);
  console.log("written");
})();
