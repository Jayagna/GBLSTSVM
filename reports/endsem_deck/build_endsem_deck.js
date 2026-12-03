// End-semester (final) presentation of the CS F266 project: RF- and NAF-GBLSTSVM.
// Follows the 40-page report and the poster. Native charts read deck_data.json (export_data.py).
// Build:  PPTX_SKILL_DIR=<pptx skill dir> NODE_PATH=<dir with pptxgenjs> node build_endsem_deck.js [out.pptx]
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const SKILL = process.env.PPTX_SKILL_DIR || "";
const OUT = process.argv[2] || path.join(__dirname, "GBLSTSVM_Endsem_Presentation.pptx");
const FIG = (f) => path.join(__dirname, "figs", f);
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "deck_data.json"), "utf8"));

const THEME = {
  name: "Granular Teal", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A30", lt1: "FFFFFF", dk2: "0E3B43", lt2: "EEF5F4",
    accent1: "00897B", accent2: "C8435A", accent3: "3A6EA5", accent4: "E08E2B",
    accent5: "5B6770", accent6: "8C979D", hlink: "00897B", folHlink: "0E3B43",
  },
};
const HEX = THEME.colors;
const PURPLE = "7B4FA0";
const GRID = "D9DEE1";
const MCOL = { SVM: "7A7A7A", TSVM: "A47551", GBSVM: "B9B23A", LSTSVM: "3A6EA5", GBLSTSVM: "C8435A",
  "LS-GBLSTSVM": "E08E2B", "T7-agree": PURPLE, "LS-keep+gapvote": "00897B" };
const NAME = { "T7-agree": "NAF-GBLSTSVM (ours)", "LS-keep+gapvote": "RF-GBLSTSVM (ours)" };

// ------------------------------------------------------------------ text helpers
function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
// "g_{ij} = ‖c_{i}‖^{2}" -> runs with sub/superscripts
function runs(str, opts = {}) {
  const out = [];
  const re = /([_^])\{([^}]*)\}/g;
  let last = 0, m;
  while ((m = re.exec(str)) !== null) {
    if (m.index > last) out.push({ text: str.slice(last, m.index), options: { ...opts } });
    out.push({ text: m[2], options: { ...opts, [m[1] === "_" ? "subscript" : "superscript"]: true } });
    last = re.lastIndex;
  }
  if (last < str.length) out.push({ text: str.slice(last), options: { ...opts } });
  return out;
}
// paragraphs; an item is a string or {t, b (bold), c (colour), bullet, f (font), s (size)}
function paras(items, base = {}) {
  const out = [];
  items.forEach((it, i) => {
    const o = typeof it === "string" ? { t: it } : it;
    const opts = { ...base };
    if (o.b) opts.bold = true;
    if (o.c) opts.color = o.c;
    if (o.f) opts.fontFace = o.f;
    if (o.s) opts.fontSize = o.s;
    if (o.i) opts.italic = true;
    const r = runs(o.t, opts);
    if (o.bullet !== false && base.bullets) r[0].options.bullet = { indent: 16 };
    r[0].options.paraSpaceAfter = base.gap ?? 6;
    if (i < items.length - 1) r[r.length - 1].options.breakLine = true;
    out.push(...r);
  });
  return out;
}
// pptxgenjs writes one <a:pPr> per run; keep only the first of each paragraph
async function fixParagraphProps(file) {
  const JSZip = require("jszip");
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let xml = await zip.file(name).async("string");
    xml = xml.replace(/<a:p>([\s\S]*?)<\/a:p>/g, (all, inner) => {
      let seen = false;
      const fixed = inner.replace(/<a:pPr\b[^>]*\/>|<a:pPr\b[^>]*>[\s\S]*?<\/a:pPr>/g, (pp, off) => {
        if (!seen && off === 0) { seen = true; return pp; }
        return "";
      });
      return "<a:p>" + fixed + "</a:p>";
    });
    zip.file(name, xml);
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Keep every granular ball, weight it by its neighbours: end-semester presentation";
  pres.author = "Jayagna Patel";
  pres.subject = "CS F266 Study Oriented Project";
  const C = pres.SchemeColor;
  const W = 13.333, M = 0.6, CW = W - 2 * M;
  const TOP = 1.55, BOT = 6.85;

  // ---------------------------------------------------------------- layouts
  pres.defineSlideMaster({
    title: "TITLE",
    background: { color: HEX.dk2 },
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: M, y: 0.7, w: 9.6, h: 0.4, fontSize: 14, bold: true,
        color: C.accent1, margin: 0, valign: "top" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: M, y: 1.3, w: 9.6, h: 2.2, fontSize: 44, bold: true,
        color: C.background1, margin: 0, valign: "top" }, text: "" } },
      { placeholder: { options: { name: "subtitle", type: "body", x: M, y: 3.6, w: 9.6, h: 1.0, fontSize: 22,
        color: C.background2, margin: 0, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: "FFFFFF" },
    margin: [0.5, 0.6, 0.6, 0.6],
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: M, y: 0.32, w: CW, h: 0.32, fontSize: 12, bold: true,
        color: C.accent1, margin: 0, valign: "top", charSpacing: 1 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: M, y: 0.62, w: CW, h: 0.75, fontSize: 30, bold: true,
        color: C.text2, margin: 0, valign: "top" }, text: "" } },
      { text: { text: "Jayagna Patel  ·  Fuzzy granular-ball LSTSVMs  ·  CS F266 end-semester presentation",
        options: { x: M, y: 7.05, w: 9, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
    ],
    slideNumber: { x: 12.2, y: 7.05, w: 0.55, h: 0.3, fontSize: 10, color: HEX.accent6, align: "right" },
  });

  let section = "";
  function content(kicker, title, sec) {
    if (sec && sec !== section) { pres.addSection({ title: sec }); section = sec; }
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
    s.addText(kicker.toUpperCase(), { placeholder: "kicker" });
    s.addText(title, { placeholder: "title" });
    return s;
  }
  function card(s, x, y, w, h, name, fill = HEX.lt2) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill }, objectName: name });
  }
  function text(s, items, x, y, w, h, base = {}, name) {
    s.addText(paras(items, { fontSize: 15, color: C.text1, ...base }), { x, y, w, h, valign: "top", margin: 0, isTextBox: true,
      fontSize: base.fontSize || 15, objectName: name });
  }
  function heading(s, t, x, y, w, color = C.text2, size = 17) {
    s.addText(t, { x, y, w, h: 0.4, fontSize: size, bold: true, color, margin: 0, valign: "top", isTextBox: true });
  }
  function image(s, file, x, y, w, alt) {
    const { w: pw, h: ph } = pngSize(FIG(file));
    const h = w * ph / pw;
    s.addImage({ path: FIG(file), x, y, w, h, altText: alt, objectName: file.replace(".png", "") });
    return y + h;
  }
  function numCircle(s, n, x, y, d = 0.5, fill = HEX.accent1) {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
    s.addText(String(n), { x, y, w: d, h: d, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
  }
  const chartText = { catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent5, catAxisLabelFontSize: 13, valAxisLabelFontSize: 12,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", legendFontSize: 13, legendColor: HEX.dk1,
    dataLabelFontFace: "+mn-lt", dataLabelFontSize: 11, dataLabelColor: HEX.dk1, valAxisTitleFontFace: "+mn-lt",
    valAxisTitleFontSize: 12, valAxisTitleColor: HEX.accent5, catAxisTitleFontFace: "+mn-lt", catAxisTitleFontSize: 12,
    catAxisTitleColor: HEX.accent5, valGridLine: { color: GRID, size: 0.5 }, catGridLine: { style: "none" } };
  const formulaBase = { fontFace: "Cambria", fontSize: 16, color: C.text2 };
  const NOISE_CAT = ["10% noise", "20% noise", "30% noise"];

  // ================================================================ 1 title
  pres.addSection({ title: "Introduction" }); section = "Introduction";
  {
    const s = pres.addSlide({ masterName: "TITLE", sectionTitle: section });
    s.addText("CS F266 STUDY ORIENTED PROJECT  ·  END-SEMESTER PRESENTATION", { placeholder: "kicker" });
    s.addText("Keep every granular ball, weight it by its neighbours", { placeholder: "title" });
    s.addText("Two fuzzy GBLSTSVMs robust to label noise: NAF-GBLSTSVM and RF-GBLSTSVM", { placeholder: "subtitle" });
    s.addText(paras([
      { t: "Jayagna Patel (2023B4A71031P)", b: true },
      "Supervisor: Dr. Bharat Richhariya, Assistant Professor",
      "Department of Computer Science and Information Systems, BITS Pilani",
      "December 2026",
    ], { fontSize: 16, color: C.background1, gap: 4 }), { x: M, y: 5.0, w: 9.6, h: 1.8, margin: 0, valign: "top", isTextBox: true });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.55, y: 0.8, w: 2.2, h: 2.2, rectRadius: 0.1, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" }, objectName: "logo-frame" });
    s.addImage({ path: FIG("bits_logo.png"), x: 10.7, y: 0.95, w: 1.9, h: 1.9 * 510 / 528, altText: "BITS Pilani logo", objectName: "bits-logo" });
    s.addNotes("Introduce yourself and the supervisor. One sentence: this project looks at GBLSTSVM, a least squares twin SVM trained on granular balls, and asks whether a fuzzy weight can replace its step of deleting single-point balls. The answer is two new models, NAF- and RF-GBLSTSVM.");
  }

  // ================================================================ 2 overview
  {
    const s = content("Overview", "The project in one slide", "Introduction");
    text(s, [{ t: "Goal: find a fuzzy membership function that is new for GBLSTSVM and improves it, and write it up as a research paper.", b: false }],
      M, TOP, CW, 0.5, { fontSize: 16 });
    const stats = [
      ["52%", C.accent2, "of the correct training points are deleted by GBLSTSVM at 20% label noise, along with 85% of the wrong ones"],
      ["0.88", C.accent1, "AUC of our neighbour weights for spotting wrong labels; weights computed from the ball alone reach 0.65"],
      ["Top 2", C.accent1, "RF-GBLSTSVM 1st and NAF-GBLSTSVM 2nd in average rank among 8 models with published-style tuning"],
      ["+2.7", C.accent1, "accuracy points of RF over LS-GBLSTSVM at 20% noise with honest 5-fold cross-validation"],
    ];
    const SW = (CW - 3 * 0.3) / 4;
    stats.forEach(([n, col, lab], i) => {
      const x = M + i * (SW + 0.3);
      card(s, x, 2.3, SW, 3.0, `stat-${i}`);
      s.addText(n, { x: x + 0.25, y: 2.5, w: SW - 0.5, h: 0.95, fontSize: 44, bold: true, color: col, margin: 0, valign: "middle", isTextBox: true });
      s.addText(lab, { x: x + 0.25, y: 3.55, w: SW - 0.5, h: 1.6, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true });
    });
    text(s, [
      { t: "Two proposed models: NAF-GBLSTSVM (neighbour count) and RF-GBLSTSVM (radius-aware vote). Both keep every ball and are still trained by two small linear systems.", bullet: true },
      { t: "Deliverables: two paper drafts, a 40-page report, a poster, and all code and results on GitHub.", bullet: true },
    ], M, 5.6, CW, 1.2, { bullets: true });
    s.addNotes("The four numbers are the story. 52%: the deletion step of GBLSTSVM throws away half of the correct points under 20% noise. 0.88: weights that look at neighbouring balls spot wrong labels, weights that look only at the ball do not. 1st and 2nd: with the tuning protocol of the granular-ball papers our two models are the top two of eight. +2.7: with honest cross-validation RF-GBLSTSVM still beats the strongest baseline at 20% noise.");
  }

  // ================================================================ 3 background: label noise + LSTSVM
  {
    const s = content("Background", "Label noise hurts least squares classifiers", "Background");
    text(s, [
      "Real data has wrong labels: 5–20% label noise is common (a misread scan, a wrong click).",
      "LSTSVM fits two non-parallel planes, each close to one class and at distance at least 1 from the other.",
      "Each plane is one small (d+1)×(d+1) linear system, so it trains in about a second even on a million points.",
      "Its squared error lets one far-away wrong label pull the plane hard.",
      "Granular balls summarise nearby points, so a few wrong labels inside a big ball are outvoted.",
    ], M, TOP + 0.1, 6.0, 5.0, { bullets: true, gap: 10 });
    const fx = 7.0, fw = W - M - fx;
    card(s, fx, TOP, fw, 5.1, "lstsvm-card");
    heading(s, "LSTSVM, plane 1 (Kumar and Gopal, 2009)", fx + 0.3, TOP + 0.2, fw - 0.6);
    text(s, [
      "min ½‖Aw_{1} + eb_{1}‖^{2} + (c_{1}/2)‖ξ‖^{2}",
      "s.t.  −(Bw_{1} + eb_{1}) + ξ = e",
      "z_{1} = −(G^{T}G + H^{T}H / c_{1})^{−1} G^{T}e",
    ], fx + 0.3, TOP + 0.75, fw - 0.6, 1.5, { ...formulaBase, gap: 6 });
    text(s, [
      "A, B: points of class +1 / −1 as rows",
      "w_{1}, b_{1}: plane 1, z_{1} = [w_{1}; b_{1}];  H = [A e], G = [B e]",
      "ξ: errors of the class −1 points;  e: vector of ones",
      "c_{1}: penalty on the errors (large = fit harder)",
      "Prediction: the class of the nearer plane, |w_{l}^{T}x + b_{l}| / ‖w_{l}‖",
    ], fx + 0.3, TOP + 2.45, fw - 0.6, 2.5, { fontSize: 14, gap: 5 });
    s.addNotes("Label noise is the setting of the whole project. LSTSVM is fast because each plane is a closed-form solution, but the squared error makes it sensitive to far-away wrong labels. Granular balls are the idea GBLSTSVM uses to make it robust.");
  }

  // ================================================================ 4 baselines table
  {
    const s = content("Background", "The six models we compare against", "Background");
    const hdr = ["Model", "Trains on", "What it solves", "Settings tuned"].map((t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } }));
    const rows = [
      ["SVM (Cortes, Vapnik 1995)", "points", "one widest-margin plane; a QP of size n", "C, class weight"],
      ["TSVM (Jayadeva et al. 2007)", "points", "two non-parallel planes; two QPs of class size", "C_{1}, C_{2}, class weight"],
      ["GBSVM (Xia et al. 2022)", "granular balls", "SVM where the whole ball clears the margin (cone programme)", "C, clusters per split, class weight"],
      ["LSTSVM (Kumar, Gopal 2009)", "points", "two planes, each one linear system", "c_{1}, c_{2}, class weight"],
      ["GBLSTSVM (Tanveer et al. 2026)", "balls; single-point balls deleted", "LSTSVM on ball centres; other-class balls clear by 1 + radius", "c_{1}, c_{2}, clusters per split, class weight"],
      ["LS-GBLSTSVM (same paper)", "balls; single-point balls deleted", "GBLSTSVM + regulariser (c_{3}/2)(‖w‖^{2} + b^{2})", "c_{1} = c_{2}, c_{3} = c_{4}, clusters, class weight"],
    ].map((r) => r.map((t, i) => ({ text: runs(t), options: { bold: i === 0, color: HEX.dk1 } })));
    s.addTable([hdr, ...rows], { x: M, y: TOP, w: CW, colW: [3.1, 2.4, 3.9, 2.733], fontSize: 13, fontFace: "Calibri",
      border: { type: "solid", pt: 0.75, color: GRID }, margin: [0.06, 0.1, 0.06, 0.1], valign: "middle", rowH: 0.62, objectName: "baselines-table" });
    text(s, [{ t: "The GBLSTSVM paper compares exactly these six models. We re-implemented all of them in Python and ran them on the same splits and the same flipped labels.", c: C.accent5 }],
      M, 6.1, CW, 0.6, { fontSize: 14 });
    s.addNotes("These are the baselines of the GBLSTSVM paper. Point models: SVM, TSVM, LSTSVM. Ball models: GBSVM, GBLSTSVM and LS-GBLSTSVM. The last column is what the professor may ask: each model's settings. All were tuned on the same grids.");
  }

  // ================================================================ 5 granular balls + GBLSTSVM
  {
    const s = content("Background", "Granular balls and GBLSTSVM", "Background");
    text(s, [
      "Ball j: centre c_{j} (mean of its points), radius r_{j} (mean distance to the centre), label y_{j} (majority), size n_{j}.",
      "Purity = share of the majority label. An impure ball is split by k-means into 2–6 parts until purity ≥ 0.985 or one point is left.",
    ], M, TOP, 6.3, 1.9, { bullets: true, gap: 8 });
    card(s, M, 3.45, 6.3, 1.75, "gblstsvm-card");
    text(s, [
      "min ½‖C^{+}w_{1} + eb_{1}‖^{2} + (c_{1}/2)‖ξ‖^{2}",
      "s.t.  −(C^{−}w_{1} + eb_{1}) + ξ = e + R^{−}",
    ], M + 0.3, 3.6, 5.8, 0.9, { ...formulaBase, gap: 4 });
    text(s, ["C^{±}: ball centres of each class; R^{−}: radii. Every other-class ball must clear the plane by 1 + its radius."],
      M + 0.3, 4.45, 5.8, 0.7, { fontSize: 14 });
    text(s, [{ t: "Before training, every ball with a single point is deleted as probable noise.", b: true, c: C.accent2 }],
      M, 5.45, 6.3, 0.8, { fontSize: 16 });
    const bottom = image(s, "balls_toy.png", 7.2, TOP + 0.2, 5.5, "Toy data and the granular balls GBLSTSVM keeps, with deleted single-point balls and the two planes");
    text(s, [{ t: "Toy example: points (left); kept balls, deleted single-point balls (crosses) and the two planes (right).", c: C.accent5 }],
      7.2, bottom + 0.1, 5.5, 0.6, { fontSize: 12 });
    s.addNotes("Explain a ball with four numbers. The split rule uses k-means with 2 to 6 clusters, which is a tuned setting, and purity 0.985, which is fixed. The constraint has e plus R minus: the whole ball must clear the plane. The red sentence is the step this project questions.");
  }

  // ================================================================ 6 literature
  {
    const s = content("Literature", "Fuzzy granular-ball classifiers: what exists and what is new", "Background");
    const hdr = ["Model", "Membership of a ball", "Looks at neighbours?"].map((t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } }));
    const lit = [
      ["GBFSVM (Xia et al. 2024)", "distance of its centre to the class centre", "no"],
      ["GBFTSVM (Lang et al. 2025)", "Pythagorean fuzzy: centre distance + purity", "no"],
      ["RGBIFTSVM (Liu et al. 2026)", "intuitionistic: centre distance + purity", "no"],
      ["SDAP-GBRVFL (Quadir et al. 2026)", "non-membership includes the share of the k nearest balls with another label", "yes: plain count, in an RVFL network"],
      ["G-GBC (Yang et al. 2026)", "purity × Mahalanobis distance from a Gaussian mixture", "no"],
      ["NAF-GBLSTSVM (ours)", "size-weighted share of agreeing labels among the k nearest balls", "yes, inside GBLSTSVM"],
      ["RF-GBLSTSVM (ours)", "size- and gap-weighted vote of the k balls with the smallest surface gap", "yes, radius-aware"],
    ].map((r, ri) => r.map((t, i) => ({ text: t, options: { bold: i === 0 || ri >= 5, color: ri === 5 ? PURPLE : ri === 6 ? HEX.accent1 : HEX.dk1, fill: { color: ri >= 5 ? HEX.lt2 : "FFFFFF" } } })));
    s.addTable([hdr, ...lit], { x: M, y: TOP, w: CW, colW: [3.5, 5.6, 3.033], fontSize: 13, fontFace: "Calibri",
      border: { type: "solid", pt: 0.75, color: GRID }, margin: [0.05, 0.1, 0.05, 0.1], valign: "middle", rowH: 0.5, objectName: "lit-table" });
    text(s, [
      { t: "Not new: a neighbour count on balls (SDAP-GBRVFL); on single points it is the fuzzy k-NN weight (Keller et al. 1985).", bullet: true },
      { t: "New: keeping all balls with a neighbour weight inside GBLSTSVM (NAF); the radius-aware gap vote (RF); the deletion and tuning-protocol analyses.", bullet: true },
    ], M, 5.75, CW, 1.1, { bullets: true, fontSize: 15 });
    s.addNotes("Be precise about novelty. Every published fuzzy ball model scores a ball from the ball itself, except SDAP-GBRVFL, which uses a plain neighbour count in a different network. NAF's novelty is the combination with GBLSTSVM and keeping all balls. RF's radius-aware vote is a new combination of known parts: surface gaps from GBCT clustering and distance-weighted kNN votes.");
  }

  // ================================================================ 7 journey
  {
    const s = content("Research journey", "How the project developed, including the dead ends", "Research journey");
    const phases = [
      ["0", "Sept", "Early ball weights", ["Hand-made weights (CW, CR, BMRU, CBCM, IPA, Topo) and models M0–M3", "No consistent gain; evaluation not repeatable"]],
      ["1", "Oct", "A fair test bed", ["GBLSTSVM re-implemented in Python", "Repeated 70/30 splits, label noise, 5-fold CV", "Plain LSTSVM as reference"]],
      ["2", "Oct", "Rounds 1–7, mid-sem", ["Weights from the ball alone: within 1 point", "Keeping single-point balls: +3.7 BACC", "Neighbour agreement (T7) spots wrong labels"]],
      ["3", "Nov", "Two new models", ["T7 found in SDAP-GBRVFL: not new", "Five more weights failed; the radius-aware vote beat T7", "Tuning protocol flips rankings"]],
    ];
    const PW = (CW - 3 * 0.3) / 4;
    s.addShape(pres.shapes.LINE, { x: M + 0.25, y: TOP + 0.3, w: CW - 0.5, h: 0, line: { color: HEX.accent6, width: 1.5 } });
    phases.forEach(([n, when, head, items], i) => {
      const x = M + i * (PW + 0.3);
      numCircle(s, n, x, TOP + 0.05, 0.5);
      s.addText(when, { x: x + 0.55, y: TOP + 0.1, w: 0.7, h: 0.4, fontSize: 14, bold: true, color: C.accent5, margin: [0, 0, 0, 0.08], valign: "middle", fill: { color: "FFFFFF" }, isTextBox: true });
      card(s, x, TOP + 0.75, PW, 3.6, `phase-${n}`);
      heading(s, head, x + 0.2, TOP + 0.9, PW - 0.4, C.text2, 16);
      text(s, items, x + 0.2, TOP + 1.45, PW - 0.4, 2.8, { bullets: true, fontSize: 14, gap: 8 });
    });
    card(s, M, 6.05, CW, 0.75, "lesson", "FBF1F2");
    text(s, [{ t: "Lesson: test a weight as a detector of wrong labels first. It is cheap, and it predicted every later accuracy result.", b: true }],
      M + 0.3, 6.2, CW - 0.6, 0.5, { fontSize: 15, color: C.text2 });
    s.addNotes("The professor asked for contributions to date, so show the whole path. Phase 0 had no consistent gain. Phase 1 fixed the evaluation. Phase 2 found that weights from the ball alone do not help, that keeping single-point balls does, and that neighbour agreement detects noise; this was the mid-sem message. Phase 3 checked novelty, tried five more weights, found the radius-aware vote, and found the tuning-protocol effect.");
  }

  // ================================================================ 8 deletion
  {
    const s = content("Finding 1", "Deleting single-point balls throws away the boundary", "Research journey");
    const dd = D.deletion;
    s.addChart(pres.charts.BAR, [
      { name: "Wrong labels", labels: NOISE_CAT, values: dd.deleted_flipped },
      { name: "Correct labels", labels: NOISE_CAT, values: dd.deleted_clean },
      { name: "Correct, minority class", labels: NOISE_CAT, values: dd.deleted_clean_minority },
    ], { x: M, y: TOP, w: 7.2, h: 4.9, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
      chartColors: [HEX.dk1, HEX.accent2, HEX.accent4], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0",
      showLegend: true, legendPos: "t", valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 20, showValAxisTitle: true,
      valAxisTitle: "% of training points deleted", ...chartText, objectName: "deletion-chart" });
    const x = 8.2, w = W - M - x;
    card(s, x, TOP, w, 3.6, "why-card");
    heading(s, "Why it happens", x + 0.3, TOP + 0.2, w - 0.6);
    text(s, [
      "A wrong label sits among the other class, so splitting isolates it in its own ball.",
      "A correct point near the border is isolated in exactly the same way.",
      "The deletion cannot tell them apart and removes the points that decide where the planes go.",
    ], x + 0.3, TOP + 0.75, w - 0.6, 2.8, { bullets: true, fontSize: 15, gap: 8 });
    text(s, [{ t: "21 UCI/KEEL datasets, 5 splits; labels flipped at random in the training part; 2, 4 or 6 clusters per split; purity 0.985.", c: C.accent5 }],
      x, 5.4, w, 1.0, { fontSize: 12 });
    s.addNotes("At 20 percent noise the deletion removes 85 percent of the wrong labels, which is its purpose, but also 52 percent of the correct points and 65 percent of the correct minority points. At 30 percent noise, 60 percent of the correct points go. This is the first contribution: nobody had measured this.");
  }

  // ================================================================ 9 detection
  {
    const s = content("Finding 2", "Only the neighbours reveal a wrong label", "Research journey");
    const dt = D.detection;
    s.addChart(pres.charts.BAR, [
      { name: "Entropy", labels: NOISE_CAT, values: dt.entropy },
      { name: "Centre distance (GBFTSVM)", labels: NOISE_CAT, values: dt.centre },
      { name: "Neighbour count (NAF)", labels: NOISE_CAT, values: dt.naf },
      { name: "Radius-aware vote (RF)", labels: NOISE_CAT, values: dt.rf },
    ], { x: M, y: TOP, w: 7.2, h: 4.9, barDir: "col", barGrouping: "clustered", barGapWidthPct: 50,
      chartColors: ["B9B23A", HEX.accent6, PURPLE, HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00",
      showLegend: true, legendPos: "t", valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.25, valAxisLabelFormatCode: "0.00",
      showValAxisTitle: true, valAxisTitle: "AUC for spotting wrong labels", ...chartText, dataLabelFontSize: 10, objectName: "detection-chart" });
    const x = 8.2, w = W - M - x;
    text(s, [
      { t: "AUC = chance that a wrong label gets a lower weight than a correct one (0.5 = guessing)." },
      { t: "A wrong label alone in its ball is pure, sits at its own centre and has zero entropy, so weights computed from the ball itself trust it." },
      { t: "Its neighbours mostly carry the other label." },
    ], x, TOP, w, 3.2, { bullets: true, fontSize: 15, gap: 8 });
    card(s, x, 4.75, w, 1.85, "failed-card", "FBF1F2");
    heading(s, "Also tried, AUC at 20% noise", x + 0.3, 4.9, w - 0.6, C.accent2, 15);
    text(s, ["Residual from a first fit 0.65 · intuitionistic 0.69 · fuzzy-rough 0.60 · Gaussian-mixture split 0.39"],
      x + 0.3, 5.35, w - 0.6, 1.1, { fontSize: 14 });
    s.addNotes("Every candidate weight was tested as a detector of flipped labels before training any model. Entropy is worse than guessing because isolated wrong labels look the most certain. The centre-distance weight of the published fuzzy ball SVMs reaches only 0.70 to 0.60. Only the neighbour-based weights reach 0.82 to 0.89, and the radius-aware vote is best, most of all at 30 percent noise.");
  }

  // ================================================================ 10 idea
  {
    const s = content("Proposed models", "Our idea: keep every ball, weight it by its neighbours", "Proposed models");
    const bottom = image(s, "concept.png", M, TOP, CW, "Toy example: noisy data, GBLSTSVM deleting single-point balls, our model weighting all balls");
    text(s, [{ t: "Toy data with 15% of the labels flipped. GBLSTSVM deletes 25 wrong labels but also 48 correct points. We keep all 108 balls: single-point balls with a wrong label get weight 0.18 on average, correct ones 0.64.", c: C.text1 }],
      M, bottom + 0.15, CW, 0.8, { fontSize: 15 });
    s.addNotes("Panel b is what GBLSTSVM does: all single-point balls go, the wrong ones and the correct ones. Panel c is our idea: every ball stays, and faint balls are the ones whose neighbours disagree with them. The weight multiplies the ball's error in training, so a doubtful ball has little say.");
  }

  // ================================================================ 11 NAF
  {
    const s = content("Proposed model 1", "NAF-GBLSTSVM: the share of agreeing neighbours", "Proposed models");
    const lw = 6.4;
    card(s, M, TOP, lw, 1.5, "naf-formula");
    text(s, [
      "a_{i} = Σ_{j∈N(i)} n_{j} [y_{j} = y_{i}]  /  Σ_{j∈N(i)} n_{j}",
      "m_{i} = max(a_{i}^{γ}, 10^{−3})",
    ], M + 0.3, TOP + 0.25, lw - 0.6, 1.1, { ...formulaBase, fontSize: 18, gap: 8 });
    text(s, [
      "N(i): the k balls with the nearest centres (ball i itself excluded); k ∈ {5, 10}",
      "n_{j}: points in ball j, so big balls count more",
      "[y_{j} = y_{i}]: 1 if neighbour j has ball i's label, else 0",
      "γ ∈ {1, 3}: sharpness (γ = 3 turns 0.5 into 0.125)",
      "10^{−3}: floor, so no ball is switched off",
    ], M, 3.25, lw, 2.4, { bullets: true, fontSize: 14, gap: 5 });
    text(s, [{ t: "Base: the original GBLSTSVM with all balls kept, no regulariser. On single points this is the fuzzy k-NN weight.", c: C.accent5 }],
      M, 5.85, lw, 0.9, { fontSize: 14 });
    const x = 7.4, w = W - M - x;
    card(s, x, TOP, w, 5.2, "naf-example");
    heading(s, "Worked example (k = 5, γ = 1)", x + 0.3, TOP + 0.2, w - 0.6);
    text(s, [
      "A single-point ball with label +1. Its five nearest balls have sizes 12, 8, 1, 6, 3 and labels −, −, +, −, −.",
      { t: "a = 1 / 30 = 0.033: almost surely a wrong label.", b: true, c: C.accent2 },
      "If the size-12 and size-6 balls were +1: a = 19 / 30 = 0.63, a boundary point kept with less weight.",
      "A ball deep inside its own class: a = 1, full weight.",
    ], x + 0.3, TOP + 0.75, w - 0.6, 4.3, { bullets: true, fontSize: 15, gap: 10 });
    s.addNotes("NAF is the simpler model. For each ball, look at the k nearest balls, and compute the share of their points that carry the same label. Raise it to gamma and floor it at 0.001. The example shows a wrong label getting 0.033 and a boundary point getting 0.63.");
  }

  // ================================================================ 12 RF
  {
    const s = content("Proposed model 2", "RF-GBLSTSVM: a radius-aware vote", "Proposed models");
    const lw = 7.0;
    card(s, M, TOP, lw, 1.85, "rf-formula");
    text(s, [
      "g_{ij} = max(0, ‖c_{i} − c_{j}‖ − r_{i} − r_{j})",
      "v_{ij} = n_{j} · exp(−(g_{ij} / σ_{i})^{2})",
      "m_{i} = max(10^{−3}, (Σ_{j} v_{ij} [y_{j} = y_{i}] / Σ_{j} v_{ij})^{γ})",
    ], M + 0.3, TOP + 0.2, lw - 0.6, 1.5, { ...formulaBase, fontSize: 17, gap: 6 });
    text(s, [
      "Surface gap g_{ij}: distance between ball surfaces, 0 if they touch. A big ball next door is a close neighbour.",
      "Neighbours: the k balls with the smallest gap (ties by centre distance); σ_{i} = gap to the k-th, so the weight is scale-free with nothing to tune.",
      "Vote v_{ij}: size × closeness. Touching balls vote fully, far ones fade.",
      "Same k ∈ {5, 10}, γ ∈ {1, 3} and floor 10^{−3} as NAF.",
    ], M, 3.6, lw, 3.2, { bullets: true, fontSize: 14, gap: 6 });
    const x = 8.0, w = W - M - x;
    const b = image(s, "gap.png", x, TOP, w, "Surface gap: a large ball almost touching ball i is a close neighbour although its centre is far");
    card(s, x, b + 0.2, w, 6.8 - b - 0.2, "rf-example");
    text(s, [
      { t: "Same example, gaps 0, 0, 0.1, 0.3, 0.5:", b: true },
      "votes 12, 8, 0.96, 4.19, 1.10 → m = 0.96 / 26.25 = 0.037",
    ], x + 0.25, b + 0.35, w - 0.5, 6.8 - b - 0.5, { fontSize: 14, gap: 4 });
    s.addNotes("RF changes how neighbours are found and how they vote. The surface gap measures distance between ball surfaces, so a big ball that touches ball i counts as close even though its centre is far. Each neighbour votes with its size times a Gaussian closeness factor, scaled by the gap to the k-th neighbour, so there is no bandwidth to tune. On the same example the wrong label gets 0.037.");
  }

  // ================================================================ 13 model
  {
    const s = content("Proposed models", "Two models, one closed-form solution", "Proposed models");
    card(s, M, TOP, CW, 2.2, "model-formula");
    text(s, [
      "min  (c_{3}/2)(‖w_{1}‖^{2} + b_{1}^{2})  +  ½‖C^{+}w_{1} + eb_{1}‖^{2}  +  (c_{1}/2) Σ_{j} m_{j} ξ_{j}^{2}     s.t.  −(C^{−}w_{1} + eb_{1}) + ξ = e + R^{−}",
      "z_{1} = −(G^{T}S^{−}G + H^{T}H / c_{1} + (c_{3}/c_{1}) I)^{−1} G^{T}S^{−}(e + R^{−}),    H = [C^{+} e],  G = [C^{−} e],  S^{−} = diag(m_{j})",
    ], M + 0.3, TOP + 0.2, CW - 0.6, 1.2, { ...formulaBase, fontSize: 15, gap: 10 });
    text(s, ["The weight m_{j} multiplies each ball's error: a ball its neighbours disagree with may sit on the wrong side at almost no cost. Plane 2 is the mirror image with c_{2}, c_{4}, S^{+}."],
      M + 0.3, TOP + 1.4, CW - 0.6, 0.7, { fontSize: 14 });
    const cw3 = (CW - 2 * 0.3) / 3, y = 4.05, h = 2.75;
    const cards = [
      ["RF-GBLSTSVM", C.accent1, ["Base: LS-GBLSTSVM", "c_{1} = c_{2}, c_{3} = c_{4} > 0 (regulariser)", "Radius-aware weight"]],
      ["NAF-GBLSTSVM", PURPLE, ["Base: original GBLSTSVM", "c_{3} = c_{4} = 0, c_{1} and c_{2} free", "Fixed ridge 10^{−4}; neighbour-count weight"]],
      ["Training and cost", C.text2, ["Build balls (keep all) → weights → two (d+1)×(d+1) solves", "Weights O(m^{2}d), solves O(md^{2} + d^{3}), m = balls", "All m_{j} = 1 + deletion gives the base models back"]],
    ];
    cards.forEach(([head, col, items], i) => {
      const x = M + i * (cw3 + 0.3);
      card(s, x, y, cw3, h, `model-card-${i}`);
      heading(s, head, x + 0.25, y + 0.15, cw3 - 0.5, col, 17);
      text(s, items, x + 0.25, y + 0.65, cw3 - 0.5, h - 0.8, { bullets: true, fontSize: 14, gap: 6 });
    });
    s.addNotes("Both models solve the same kind of problem. The first term is the regulariser, the second keeps plane 1 close to class plus one balls, the third penalises class minus one balls that are not far enough, each multiplied by its weight. Setting the gradient to zero gives the closed form. RF uses the regulariser, NAF does not. With all weights one and single-point balls deleted we get LS-GBLSTSVM and GBLSTSVM back.");
  }

  // ================================================================ 14 setup
  {
    const s = content("Experiments", "How we tested", "Experiments");
    const cw3 = (CW - 2 * 0.3) / 3, y = TOP, h = 4.05;
    const cols = [
      ["Data", ["35 UCI/KEEL binary datasets (up to 1,484 points)", "Stratified 70/30 split, 10 random repeats", "Features standardised with the training mean and SD", "0, 5, 10, 15, 20, 30% of training labels flipped; test labels clean", "All 8 models on the same splits and flips"]],
      ["Two ways to choose settings", ["Published-style: best test score over all settings. Optimistic, more so with more settings; how the granular-ball papers' numbers compare", "Honest: 5-fold CV on the noisy training part (best mean balanced accuracy), refit, test once"]],
      ["Scores and tests", ["Accuracy averaged over splits, then datasets", "Average rank per dataset (1 = best)", "Friedman test: are all models equal?", "Wilcoxon signed-rank test and win/tie/loss against each baseline", "Also: Gaussian kernel, NDC data up to 10^{6} points, ablation, sensitivity"]],
    ];
    cols.forEach(([head, items], i) => {
      const x = M + i * (cw3 + 0.3);
      card(s, x, y, cw3, h, `setup-${i}`);
      heading(s, head, x + 0.25, y + 0.2, cw3 - 0.5);
      text(s, items, x + 0.25, y + 0.75, cw3 - 0.5, h - 0.9, { bullets: true, fontSize: 14, gap: 8 });
    });
    card(s, M, 5.9, CW, 0.9, "same-for-all", "FBF1F2");
    text(s, [{ t: "Same for every model: the same splits, the same flipped labels and the same grids for shared settings. Only the way the settings are chosen differs.", b: true }],
      M + 0.3, 6.07, CW - 0.6, 0.6, { fontSize: 15, color: C.text2 });
    s.addNotes("The setup follows the GBLSTSVM paper: 70/30 splits, UCI and KEEL data, label noise up to 20 percent, plus 30 percent. The important part is the two protocols. Published-style tuning picks the best test score; it is how the granular-ball literature effectively compares, and it is optimistic. Honest tuning picks settings by cross-validation on the training part only. Every result is reported both ways.");
  }

  // ================================================================ 15 hyperparameters
  {
    const s = content("Experiments", "Every setting, what it means and the values searched", "Experiments");
    const hdr = ["Setting", "Meaning", "Values", "Used by"].map((t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } }));
    const rows = [
      ["c_{1}, c_{2}", "penalty on the errors of plane 1 / 2", "10^{−3}, 10^{−2}, …, 10^{3}", "LSTSVM, GB(LS)TSVMs, NAF, RF"],
      ["c_{3}, c_{4}", "regularisation: keeps w, b small", "10^{−3}, …, 10^{3}; c_{3} = c_{4}", "LS-GBLSTSVM, RF"],
      ["C", "SVM error cost", "10^{−3}, …, 10^{3}", "SVM, GBSVM"],
      ["C_{1}, C_{2}", "TSVM error costs", "2^{−5}, …, 2^{5}", "TSVM"],
      ["clusters per split", "k of k-means when a ball is split", "2, 3, 4, 5, 6", "ball models"],
      ["purity", "a ball stops splitting at this share", "0.985 (fixed)", "ball models"],
      ["k", "neighbouring balls that vote", "5, 10", "NAF, RF"],
      ["γ", "sharpness of the weight", "1, 3", "NAF, RF"],
      ["class weight", "minority class weighted n_{maj}/n_{min}", "off, on", "all models"],
      ["μ", "Gaussian width, μ = q / d", "q ∈ {0.25, 1, 4}", "kernel runs"],
      ["δ", "ridge so every system is solvable", "10^{−4} (fixed)", "LSTSVM, GBLSTSVM, NAF"],
    ].map((r) => r.map((t, i) => ({ text: runs(t), options: { bold: i === 0, color: HEX.dk1 } })));
    s.addTable([hdr, ...rows], { x: M, y: TOP, w: CW, colW: [2.2, 4.4, 3.0, 2.533], fontSize: 13, fontFace: "Calibri",
      border: { type: "solid", pt: 0.75, color: GRID }, margin: [0.03, 0.1, 0.03, 0.1], valign: "middle", rowH: 0.36, objectName: "hyper-table" });
    text(s, [
      "Settings per split: SVM 14 · TSVM 242 · GBSVM 70 · LSTSVM 98 · GBLSTSVM 490 · LS-GBLSTSVM 490 · NAF 1,960 · RF 1,960.",
      "Chosen per dataset and split. Most often under CV: c_{1} = 1 for both proposed models, c_{3} = 100 or 10 for RF, k = 5 and 10 about equally; γ = 3 more often as the noise grows.",
    ], M, 6.0, CW, 0.85, { fontSize: 13, gap: 3, color: C.text2 });
    s.addNotes("This is the slide for the question on hyperparameters. No value is fixed per model: each is chosen per dataset and split from these grids. The fixed values are purity 0.985, the ridge 1e-4 and the weight floor 1e-3. Our grid for c is 1e-3 to 1e3, smaller than the paper's 1e-5 to 1e5, because of compute; it is the same for every model.");
  }

  // ================================================================ 16 test-tuned results
  {
    const s = content("Results", "Published-style tuning: our models rank 1st and 2nd of eight", "Results");
    const order = ["SVM", "TSVM", "GBSVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", "T7-agree", "LS-keep+gapvote"];
    const acc = D.acc.oracle_accuracy, idx = [0, 2, 4, 5]; // 0, 10, 20, 30 %
    const hdr = ["Model", "0%", "10%", "20%", "30%", "Rank"].map((t, i) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, align: i ? "center" : "left" } }));
    const rows = order.map((m) => {
      const ours = m in NAME;
      const col = m === "T7-agree" ? PURPLE : m === "LS-keep+gapvote" ? HEX.accent1 : HEX.dk1;
      const vals = [NAME[m] || m, ...idx.map((k) => acc[m][k].toFixed(1)), D.rank8[`oracle|${m}`].toFixed(1)];
      return vals.map((t, i) => ({ text: t, options: { bold: ours, color: col, fill: { color: ours ? HEX.lt2 : "FFFFFF" }, align: i ? "center" : "left" } }));
    });
    s.addTable([hdr, ...rows], { x: M, y: TOP, w: 7.4, colW: [2.9, 0.9, 0.9, 0.9, 0.9, 0.9], fontSize: 14, fontFace: "Calibri",
      border: { type: "solid", pt: 0.75, color: GRID }, margin: [0.04, 0.1, 0.04, 0.1], valign: "middle", rowH: 0.46, objectName: "oracle-table" });
    text(s, [{ t: "Average accuracy (%), linear, 35 datasets × 10 splits, best test score over all settings. Rank among the 8, mean over the six noise levels.", c: C.accent5 }],
      M, 5.95, 7.4, 0.8, { fontSize: 12 });
    const x = 8.4, w = W - M - x;
    text(s, [
      "RF beats every baseline at every noise level (Wilcoxon p ≤ 0.003); at 20% noise it wins on 35 of 35 datasets against SVM and LSTSVM.",
      "NAF equals LS-GBLSTSVM (within 0.05 points) and is 1.2–1.9 points above GBLSTSVM (p < 0.001).",
      "Gaussian kernel: RF first again, 91.9 / 91.1 / 90.2% at 0 / 10 / 20% noise.",
    ], x, TOP, w, 5.2, { bullets: true, fontSize: 15, gap: 12 });
    s.addNotes("Under the protocol the granular-ball papers effectively use, RF is first at every noise level and NAF second in average rank. RF loses 1.8 points from clean data to 30 percent noise, LS-GBLSTSVM 2.1, SVM 3.1. Remember this protocol is optimistic for every model; the next slide is the honest one.");
  }

  // ================================================================ 17 CV results
  {
    const s = content("Results", "Honest cross-validation: RF is the best under heavy noise", "Results");
    const acc = D.acc.cv_accuracy;
    const models = ["SVM", "LSTSVM", "GBLSTSVM", "LS-GBLSTSVM", "T7-agree", "LS-keep+gapvote"];
    const labels = D.noise.map((n) => `${n}%`);
    s.addChart(pres.charts.LINE, models.map((m) => ({ name: (NAME[m] || m).replace(" (ours)", ""), labels, values: acc[m] })), {
      x: M, y: TOP, w: 7.6, h: 5.2, chartColors: models.map((m) => MCOL[m]), lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7,
      showLegend: true, legendPos: "b", valAxisMinVal: 60, valAxisMaxVal: 85, valAxisMajorUnit: 5, showValAxisTitle: true,
      valAxisTitle: "average test accuracy (%)", showCatAxisTitle: true, catAxisTitle: "label noise", ...chartText, objectName: "cv-chart" });
    const x = 8.6, w = W - M - x;
    text(s, [
      "From 15% noise RF is the most accurate: 77.8% at 20% noise, against 75.1 for LS-GBLSTSVM and 74.4 for SVM.",
      "Against LS-GBLSTSVM: +1.5, +2.7, +3.9 points at 15, 20, 30% (p = 0.025, 0.003, 0.002).",
      "NAF beats GBLSTSVM by 1.3–3.4 points from 15% noise, but stays below SVM and LS-GBLSTSVM.",
      { t: "On clean data SVM leads (83.2 vs 81.6).", c: C.accent2 },
    ], x, TOP, w, 5.2, { bullets: true, fontSize: 15, gap: 12 });
    s.addNotes("Settings chosen without the test labels. All scores drop by 5 to 20 points compared with test-set tuning. On clean data SVM is best. As the noise grows, RF's advantage grows: it is the most accurate model from 15 percent noise. NAF improves on GBLSTSVM under noise but is not competitive with the point models under CV.");
  }

  // ================================================================ 18 rank flip
  {
    const s = content("Results", "The tuning protocol alone flips the ranking", "Results");
    image(s, "rankflip.png", M, TOP, 7.2, "Slope chart of average ranks of eight models under test-set tuning and under cross-validation");
    const x = 8.2, w = W - M - x;
    text(s, [
      "Best-of-many test scores is optimistic, more so with more settings: GBLSTSVM has 490 per split, SVM 14.",
      "On clean data GBLSTSVM gains 9.9 points from test-set tuning, SVM only 5.3.",
      "Tuned on the test set, GBLSTSVM and NAF beat SVM, TSVM and LSTSVM; tuned by CV they fall behind all three.",
      "RF has the best average rank under both protocols (1.8 and 2.8).",
      { t: "Granular-ball models should also be reported with cross-validation.", b: true, c: C.text2 },
    ], x, TOP, w, 5.2, { bullets: true, fontSize: 15, gap: 10 });
    s.addNotes("This is the evaluation finding. Same models, same splits, only the way of choosing settings changes, and the ranking of GBLSTSVM against the point models reverses. It explains why the granular-ball papers report ball models ahead of LSTSVM while our honest runs do not. Our RF model stays on top in both.");
  }

  // ================================================================ 19 kernel + NDC
  {
    const s = content("Results", "Curved boundaries and a million points", "Results");
    const lw = 7.0;
    const b = image(s, "noise_kernel.png", M, TOP, lw, "Gaussian kernel: average score against label noise under test-set tuning and CV");
    text(s, [
      "Gaussian kernel, 35 datasets, 5 splits: RF first under test-set tuning (91.9 / 91.1 / 90.2%).",
      "Under CV, SVM has the best balanced accuracy and RF is second (81.8 / 78.8 / 73.9%), the best twin and ball model.",
    ], M, b + 0.25, lw, 6.8 - b - 0.25, { bullets: true, fontSize: 15, gap: 8 });
    const x = 7.9, w = W - M - x;
    card(s, x, TOP, w, 5.25, "ndc-card");
    heading(s, "NDC data: 32 features, 10⁴ to 10⁶ points", x + 0.3, TOP + 0.2, w - 0.6);
    text(s, [
      "All twin models 79.8–83.7%; RF within 0.4 points of LS-GBLSTSVM.",
      "Linear LSTSVM trains in about 1 s even on 10^{6} points.",
      "Ball generation takes 50–300 s at 10^{6} points.",
      "RF: 6,858 s at 10^{6} points and 20% noise. It keeps 489,439 balls and its exact neighbour search is O(m^{2}).",
      { t: "Needs an approximate neighbour search at this scale.", b: true, c: C.accent2 },
    ], x + 0.3, TOP + 0.75, w - 0.6, 4.4, { bullets: true, fontSize: 14, gap: 8 });
    s.addNotes("With the Gaussian kernel the picture is the same under test-set tuning. Under CV the point SVM is stronger with the kernel, and RF is the best of the rest. On large synthetic data all twin models are about equally accurate; the speed claim of the ball papers does not hold in our implementation, and RF needs a faster neighbour search for very large noisy data.");
  }

  // ================================================================ 20 ablation + sensitivity
  {
    const s = content("Results", "Which part does the work, and how sensitive is it?", "Results");
    const hdr = ["Model", "Keep", "Weight", "Reg.", "CV 20%", "CV 30%"].map((t, i) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, align: i ? "center" : "left" } }));
    const rows = [
      ["GBLSTSVM", "", "", "", "70.5", "64.1"],
      ["+ keep", "✓", "", "", "71.7", "65.0"],
      ["+ keep + weight", "✓", "✓", "", "73.7", "66.5"],
      ["LS-GBLSTSVM", "", "", "✓", "75.1", "70.0"],
      ["LS + keep", "✓", "", "✓", "73.8", "69.0"],
      ["RF-GBLSTSVM", "✓", "✓", "✓", "77.8", "73.9"],
    ].map((r, ri) => r.map((t, i) => ({ text: t, options: { bold: ri === 5, color: ri === 5 ? HEX.accent1 : HEX.dk1, fill: { color: ri === 5 ? HEX.lt2 : "FFFFFF" }, align: i ? "center" : "left" } })));
    const lw = 5.7;
    s.addTable([hdr, ...rows], { x: M, y: TOP, w: lw, colW: [1.75, 0.65, 0.85, 0.6, 0.92, 0.93], fontSize: 14, fontFace: "Calibri",
      border: { type: "solid", pt: 0.75, color: GRID }, margin: [0.04, 0.07, 0.04, 0.07], valign: "middle", rowH: 0.45, objectName: "ablation-table" });
    text(s, [
      "Keeping balls without a weight brings the wrong labels back (LS: 75.1 → 73.8).",
      "The weight repairs it (77.8); the regulariser matters most under CV.",
    ], M, 4.9, lw, 1.5, { bullets: true, fontSize: 15, gap: 8 });
    text(s, [{ t: "Average CV accuracy (%), linear, 35 datasets, 10 splits.", c: C.accent5 }], M, 6.45, lw, 0.35, { fontSize: 12 });
    const x = 6.6, w = W - M - x;
    const b = image(s, "sensitivity_deck.png", x, TOP, w, "Heat maps of balanced accuracy over k and gamma at 0% and 20% noise");
    text(s, [
      "25 (k, γ) pairs, k ∈ {3, 5, 10, 15, 20}, γ ∈ {0.5, 1, 2, 3, 5}; 21 datasets, CV.",
      "Balanced accuracy 77.7–79.4% on clean data and 74.8–76.9% at 20% noise: about 2 points.",
      "So the small grid k ∈ {5, 10}, γ ∈ {1, 3} is enough.",
    ], x, b + 0.25, w, 6.8 - b - 0.25, { bullets: true, fontSize: 15, gap: 8 });
    s.addNotes("The ablation switches the three parts of RF on and off. Keep alone is not enough; the weight is what makes keeping the balls pay off; and the regulariser of LS-GBLSTSVM gives the biggest jump under CV. The sensitivity study shows the weight does not need careful tuning.");
  }

  // ================================================================ 21 discussion
  {
    const s = content("Discussion", "Where the models help, and where they do not", "Conclusions");
    const hw = (CW - 0.3) / 2, h = 2.9;
    card(s, M, TOP, hw, h, "helps");
    heading(s, "Helps", M + 0.3, TOP + 0.2, hw - 0.6, C.accent1);
    text(s, [
      "Label noise from 15%: RF is the most accurate linear model under CV",
      "Every noise level: RF is the best granular-ball model under both protocols",
      "Published-style tuning: RF first, NAF second, linear and Gaussian",
    ], M + 0.3, TOP + 0.7, hw - 0.6, h - 0.8, { bullets: true, fontSize: 15, gap: 8 });
    const x2 = M + hw + 0.3;
    card(s, x2, TOP, hw, h, "not", "FBF1F2");
    heading(s, "Does not (yet)", x2 + 0.3, TOP + 0.2, hw - 0.6, C.accent2);
    text(s, [
      "Clean data under CV: SVM is better by 1.6 points",
      "Very large noisy data: the exact neighbour search is slow",
      "The 4× larger grid helps RF under test-set tuning only, which is why CV is reported too",
    ], x2 + 0.3, TOP + 0.7, hw - 0.6, h - 0.8, { bullets: true, fontSize: 15, gap: 8 });
    heading(s, "Limitations", M, 4.75, CW);
    text(s, [
      "Binary datasets of at most 1,484 points; large-scale test on our own synthetic NDC data",
      "Uniform label flips only; boundary-targeted and class-dependent noise are planned for the NAF paper",
      "Detection and sensitivity analyses on 21 of the 35 datasets; the RF weight is a new combination of known parts",
    ], M, 5.2, CW, 1.6, { bullets: true, fontSize: 15, gap: 6 });
    s.addNotes("Be honest about the limits. The weight is designed for label noise; on clean data there is nothing to fix and a soft-margin SVM is better under CV. RF's grid is larger, which helps only under test-set tuning, so the CV result is the one to trust.");
  }

  // ================================================================ 22 contributions
  {
    const s = content("Conclusions", "Contributions", "Conclusions");
    const items = [
      ["Measured what the deletion step removes", "82–88% of the wrong labels, but also 41–60% of the correct points and 61–69% of correct minority points"],
      ["Showed which weights detect wrong labels", "Only neighbour-based weights work: AUC 0.82–0.89, against at most 0.70 for weights from the ball alone"],
      ["NAF-GBLSTSVM", "All balls kept with a neighbour-agreement weight in GBLSTSVM: 2nd of 8 with test-set tuning, ahead of GBLSTSVM under noise with CV"],
      ["RF-GBLSTSVM", "A radius-aware gap vote on LS-GBLSTSVM: 1st of 8 with test-set tuning, most accurate from 15% noise with CV"],
      ["Showed the protocol flips the ranking", "Test-set tuning versus CV reverses GBLSTSVM against SVM, TSVM and LSTSVM"],
    ];
    const rowH = 0.98;
    items.forEach(([head, body], i) => {
      const y = TOP + i * (rowH + 0.08);
      numCircle(s, i + 1, M, y + 0.12, 0.55, i === 2 ? PURPLE : HEX.accent1);
      s.addText(head, { x: M + 0.8, y, w: CW - 0.8, h: 0.4, fontSize: 17, bold: true, color: C.text2, margin: 0, valign: "top", isTextBox: true });
      s.addText(body, { x: M + 0.8, y: y + 0.42, w: CW - 0.8, h: 0.5, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true });
    });
    s.addNotes("Five contributions. Two measurements, two models, and one evaluation finding. The first two explain why the models are built the way they are.");
  }

  // ================================================================ 23 future work + deliverables
  {
    const s = content("Conclusions", "Future work and what is submitted", "Conclusions");
    const lw = 6.6;
    heading(s, "Future work", M, TOP, lw);
    text(s, [
      "Approximate or tree-based neighbour search, so RF scales to large noisy data",
      "Finish NAF's boundary-targeted and class-dependent noise, kernel and sensitivity runs",
      "Multi-class problems and real data with natural label noise",
      "Use the radius-aware weight in other ball classifiers (GBSVM, GBTSVM, RVFL)",
      "Choose target journals for the two papers",
    ], M, TOP + 0.5, lw, 4.6, { bullets: true, fontSize: 15, gap: 9 });
    const x = 7.6, w = W - M - x;
    card(s, x, TOP, w, 5.2, "deliverables");
    heading(s, "Submitted", x + 0.3, TOP + 0.2, w - 0.6);
    text(s, [
      "Report (40 pages)",
      "Code, datasets and result tables",
      "This presentation",
      "A0 poster",
      "Two paper drafts: RF- and NAF-GBLSTSVM",
    ], x + 0.3, TOP + 0.7, 2.6, 3.0, { bullets: true, fontSize: 15, gap: 8 });
    s.addImage({ path: FIG("qr_repo.png"), x: x + w - 2.05, y: TOP + 0.75, w: 1.75, h: 1.75, altText: "QR code to github.com/Jayagna/GBLSTSVM", objectName: "qr" });
    text(s, [{ t: "github.com/Jayagna/GBLSTSVM", c: C.accent1, b: true }], x + 0.3, TOP + 4.4, w - 0.6, 0.5, { fontSize: 15 });
    s.addNotes("Close with what comes next and what is handed in. The repository behind the QR code has every script, result file and table.");
  }

  // ================================================================ 24 thank you
  {
    pres.addSection({ title: "Close" }); section = "Close";
    const s = pres.addSlide({ masterName: "TITLE", sectionTitle: section });
    s.addText("THANK YOU", { placeholder: "kicker" });
    s.addText("Questions?", { placeholder: "title" });
    s.addText("Keep every granular ball, weight it by its neighbours: NAF-GBLSTSVM and RF-GBLSTSVM", { placeholder: "subtitle" });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.35, y: 0.8, w: 2.4, h: 2.4, rectRadius: 0.1, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" }, objectName: "qr-frame" });
    s.addImage({ path: FIG("qr_repo.png"), x: 10.45, y: 0.9, w: 2.2, h: 2.2, altText: "QR code to github.com/Jayagna/GBLSTSVM", objectName: "qr-close" });
    s.addText("github.com/Jayagna/GBLSTSVM", { x: 9.9, y: 3.3, w: 3.3, h: 0.4, fontSize: 14, color: C.background2, align: "center", margin: 0, isTextBox: true });
    s.addText(paras([
      { t: "Jayagna Patel (2023B4A71031P)", b: true },
      "Supervisor: Dr. Bharat Richhariya",
    ], { fontSize: 16, color: C.background1, gap: 4 }), { x: M, y: 5.0, w: 9.6, h: 1.0, margin: 0, valign: "top", isTextBox: true });
    s.addNotes("Invite questions. Likely ones: what each hyperparameter means and which values were chosen (slide 15), why test-set tuning is reported (slide 18), and what is new (slide 6).");
  }

  // ================================================================ 25 references
  {
    const s = content("References", "References", "Close");
    const refs = [
      "M. Tanveer, R. K. Sharma, A. Quadir, M. Sajid. Enhancing robustness and efficiency of least square twin SVM via granular computing (GBLSTSVM, LS-GBLSTSVM). Pattern Recognition 170 (2026) 112021.",
      "S. Xia et al. Granular ball computing classifiers for efficient, scalable and robust learning. Information Sciences 483 (2019) 136–152.",
      "S. Xia et al. GBSVM: granular-ball support vector machine. arXiv:2210.03120 (2022).",
      "M. A. Kumar, M. Gopal. Least squares twin support vector machines for pattern classification. Expert Systems with Applications 36 (2009) 7535–7543.",
      "Jayadeva, R. Khemchandani, S. Chandra. Twin support vector machines. IEEE TPAMI 29 (2007) 905–910.",
      "C. Cortes, V. Vapnik. Support-vector networks. Machine Learning 20 (1995) 273–297.",
      "C.-F. Lin, S.-D. Wang. Fuzzy support vector machines. IEEE TNN 13 (2002) 464–471.",
      "J. M. Keller, M. R. Gray, J. A. Givens. A fuzzy k-nearest neighbor algorithm. IEEE TSMC 15 (1985) 580–585.",
      "G. Lang et al. Granular-ball computing-based fuzzy twin SVM (GBFTSVM). IEEE Trans. Fuzzy Systems 33 (2025).",
      "A. Quadir et al. SDAP-GBRVFL: granular-ball fuzzy RVFL network. arXiv:2609.29670 (2026).",
      "S. Xia et al. GBCT: an efficient and adaptive granular-ball clustering algorithm. arXiv:2410.13917 (2024).",
      "J. Demšar. Statistical comparisons of classifiers over multiple data sets. JMLR 7 (2006) 1–30.",
      "B. Frénay, M. Verleysen. Classification in the presence of label noise: a survey. IEEE TNNLS 25 (2014) 845–869.",
    ];
    text(s, refs.map((r, i) => `[${i + 1}] ${r}`), M, TOP, CW, 5.3, { fontSize: 12, gap: 4 });
    s.addNotes("Full reference list is in the report.");
  }

  await pres.writeFile({ fileName: OUT });
  await fixParagraphProps(OUT);
  if (SKILL) {
    const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
    await applyTheme(OUT, THEME);
  }
  console.log("wrote", OUT);
})();
