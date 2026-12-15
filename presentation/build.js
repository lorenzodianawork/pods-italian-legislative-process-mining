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
// deliberating seat (art. 72(3)): in every reading the committee can approve without a floor vote
[yA, yB].forEach((y) => {
  const xr = bxs[1] + bw / 2;
  seg(xr, y, xr, y - 0.07, C.accent6, "dash"); seg(xr, y - 0.07, xdc, y - 0.07, C.accent6, "dash");
  seg(xdc, y - 0.07, xdc, y + 0.09, C.accent6, "dash", true);
});
text(s, "deliberating seat: the committee approves, no floor vote", { x: 2.55, y: 2.25, w: 3.6, h: 0.18, fontSize: 8, color: C.accent6, italic: true });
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
`[LORENZO - 0:50] In Italy a law needs the same text approved by both chambers. A bill is presented in one chamber, examined by a committee and voted by the floor, then it moves to the other chamber. In any reading the committee can also approve the bill directly, without the floor: this is the deliberating seat, not allowed for constitutional, electoral, budget and a few other bills. If the second chamber changes the text, it goes back: this is the navetta. Then the law is promulgated and published. A bill can also end in any reading, for example withdrawn or lapsed. The Government can also adopt decree-laws, which must be converted within 60 days.
Official reports count laws stage by stage, but nobody follows a bill end to end, failed bills included. So we asked six questions, from what the real process looks like to how the 60-day deadline is used.`);

// ============================================================ 3. two sources (Lorenzo)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Domain, data and method (Lorenzo)" });
s.addText("Two open-data sources, two shapes of data", { placeholder: "title" });
speaker(s, "Lorenzo");
function chip(sl, t, o) {
  sl.addText(t, Object.assign({ shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.06, fill: { color: C.background1 },
    line: { color: "9AA3AF", width: 1 }, color: C.text1, fontSize: 9, align: "center", valign: "middle", margin: 3, isTextBox: true }, o));
}
// Chamber card
box(s, 0.5, 1.15, 4.45, 3.35, { fill: C.background2 });
text(s, "Chamber of Deputies: 4 RDF dumps", { x: 0.65, y: 1.25, w: 4.2, h: 0.3, fontSize: 13, bold: true, color: C.accent1 });
text(s, "Every fact is a triple: subject - predicate - object", { x: 0.65, y: 1.55, w: 4.2, h: 0.25, fontSize: 10, color: C.accent6 });
s.addText([{ text: "ac17_1542", options: { bold: true, fontSize: 11, breakLine: true } }, { text: "atto (the bill)", options: { fontSize: 9 } }],
  { x: 0.65, y: 1.95, w: 1.05, h: 2.0, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.06, fill: { color: C.accent1 }, color: C.background1, align: "center", valign: "middle", margin: 2, isTextBox: true });
const recs = [
  ["rif_statoIter", "statoIter · si17_49572", "\"Assegnato\" · 2013-09-05"],
  ["rif_assegnazione", "assegnazione · a17_22884", "I Committee (Constit. Affairs)"],
  ["rif_trasmissione", "trasmissione · tr17_1729", "sent to the Senate · 2013-12-27"],
];
recs.forEach((r, i) => {
  const y = 1.95 + i * 0.73;
  chip(s, [{ text: r[1], options: { bold: true, breakLine: true } }, { text: r[2] }], { x: 2.6, y, w: 2.2, h: 0.55 });
  arrow(s, 1.7, y + 0.275, 2.6, y + 0.275, C.accent1);
  text(s, r[0], { x: 1.72, y: y + 0.05, w: 0.9, h: 0.18, fontSize: 7.5, color: C.accent6, align: "center" });
});
text(s, "The bill points to its records by id and we follow the links, like a join on keys. One record per state: the full history.",
  { x: 0.65, y: 4.02, w: 4.2, h: 0.42, fontSize: 10 });
// Senate card
box(s, 5.1, 1.15, 4.4, 3.35, { fill: C.background2 });
text(s, "Senate: SPARQL endpoint", { x: 5.25, y: 1.25, w: 4.1, h: 0.3, fontSize: 13, bold: true, color: C.accent2 });
text(s, "One row per reading, only its latest state", { x: 5.25, y: 1.55, w: 4.1, h: 0.25, fontSize: 10, color: C.accent6 });
const hd = { bold: true, color: C.background1, fill: { color: C.accent2 }, fontSize: 8 };
const idc = { fill: { color: "EAF1FA" }, bold: true, color: C.accent1 };
s.addTable([
  [{ text: "idDdl", options: hd }, { text: "fase", options: hd }, { text: "presentatoTrasmesso\ndataPresentazione", options: hd }, { text: "statoDdl\ndataStatoDdl", options: hd }],
  [{ text: "38775", options: idc }, "C.1542", "presentato\n2013-08-20", "approvato\n2013-12-21"],
  [{ text: "38775", options: idc }, "S.1212", "trasmesso\n2013-12-27", "appr. con modificaz\n2014-03-26"],
  [{ text: "38775", options: idc }, "C.1542-B", "trasmesso\n2014-03-27", "appr. definit. Legge\n2014-04-03"],
], { x: 5.25, y: 1.95, w: 4.1, colW: [0.6, 0.75, 1.25, 1.5], fontSize: 9, fontFace: "Arial", color: C.text1,
  fill: { color: C.background1 }, border: { type: "solid", pt: 0.5, color: "D1D5DB" }, margin: 0.04, valign: "middle", rowH: 0.42 });
text(s, "At most 10,000 rows per query, cut without warning: we downloaded month by month and checked the counts.",
  { x: 5.25, y: 4.02, w: 4.1, h: 0.42, fontSize: 10 });
// takeaway
box(s, 0.5, 4.65, 9.0, 0.5, { fill: "EAF1FA" });
text(s, [
  { text: "Different detail: ", options: { bold: true, color: C.text2 } },
  { text: "in our example a Chamber reading has 6 events, the Senate reading only 3." },
], { x: 0.7, y: 4.75, w: 8.6, h: 0.3, fontSize: 12, valign: "middle" });
s.addNotes(
`[LORENZO - 0:50] Our data come from two open sources, and they have two very different shapes.
The Chamber publishes RDF dumps: every fact is a triple. The bill, here C.1542, points to its records by id: each state of the procedure with its date, each committee assignment, each transmission. We follow these links, like a join on keys, and we get the full history of the bill.
The Senate has a SPARQL endpoint that gives one row per reading, with only its latest state. These are the three rows of our example law. The endpoint cuts results at 10,000 rows without warning, so we downloaded month by month and checked the counts.
So the detail is different: a Chamber reading has six events, the Senate reading only three. Note the first column, idDdl: it is the same in all three rows, and it is the key of our case notion.`);

// ============================================================ 4. case notion (Lorenzo)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Domain, data and method (Lorenzo)" });
s.addText("The key choice: what is a case?", { placeholder: "title" });
speaker(s, "Lorenzo");
text(s, "Law 56/2014 (the Delrio law): the same text changes number at every passage", { x: 0.5, y: 1.1, w: 9, h: 0.3, fontSize: 13, bold: true, color: C.text2 });
const ex = [["C.1542", "Chamber", "123 days", C.accent1], ["S.1212", "Senate · amended", "89 days", C.accent2], ["C.1542-B", "Chamber", "7 days", C.accent1]];
ex.forEach((e, i) => {
  const x = 0.5 + i * 2.0;
  s.addText([{ text: e[0], options: { bold: true, fontSize: 14, breakLine: true } }, { text: e[1], options: { fontSize: 9, breakLine: true } }, { text: e[2], options: { fontSize: 9 } }],
    { x, y: 1.5, w: 1.6, h: 0.8, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, fill: { color: e[3] }, color: C.background1, align: "center", valign: "middle", margin: 2, isTextBox: true, objectName: "reading" });
  arrow(s, x + 1.6, 1.9, x + 2.0, 1.9);
});
s.addText([{ text: "Law 56/2014", options: { bold: true, fontSize: 13, breakLine: true } }, { text: "Gazette, 7 Apr 2014", options: { fontSize: 9 } }],
  { x: 6.5, y: 1.5, w: 1.6, h: 0.8, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, fill: { color: C.accent3 }, color: C.background1, align: "center", valign: "middle", margin: 2, isTextBox: true });
text(s, "readings: one passage in one chamber", { x: 8.25, y: 1.62, w: 1.3, h: 0.6, fontSize: 9, color: C.accent6, italic: true });
// two options
box(s, 0.5, 2.55, 4.35, 1.05, { fill: "FBECE9" });
text(s, "Option 1: case = bill number", { x: 0.65, y: 2.63, w: 4.1, h: 0.3, fontSize: 13, bold: true, color: C.accent2 });
text(s, "3 separate cases: C.1542 stops at 'sent to the Senate', S.1212 starts from 'received'. No case goes from presentation to law.",
  { x: 0.65, y: 2.95, w: 4.1, h: 0.6, fontSize: 10.5 });
box(s, 5.15, 2.55, 4.35, 1.05, { fill: "EAF1FA" });
text(s, "Our choice: case = iter (Senate idDdl)", { x: 5.3, y: 2.63, w: 4.1, h: 0.3, fontSize: 13, bold: true, color: C.accent1 });
text(s, "All readings of the same text, in both chambers, in one trace: case L17_iter38775, from presentation to Gazette in 230 days.",
  { x: 5.3, y: 2.95, w: 4.1, h: 0.6, fontSize: 10.5 });
// linkage
text(s, "How a Chamber bill joins its iter", { x: 0.5, y: 3.78, w: 6, h: 0.28, fontSize: 12, bold: true, color: C.text2 });
const lk = ["Senate row\nidDdl 38775, fase C.1542", "Key\n(legislature 17, number 1542)", "Chamber bill\nac17_1542", "Its states and assignments\njoin case L17_iter38775"];
lk.forEach((t, i) => {
  const x = 0.5 + i * 2.33;
  chip(s, t, { x, y: 4.12, w: 2.0, h: 0.55, fontSize: 9.5, fill: { color: i === 3 ? "EAF1FA" : C.background1 } });
  if (i < 3) arrow(s, x + 2.0, 4.395, x + 2.33, 4.395);
});
text(s, [
  { text: "11,766 of 11,859 Chamber bills attached (99.2%). ", options: { bold: true, color: C.text2 } },
  { text: "The other 93 have no matching row in the Senate file and are left out. Result: 18,337 cases." },
], { x: 0.5, y: 4.8, w: 9.0, h: 0.3, fontSize: 11 });
s.addNotes(
`[LORENZO - 0:50] The most important modelling choice was the case. A bill changes number every time it moves: the Delrio law was C.1542 in the Chamber, S.1212 in the Senate, where it was amended, and C.1542-B when it came back. Each passage in one chamber is a reading.
If the case were the bill number, this law would be three separate cases, and none of them would go from presentation to law. So our case is the iter: the Senate gives all readings of the same text the same id, idDdl, and we use it as the case id.
The Senate file also lists the Chamber readings, so we attach each Chamber bill through the legislature and the number: C.1542 becomes the Chamber bill ac17_1542, and all its events join the case. This works for 99% of the Chamber bills; the 93 without a match are left out. The result is 18,337 cases.`);

// ============================================================ 5. cleaning (Lorenzo)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Domain, data and method (Lorenzo)" });
s.addText("Cleaning the log, step by step", { placeholder: "title" });
speaker(s, "Lorenzo");
const th = { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 9.5 };
const tot = { bold: true, fill: { color: "EAF1FA" }, color: C.text2 };
const num = (t, o) => ({ text: t, options: Object.assign({ align: "right" }, o || {}) });
s.addTable([
  [{ text: "Step", options: th }, { text: "Law 56/2014", options: Object.assign({ align: "right" }, th) }, { text: "Whole log", options: Object.assign({ align: "right" }, th) }],
  ["Raw events from the two sources", num("31"), num("110,414")],
  ["1. Merged bills: final approval borrowed from another iter", num("0"), num("-386")],
  ["2. 'Law' status replaced by promulgation + Gazette dates", num("-1 +2"), num("-1,390 +2,046")],
  ["3. Exact duplicates (two 'approved' states on 21 Dec 2013)", num("-1"), num("-12,898")],
  ["4. Same referral twice (state + assignment record): keep the one naming the committee", num("-2"), num("-7,601")],
  [{ text: "Clean log", options: tot }, num("29", tot), num("90,185", tot)],
  ["5. Consultative opinions to a side log (12 on 3 Jan 2014)", num("-12"), num("-34,328")],
  [{ text: "Main log", options: tot }, num("17", tot), num("55,857", tot)],
], { x: 0.5, y: 1.15, w: 5.6, colW: [3.5, 0.95, 1.15], fontSize: 9.5, fontFace: "Arial", color: C.text1,
  fill: { color: C.background1 }, border: { type: "solid", pt: 0.5, color: "D1D5DB" }, margin: 0.05, valign: "middle", rowH: 0.33 });
text(s, [
  { text: "Same day, which first? ", options: { bold: true, color: C.text2 } },
  { text: "Dates are days: 64% of the laws have ties. We order by reading, then by stage (presentation < referral < examination < report < floor < approval).", options: { breakLine: true } },
  { text: "XIX still running: ", options: { bold: true, color: C.text2 } },
  { text: "3,986 open bills are left out of times and outcomes." },
], { x: 0.5, y: 4.38, w: 5.6, h: 0.85, fontSize: 10, paraSpaceAfter: 3 });
// the 17 events
text(s, "The 17 events of Law 56/2014", { x: 6.4, y: 1.15, w: 3.1, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
const blocks = [
  ["Chamber · reading 1 · 6 events", "presented, referral, examination, report, floor, approved", C.accent1],
  ["Senate · reading 2 · 3 events", "received, referral, approved with amendments", C.accent2],
  ["Chamber · reading 3 · 6 events", "received, referral, examination, report, floor, final approval", C.accent1],
  ["Law · 2 events", "promulgated, published in the Gazette (7 Apr 2014)", C.accent3],
];
blocks.forEach((b, i) => {
  const y = 1.52 + i * 0.92;
  s.addText([{ text: b[0], options: { bold: true, fontSize: 10.5, breakLine: true } }, { text: b[1], options: { fontSize: 9.5 } }],
    { x: 6.4, y, w: 3.1, h: 0.8, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.06, fill: { color: b[2] }, color: C.background1, align: "left", valign: "middle", margin: 6, isTextBox: true });
});
s.addNotes(
`[LORENZO - 0:55] Then the cleaning. On the left you see each step on our example law and on the whole log.
We start from 31 raw events for this law, 110,000 in total. When bills are merged into one text, the Chamber writes the final approval on all of them: we keep it only on the bill that carried the text. The Chamber's "law" status is replaced by the real promulgation and Gazette dates. Then duplicates: the Chamber recorded two approval states on the same day, and the same referral twice, as a state and as an assignment record; we keep the one that names the committee.
This gives 29 events. The Senate also asked twelve committees for an opinion on the same day: these go to a side log, so the main log has 17 events for this law, and about 56,000 in total.
Two more points: dates are days, so we order same-day events by reading and stage; and the XIX legislature is still running, so its open bills are left out of times and outcomes.`);

// ============================================================ 6. bridge to the analyses (Lorenzo)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Domain, data and method (Lorenzo)" });
s.addText("One log, six questions", { placeholder: "title" });
speaker(s, "Lorenzo");
stat(s, 0.5, 1.05, 2.1, "18,337", "cases (iters), legislatures XVII-XIX, 2013-2026", C.text2);
stat(s, 2.75, 1.05, 2.1, "55,857", "events in the main log, 35 activities (46 Italian status labels translated and grouped)", C.text2);
stat(s, 5.0, 1.05, 2.1, "94%", "of the cases never became law: we keep them", C.accent2);
stat(s, 7.25, 1.05, 2.25, "316 vs 315", "laws in the XVIII vs the official report", C.accent3, 28);
function rqCard(x, col, who, items) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 2.75, w: 4.4, h: 1.6, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: col, width: 1.5 } });
  s.addText(who, { x: x + 0.15, y: 2.88, w: 4.1, h: 0.32, fontSize: 13, bold: true, color: col, margin: 0, isTextBox: true });
  text(s, items.map((it, i) => ({ text: it, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x: x + 0.15, y: 3.28, w: 4.1, h: 1.35, fontSize: 11, paraSpaceAfter: 3 });
}
rqCard(0.5, C.accent3, "Sarah: discovery and conformance", [
  "RQ1 What does the real process look like? (Alpha, Heuristics, Inductive Miner)",
  "RQ2 Is the Constitution followed? (de jure model, alignments, 9 rules)",
]);
rqCard(5.1, C.accent2, "Mario: performance and prediction", [
  "RQ3 Where is time lost?",
  "RQ4 How does the shuttle work?",
  "RQ5 How is the 60-day deadline of decree-laws used?",
  "RQ6 Which bills become law? (decision tree)",
]);
text(s, "All in Python (PM4Py, scikit-learn): one script rebuilds the log and every result from the raw data.", { x: 0.5, y: 4.6, w: 9.0, h: 0.3, fontSize: 10, color: C.accent6, italic: true });
s.addNotes(
`[LORENZO - 0:25] In numbers: 18,337 cases and about 56,000 events in English, with 35 activities. 94% of the cases never became law, and we keep them, because failure is part of the process. As a check, we count 316 laws in the XVIII legislature, against 315 in the official report.
On this log we answer six questions. Sarah will show what the real process looks like and whether it follows the Constitution; Mario will look at time, the shuttle, the decree-law deadline and which bills become law. Everything is scripted in Python and reruns from the raw data. Sarah, over to you.`);

// ============================================================ 7. discovery (Sarah)
pres.addSection({ title: "Discovery and conformance (Sarah)" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Discovery and conformance (Sarah)" });
s.addText("The real process: 1,069 laws, 113 variants", { placeholder: "title" });
speaker(s, "Sarah");
s.addImage({ path: IMG + "dfg-1.png", x: 0.75, y: 1.15, w: 3.85 * 0.917, h: 3.85, altText: "Directly-follows graph of the enacted laws" });
text(s, "Process map of the laws (arcs ≥ 3% of the laws)", { x: 0.5, y: 5.08, w: 4.0, h: 0.25, fontSize: 9, color: C.accent6 });
const miners = [
  ["Alpha", "unsound", "Fails already with the 5 most frequent variants: too much variability", C.accent4],
  ["Inductive Miner", "fitness 1.00 · precision 0.19", "Fits every law by construction, but allows many implausible orders", C.accent1],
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

// ============================================================ 8. conformance (Sarah)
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

// ============================================================ 9. bottleneck (Mario)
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
`[MARIO - 0:50] On the left, the median waits across Chamber readings. An enacted law waits six days for its referral (pooling first and later readings; 20 days on first readings alone) and two weeks before examination. A bill that does not become law waits months at every step, and 73% of referred readings are never examined. The bottleneck is the committee agenda, not the procedure — and we see the same committee filtering in the Senate data too.
On the right, who gets through: almost every bill is referred, then the curves split. In the end 74% of government bills become law, against 1.3% of parliamentary bills.`);

// ============================================================ 10. shuttle + decree-laws (Mario)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Performance and outcomes (Mario)" });
s.addText("Rare shuttles, decree-laws on the last day", { placeholder: "title" });
speaker(s, "Mario");
stat(s, 0.5, 1.15, 3.6, "84.2%", "of the laws pass each chamber only once: the second chamber approves the text unchanged", C.accent1);
box(s, 0.5, 2.6, 3.6, 2.5, { fill: C.background2 });
text(s, "Median days per reading (XVII-XVIII)", { x: 0.7, y: 2.72, w: 3.2, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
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
  { text: "of the 312 conversion laws (XVII-XIX) are published on the 60th day, the last one allowed (82% in the last six days)." },
], { x: 4.55, y: 4.45, w: 4.95, h: 0.65, fontSize: 12 });
s.addNotes(
`[MARIO - 0:50] The navetta is famous but rare: across XVII–XVIII, 84% of the laws pass each chamber once, so the second chamber approves the text unchanged. It changes little, but it is not always fast: almost five months for ordinary government bills.
Decree-laws — measured across all three legislatures (XVII–XIX) since they close in 60 days — show the opposite: almost half of the 312 conversions are published on the 60th day, and 82% in the last six days. The second chamber takes 11 days in XVII–XVIII, dropping to 8 days across all three legislatures — barely a week left, so it cannot amend without risking the lapse of the decree. Deadlines, not the procedure, set the pace.`);

// ============================================================ 11. prediction (Mario)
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
`[MARIO - 0:45] Can we predict which bills become law? A decision tree on early information at the first referral splits first on the initiative: 74% of government bills pass, against 1.3% of the others. Timing comes next: bills presented late in the legislature succeed less; among earlier government bills, longer titles (>20 words) act as a proxy for decree-law conversions and treaty ratifications. A logistic regression reaches an AUC of 0.92, and 0.95 from XVII to XVIII (the evaluated tree uses depth 4; depth 3 is shown for readability). We removed the committee because it leaks examination, and note that encoding never-referred bills with 999 requires a fixed time window in real-time use.`);

// ============================================================ 12. conclusions (Mario)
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
text(s, "Lesson on data: the same bill has a different number in every reading. The case notion shaped every result.", { x: 0.5, y: 3.55, w: 9.0, h: 0.49, fontSize: 13, bold: true, color: C.background1 });
text(s, [
  { text: "Vs. state of the art: ", options: { bold: true, color: C.background1 } },
  { text: "unlike ProLiFIC (laws only) and German state studies, we keep 94% failed bills, check constitutional rules, and quantify bicameral and 60-day dynamics.", options: { breakLine: true } },
  { text: "Future work: ", options: { bold: true, color: C.background1 } },
  { text: "extend our OCEL 2.0 prototype with merged bills for object-centric discovery/conformance; add votes & amendments; what-if simulation of the 60-day deadline." },
], { x: 0.5, y: 4.08, w: 9.0, h: 1.07, fontSize: 11.5, color: "CADCFC" });
text(s, "Thank you · questions welcome", { x: 0.5, y: 5.2, w: 9.0, h: 0.3, fontSize: 11, color: "CADCFC", italic: true });
s.addNotes(
`[MARIO - 0:30] To conclude: the procedure is followed, selection happens before any vote in the committees, and deadlines set the pace. Compared with ProLiFIC (laws only) and German state-parliament studies, we keep the 94% failed bills, check constitutional rules, and quantify bicameral and 60-day dynamics. Beyond analysis, the pipeline can monitor the ongoing XIX legislature and highlights three open-data fixes for Parliament. Our main lesson is about data: the case notion shaped every result. Next, extending our OCEL 2.0 prototype with merged bills will handle convergence and divergence naturally. Thank you, we are happy to take questions.`);

(async () => {
  await pres.writeFile({ fileName: __dirname + "/PODS_presentation.pptx" });
  await applyTheme(__dirname + "/PODS_presentation.pptx", THEME);
  console.log("written");
})();
