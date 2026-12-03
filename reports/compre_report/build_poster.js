// A0 portrait research poster for the CS F266 end-semester presentation (pptxgenjs, editable in PowerPoint).
// Build:  NODE_PATH=<dir with pptxgenjs> node build_poster.js [out.pptx]
// Figures come from make_figs.py (poster_figs/).
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const SKILL = process.env.PPTX_SKILL_DIR || "";
const OUT = process.argv[2] || path.join(__dirname, "compre_poster.pptx");
const FIG = (f) => path.join(__dirname, "poster_figs", f);

const THEME = {
  name: "Granular Teal Poster", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A30", lt1: "FFFFFF", dk2: "0E3B43", lt2: "EEF5F4",
    accent1: "00897B", accent2: "C8435A", accent3: "3A6EA5", accent4: "E08E2B",
    accent5: "5B6770", accent6: "8C979D", hlink: "00897B", folHlink: "0E3B43",
  },
};
const HEX = THEME.colors;
const PURPLE = "7B4FA0";   // NAF-GBLSTSVM (same as make_figs.py)

// PNG size without extra dependencies (IHDR chunk)
function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

// "g_{ij} = max(0, ‖c_{i}‖)^{γ}" -> text runs with sub/superscripts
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
// several lines, each its own paragraph
function lines(arr, opts = {}) {
  const out = [];
  arr.forEach((l, i) => {
    const r = typeof l === "string" ? runs(l, opts) : l;
    if (i < arr.length - 1) r[r.length - 1].options.breakLine = true;
    out.push(...r);
  });
  return out;
}

// pptxgenjs writes one <a:pPr> per text run; OOXML allows only one, first in the paragraph.
// Keep the first and drop the rest, so PowerPoint opens the file without repair.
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
  pres.defineLayout({ name: "A0_PORTRAIT", width: 33.11, height: 46.81 });
  pres.layout = "A0_PORTRAIT";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "NAF- and RF-GBLSTSVM end-semester poster";
  pres.author = "Jayagna Patel";
  const C = pres.SchemeColor;

  const W = 33.11, M = 0.8, G = 0.6;
  const CW = (W - 2 * M - 2 * G) / 3;
  const X = [M, M + CW + G, M + 2 * (CW + G)];
  const TOP = 11.1, BOTTOM = 45.0;

  pres.defineSlideMaster({
    title: "POSTER",
    background: { color: "FFFFFF" },
    objects: [
      { rect: { x: 0, y: 0, w: W, h: 4.6, fill: { color: HEX.dk2 }, line: { color: HEX.dk2 } } },
      { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: 27.3, h: 2.65, fontSize: 80, bold: true,
        color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "authors", type: "body", x: M, y: 3.1, w: 27.3, h: 1.3, fontSize: 32,
        color: C.background2, valign: "top", align: "left", margin: 0 }, text: "" } },
    ],
  });
  const s = pres.addSlide({ masterName: "POSTER" });

  s.addText("Keep every granular ball, weight it by its neighbours: two fuzzy GBLSTSVMs robust to label noise", { placeholder: "title" });
  s.addText([
    { text: "Jayagna Patel", options: { bold: true } },
    { text: " (2023B4A71031P)   ·   Supervisor: " },
    { text: "Dr. Bharat Richhariya", options: { bold: true } },
    { text: "   ·   Department of Computer Sciences, BITS Pilani", options: { breakLine: true } },
    { text: "CS F266 Study Oriented Project   ·   End-semester presentation, December 2026" },
  ], { placeholder: "authors" });

  // QR code to the repository (top right)
  s.addShape(pres.shapes.RECTANGLE, { x: 28.9, y: 0.35, w: 3.4, h: 3.4, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" }, objectName: "qr-frame" });
  s.addImage({ path: FIG("qr_repo.png"), x: 29.0, y: 0.45, w: 3.2, h: 3.2, objectName: "qr-code", altText: "QR code to github.com/Jayagna/GBLSTSVM" });
  s.addText("code, data & results", { x: 28.6, y: 3.85, w: 4.0, h: 0.5, fontSize: 22, color: C.background2, align: "center", margin: 0, isTextBox: true });

  // ---------------------------------------------------------------- billboard
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 4.6, w: W, h: 6.1, fill: { color: HEX.lt2 }, line: { color: HEX.lt2 }, objectName: "billboard" });
  s.addText([
    { text: "Don't delete doubtful granular balls, weight them by their neighbours. ", options: { color: C.accent1 } },
    { text: "Our two fuzzy models rank 1st and 2nd of eight with published-style tuning, and RF-GBLSTSVM stays the best under heavy noise with honest CV." },
  ], { x: M, y: 4.8, w: W - 2 * M, h: 2.6, fontSize: 50, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: "main-finding" });

  const stats = [
    ["52%", HEX.accent2, "of the correct training points are deleted by GBLSTSVM at 20% label noise, along with 85% of the wrong ones"],
    ["0.88", HEX.accent1, "AUC of our weights for spotting wrong labels at 20% noise (RF 0.88, NAF 0.87); the centre-distance weight of fuzzy ball SVMs gets 0.65"],
    ["1st & 2nd", HEX.accent1, "average rank of RF- and NAF-GBLSTSVM among 8 models at every noise level (0–30%) with published-style tuning"],
    ["+2.7", HEX.accent1, "accuracy points of RF over LS-GBLSTSVM at 20% noise with honest 5-fold CV (77.8 vs 75.1); NAF: +2.1 over GBLSTSVM"],
  ];
  const SW = (W - 2 * M - 3 * 0.5) / 4;
  stats.forEach(([num, col, lab], i) => {
    const x = M + i * (SW + 0.5);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 7.55, w: SW, h: 2.8, rectRadius: 0.15, fill: { color: "FFFFFF" }, line: { color: "D5E4E1", width: 1.5 }, objectName: `stat-card-${i}` });
    s.addText(num, { x: x + 0.3, y: 7.6, w: SW - 0.6, h: 1.25, fontSize: 76, bold: true, color: col, margin: 0, valign: "middle", isTextBox: true, objectName: `stat-num-${i}` });
    s.addText(lab, { x: x + 0.3, y: 8.85, w: SW - 0.6, h: 1.4, fontSize: 24, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: `stat-label-${i}` });
  });

  // ---------------------------------------------------------------- helpers
  function heading(n, text, x, y, w) {
    s.addShape(pres.shapes.OVAL, { x, y: y + 0.02, w: 0.9, h: 0.9, fill: { color: HEX.accent1 }, line: { color: HEX.accent1 }, objectName: `num-${n}` });
    s.addText(String(n), { x, y: y + 0.02, w: 0.9, h: 0.9, fontSize: 38, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(text, { x: x + 1.15, y, w: w - 1.15, h: 0.95, fontSize: 42, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, fit: "none" });
    return y + 1.15;
  }
  function body(content, x, y, w, h, extra = {}) {
    const runsArr = Array.isArray(content) ? content : runs(content);
    s.addText(runsArr, { x, y, w, h, fontSize: 29, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true, ...extra });
    return y + h;
  }
  function note(text, x, y, w, h) {
    s.addText(runs(text), { x, y, w, h, fontSize: 23, italic: true, color: C.accent5, valign: "top", margin: 0, isTextBox: true });
    return y + h;
  }
  function figure(file, x, y, w, alt) {
    const { w: pw, h: ph } = pngSize(FIG(file));
    const h = w * ph / pw;
    s.addImage({ path: FIG(file), x, y, w, h, altText: alt, objectName: file.replace(".png", "") });
    return y + h;
  }
  function bullets(items, x, y, w, h, size = 27) {
    const arr = [];
    items.forEach((it, i) => {
      const r = runs(it);
      // paragraph options only on the first run: pptxgenjs writes a pPr per run and the last one wins
      r[0].options.bullet = { indent: 22 };
      r[0].options.paraSpaceAfter = 8;
      if (i < items.length - 1) r[r.length - 1].options.breakLine = true;
      arr.push(...r);
    });
    s.addText(arr, { x, y, w, h, fontSize: size, color: C.text1, valign: "top", margin: 0, isTextBox: true });
    return y + h;
  }

  // ---------------------------------------------------------------- column 1: the problem
  let y = TOP;
  let x = X[0];
  y = heading(1, "Background: GBLSTSVM", x, y, CW);
  y = body([
    { text: "GBLSTSVM", options: { bold: true } },
    { text: " [1] trains a least squares twin SVM on " },
    { text: "granular balls", options: { bold: true } },
    { text: " instead of points. k-means splits the data until every ball is ≥ 98.5% pure; ball j has a centre c" },
    { text: "j", options: { subscript: true } },
    { text: ", radius r" }, { text: "j", options: { subscript: true } },
    { text: ", label y" }, { text: "j", options: { subscript: true } },
    { text: " and n" }, { text: "j", options: { subscript: true } },
    { text: " points. Two lines are fitted, each close to one class and 1 + r" },
    { text: "j", options: { subscript: true } },
    { text: " away from every ball of the other class, by one small linear system each. Then " },
    { text: "every ball with a single point is deleted", options: { bold: true, color: HEX.accent2 } },
    { text: " as probable noise." },
  ], x, y, CW, 3.95);

  y += 0.45;
  y = heading(2, "Deletion throws away the boundary", x, y, CW);
  y = body("A wrong label sits among the other class, so splitting isolates it. A correct point near the border is isolated in exactly the same way, and the deletion cannot tell the two apart.", x, y, CW, 2.05);
  y = figure("deletion.png", x, y + 0.05, CW, "Bar chart: share of wrong, correct and correct minority points deleted at 10, 20, 30% noise") + 0.1;
  y = note("21 datasets, 5 splits, labels flipped at random in the training part; balls built with 2, 4 or 6 clusters per split.", x, y, CW, 0.85);

  y += 0.45;
  y = heading(3, "Neighbours reveal wrong labels", x, y, CW);
  y = body("A wrong label alone in its ball looks pure, central and certain, so weights computed from the ball itself fail. Its neighbours disagree with it.", x, y, CW, 2.05);
  y = figure("detection.png", x, y + 0.05, CW, "Bar chart: AUC of entropy, centre distance and our weight for detecting flipped labels") + 0.1;
  y = note("AUC = chance that a flipped point gets a lower weight than a correct one (0.5 = guessing). Also tried and failed at 20% noise: residual 0.65, intuitionistic 0.69, fuzzy-rough 0.60, Gaussian-mixture split 0.39.", x, y, CW, 1.45);

  y += 0.45;
  y = heading(4, "How we tested", x, y, CW);
  y = bullets([
    "35 UCI/KEEL datasets, stratified 70/30 split, 10 repeats",
    "0–30% of the training labels flipped; test labels clean",
    "8 models: SVM, TSVM, GBSVM, LSTSVM, GBLSTSVM, LS-GBLSTSVM and our two, same splits",
    "Settings chosen two ways: best test score (as in GB papers) and 5-fold CV on the training part (honest)",
    "Average accuracy and rank; Friedman and Wilcoxon tests",
  ], x, y, CW, 3.55, 26);

  // what is new (bottom of column 1)
  y += 0.3;
  {
    const bh = BOTTOM - y;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: CW, h: bh, rectRadius: 0.15, fill: { color: HEX.lt2 }, line: { color: HEX.lt2 }, objectName: "path-box" });
    s.addText("What is new", { x: x + 0.35, y: y + 0.2, w: CW - 0.7, h: 0.65, fontSize: 32, bold: true, color: C.text2, margin: 0, isTextBox: true });
    bullets([
      "Known: a neighbour count on granular balls, used as a non-membership in an RVFL network (SDAP-GBRVFL [4])",
      "New: keeping single-point balls and weighting them by their neighbours in GBLSTSVM (NAF); the radius-aware gap vote (RF)",
    ], x + 0.35, y + 0.95, CW - 0.7, bh - 1.05, 23);
  }

  // ---------------------------------------------------------------- columns 2-3 top: the idea
  x = X[1];
  const W23 = 2 * CW + G;
  y = heading(5, "Our idea: keep every ball, weight it by its neighbours", x, TOP, W23);
  y = figure("concept.png", x, y + 0.1, W23, "Toy example: noisy data, GBLSTSVM deleting single-point balls, our model weighting all balls") + 0.05;
  y = note("Toy data with 15% of labels flipped. GBLSTSVM deletes 25 wrong labels but also 48 correct points. Ours keeps all 108 balls: with the RF weight, single-point balls with a wrong label get 0.18 on average, correct ones 0.64.", x, y, W23, 0.95);
  const MID = y + 0.45;

  // ---------------------------------------------------------------- column 2: the method
  y = heading(6, "Two neighbour weights", x, MID, CW);
  {
    const fy = y + 0.05, LBL = 1.25, FS = 28, LH = FS * 1.2 / 72 + 0.1, FBH = 0.25 + 5 * LH + 0.3 + 0.3;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: fy, w: CW, h: FBH, rectRadius: 0.12, fill: { color: HEX.lt2 }, line: { color: HEX.lt2 }, objectName: "formula-box" });
    const group = (label, col, arr, gy, name) => {
      s.addText(label, { x: x + 0.3, y: gy, w: LBL, h: LH, fontSize: 30, bold: true, color: col, margin: 0, valign: "top", isTextBox: true, objectName: name + "-label" });
      s.addText(lines(arr, { fontFace: "Cambria" }), { x: x + 0.3 + LBL, y: gy, w: CW - 0.6 - LBL, h: arr.length * LH, fontSize: FS, color: C.text2, valign: "top", margin: 0, paraSpaceAfter: 7, isTextBox: true, objectName: name });
    };
    group("NAF", PURPLE, [
      "a_{i} = Σ_{N(i)} n_{j} [y_{j} = y_{i}] / Σ_{N(i)} n_{j}",
      "m_{i} = max(a_{i}^{γ}, 10^{−3})",
    ], fy + 0.25, "naf-formulas");
    group("RF", HEX.accent1, [
      "g_{ij} = max(0, ‖c_{i} − c_{j}‖ − r_{i} − r_{j})",
      "v_{ij} = n_{j} · exp(−(g_{ij} / σ_{i})^{2})",
      "m_{i} = ( Σ v_{ij} [y_{j} = y_{i}] / Σ v_{ij} )^{γ}",
    ], fy + 0.25 + 2 * LH + 0.3, "rf-formulas");
    y = fy + FBH + 0.3;
  }
  y = bullets([
    "NAF: N(i) = the k balls with the nearest centres; n_{j} = points in ball j, so big balls count more",
    "RF: g_{ij} = gap between ball surfaces, so a big ball touching ball i is close; neighbours = k smallest gaps, σ_{i} = the k-th; far balls fade",
    "m_{i} ≈ 0: neighbours disagree, probably a wrong label; m_{i} = 1: all agree",
    "k ∈ {5, 10}, γ ∈ {1, 3}; over 25 (k, γ) pairs RF moves < 2.1 points",
  ], x, y, CW, 3.7, 25);

  y += 0.35;
  y = heading(7, "Two models, one closed form", x, y, CW);
  y = body("The weight m_{j} multiplies each ball's error. Hyperplane 1:", x, y, CW, 0.6);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: y + 0.05, w: CW, h: 2.65, rectRadius: 0.12, fill: { color: HEX.lt2 }, line: { color: HEX.lt2 }, objectName: "model-box" });
  s.addText(lines([
    "min (c_{3}/2)(‖w_{1}‖^{2} + b_{1}^{2}) + ½‖C^{+}w_{1} + eb_{1}‖^{2} + (c_{1}/2) Σ m_{j} ξ_{j}^{2}",
    "s.t.  −(C^{−}w_{1} + eb_{1}) + ξ = e + R^{−}",
    "z_{1} = −(G^{T}S^{−}G + H^{T}H/c_{1} + (c_{3}/c_{1}) I)^{−1} G^{T}S^{−}(e + R^{−})",
  ], { fontFace: "Cambria" }), { x: x + 0.3, y: y + 0.12, w: CW - 0.6, h: 2.5, fontSize: 24, color: C.text2, valign: "middle", margin: 0, paraSpaceAfter: 8, isTextBox: true, objectName: "model-formulas" });
  y += 2.85;
  y = note("RF: as written, on LS-GBLSTSVM [1]. NAF: c_{3} = 0, the original GBLSTSVM. A doubtful ball may sit on the wrong side at almost no cost; with all m_{j} = 1 and single-point balls deleted, the two reduce to their bases.", x, y, CW, 1.0);

  y += 0.35;
  y = heading(8, "Test-set tuning flips rankings", x, y, CW);
  {
    const room = BOTTOM - y - 1.05;
    const rf = pngSize(FIG("rankflip.png"));
    const rw = Math.min(CW, room * rf.w / rf.h);
    y = figure("rankflip.png", x + (CW - rw) / 2, y + 0.05, rw, "Slope chart: average rank of eight models with test-set tuning and with CV") + 0.05;
    note("Tuned on the test set, GBLSTSVM and NAF beat SVM, TSVM and LSTSVM; tuned by CV both fall behind all three. RF stays first.", x, y, CW, 0.95);
  }

  // ---------------------------------------------------------------- column 3: results
  x = X[2];
  y = heading(9, "Test-set tuning: 1st and 2nd", x, MID, CW);
  const rowsT = [
    // printed by make_figs.py ("poster table"): ranks among these 8 models
    ["SVM", "88.5", "87.1", "86.2", "85.4", "6.4"],
    ["TSVM", "88.6", "88.2", "87.1", "85.3", "5.2"],
    ["GBSVM", "85.0", "84.9", "84.0", "83.1", "6.4"],
    ["LSTSVM", "88.2", "87.6", "86.8", "85.3", "6.2"],
    ["GBLSTSVM", "88.1", "87.9", "87.1", "85.6", "4.6"],
    ["LS-GBLSTSVM", "89.5", "89.2", "88.7", "87.4", "2.9"],
    ["NAF-GBLSTSVM (ours)", "89.5", "89.2", "88.7", "87.5", "2.5"],
    ["RF-GBLSTSVM (ours)", "89.9", "89.5", "89.0", "88.1", "1.8"],
  ];
  const hdr = ["Model", "0%", "10%", "20%", "30%", "Rank"].map((t, i) => ({
    text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, align: i ? "center" : "left" } }));
  const body8 = rowsT.map((r) => r.map((t, i) => {
    const ours = r[0].includes("(ours)");
    const col = r[0].startsWith("RF") ? HEX.accent1 : r[0].startsWith("NAF") ? PURPLE : HEX.dk1;
    return { text: t, options: { bold: ours, color: col, fill: { color: ours ? HEX.lt2 : "FFFFFF" }, align: i ? "center" : "left" } };
  }));
  s.addTable([hdr, ...body8], {
    x, y: y + 0.05, w: CW, colW: [3.75, 1.25, 1.25, 1.25, 1.25, 1.353], rowH: 0.52, fontSize: 24, fontFace: "Calibri",
    border: { type: "solid", pt: 0.75, color: "D5E4E1" }, margin: [0.03, 0.1, 0.03, 0.1], valign: "middle", objectName: "oracle-table",
  });
  y += 0.05 + (rowsT.length + 1) * 0.52 + 0.2;
  y = note("Average accuracy (%), linear, 35 datasets × 10 splits, best test score over all settings (as in GB papers); rank among the 8 = mean over 0–30% noise. RF beats every baseline at every level (Wilcoxon p < 0.01); NAF equals LS-GBLSTSVM and is 1.2–1.9 points above GBLSTSVM (p < 0.001). Gaussian kernel, RF: 91.9 / 91.1 / 90.2% at 0/10/20%.", x, y, CW, 1.95);

  y += 0.35;
  y = heading(10, "Honest 5-fold CV: best under noise", x, y, CW);
  y = figure("cv_acc.png", x, y + 0.05, CW, "Line chart: average CV accuracy against label noise for six models") + 0.1;
  y = note("Settings chosen without test labels. From 15% noise RF is the most accurate (20%: 77.8 vs 75.1 LS-GBLSTSVM, 74.4 SVM). NAF is 1.3–3.4 points above GBLSTSVM from 15% noise but below SVM and LS-GBLSTSVM. On clean data SVM leads (83.2). TSVM, GBSVM not shown.", x, y, CW, 1.7);

  // take-home box (bottom of column 3)
  y += 0.4;
  const boxY = y, boxH = BOTTOM - y;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: boxY, w: CW, h: boxH, rectRadius: 0.15, fill: { color: HEX.dk2 }, line: { color: HEX.dk2 }, objectName: "takehome-box" });
  s.addText("Take-home", { x: x + 0.4, y: boxY + 0.25, w: CW - 0.8, h: 0.75, fontSize: 40, bold: true, color: C.background1, margin: 0, isTextBox: true });
  const th = [
    "Deleting single-point balls removes wrong labels and half of the boundary.",
    "Only neighbour-based weights spot wrong labels (AUC 0.87–0.88).",
    "Proposed: NAF-GBLSTSVM (neighbour count) and RF-GBLSTSVM (radius-aware vote), 2nd and 1st of 8 with test-set tuning.",
    "Honest CV: RF is the best from 15% noise and NAF beats GBLSTSVM under noise; SVM wins on clean data.",
    "Report granular-ball models with CV: test-set tuning flips the ranking.",
  ];
  const thRuns = [];
  th.forEach((t, i) => thRuns.push({ text: t, options: { bullet: { indent: 22 }, breakLine: i < th.length - 1 } }));
  s.addText(thRuns, { x: x + 0.4, y: boxY + 1.1, w: CW - 0.8, h: boxH - 1.25, fontSize: 24, color: C.background1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true, objectName: "takehome" });

  // ---------------------------------------------------------------- footer
  s.addText([
    { text: "References  ", options: { bold: true, color: HEX.dk2 } },
    { text: "[1] M. Tanveer et al., GBLSTSVM and LS-GBLSTSVM, Pattern Recognition 170 (2026) 112021.  [2] S. Xia et al., granular-ball classifiers, Information Sciences 483 (2019).  [3] G. Lang et al., GBFTSVM, IEEE Trans. Fuzzy Systems 33 (2025).  [4] A. Quadir et al., SDAP-GBRVFL, arXiv:2609.29670.  [5] M. A. Kumar, M. Gopal, LSTSVM, Expert Systems with Applications 36 (2009).  Full report and code: github.com/Jayagna/GBLSTSVM" },
  ], { x: M, y: 45.3, w: W - 2 * M, h: 1.2, fontSize: 18, color: C.accent5, valign: "top", margin: 0, isTextBox: true, objectName: "references" });

  await pres.writeFile({ fileName: OUT });
  await fixParagraphProps(OUT);
  if (SKILL) {
    const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
    await applyTheme(OUT, THEME);
  }
  console.log("wrote", OUT);
})();
