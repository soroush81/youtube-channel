/* EXPERIMENT ONLY. Vector character rig (Lena, Mom). Nothing in the main project imports this.
   A character = data (point lists) + a pose object. draw(character, pose) returns SVG markup. */
"use strict";
const lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const mix = (p, q, t) => [lerp(p[0], q[0], t), lerp(p[1], q[1], t)];
const f1 = v => Math.round(v * 10) / 10;
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

/* ---------- curve helpers ---------- */
function sample(pts, n) {                       // Catmull-Rom through pts, n samples
  const out = [], m = pts.length - 1;
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1) * m, k = Math.min(m - 1, Math.floor(u)), t = u - k;
    const p0 = pts[Math.max(0, k - 1)], p1 = pts[k], p2 = pts[k + 1], p3 = pts[Math.min(m, k + 2)];
    const c = d => .5 * (2 * p1[d] + (p2[d] - p0[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t * t + (3 * p1[d] - p0[d] - 3 * p2[d] + p3[d]) * t * t * t);
    out.push([c(0), c(1)]);
  }
  return out;
}
function smooth(pts, closed) {                  // Catmull-Rom -> bezier path; third item 1 = sharp corner
  const n = pts.length, g = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  let d = `M${f1(pts[0][0])},${f1(pts[0][1])}`;
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    const a = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const b = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += `C${f1(a[0])},${f1(a[1])} ${f1(b[0])},${f1(b[1])} ${f1(p2[0])},${f1(p2[1])}`;
  }
  return d + (closed ? "Z" : "");
}
function cubic(a, b, c, d, n = 14) {
  return Array.from({ length: n }, (_, i) => { const t = i / (n - 1), s = 1 - t;
    return [0, 1].map(k => s * s * s * a[k] + 3 * s * s * t * b[k] + 3 * s * t * t * c[k] + t * t * t * d[k]); });
}
function ribbon(pts, width) {                   // variable-width stroke as a filled shape; width(t)
  const L = [], R = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, w = width(i / (n - 1)) / 2;
    L.push([pts[i][0] - dy / l * w, pts[i][1] + dx / l * w]); R.push([pts[i][0] + dy / l * w, pts[i][1] - dx / l * w]);
  }
  return "M" + L.concat(R.reverse()).map(p => f1(p[0]) + "," + f1(p[1])).join("L") + "Z";
}
const taper = w => t => Math.max(.6, w * Math.pow(Math.sin(Math.PI * clamp(t, .02, .98)), .7));
const P = (d, fill, x = "") => `<path d="${d}" fill="${fill}" ${x}/>`;
const ink = (pts, w, c, o = 1) => P(ribbon(sample(pts, 18), taper(w)), c, o < 1 ? `opacity="${o}"` : "");
const line = (d, c, w) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;

/* ---------- palette ---------- */
const SKIN = { base: "#F3B189", light: "#FACBA6", shade: "#D98C64", deep: "#C4754F", line: "#8F4C33", blush: "#E8795A" };
const LASH = "#20120D";

/* ---------- hair: guide curves are interpolated into many tapered locks (built once, then warped) ---------- */
function locks(guides, n, seed, colors, wmin, wmax, long = .55) {
  const r = rng(seed), G = guides.map(g => { let q = sample(g, 48);          // relax the guide so locks flow without kinks
    for (let k = 0; k < 14; k++) q = q.map((p, i) => i && i < 47 ? [(q[i - 1][0] + 2 * p[0] + q[i + 1][0]) / 4, (q[i - 1][1] + 2 * p[1] + q[i + 1][1]) / 4] : p); return q; }), out = [];
  for (let i = 0; i < n; i++) {
    const u = r() * (G.length - 1), k = Math.min(G.length - 2, Math.floor(u)), t = u - k, wob = (r() - .5) * 7, ph = r() * 6;
    const len = lerp(long, 1, r()), st = r() * (1 - len), a = Math.floor(st * 47), b = Math.min(47, Math.ceil((st + len) * 47));
    const pts = [];
    for (let j = a; j <= b; j += 3) { const p = mix(G[k][j], G[k + 1][j], t); pts.push([p[0] + Math.sin(j / 9 + ph) * wob, p[1]]); }
    if (pts.length > 4) out.push({ pts, w: lerp(wmin, wmax, r() * r()), c: colors[Math.floor(r() * colors.length)], o: lerp(.45, .95, r()) });
  }
  return out;
}
const drawLocks = (L, W) => L.map(l => P(ribbon(sample(l.pts.map(W), 30), taper(l.w)), l.c, `opacity="${l.o.toFixed(2)}"`)).join("");

/* ---------- characters ---------- */
const LENA = {
  id: "lena", pivot: [520, 960],
  hair: { base: "#432A1F", dark: "#24140D", line: "#1E110B", mids: ["#4F3326", "#583A2B", "#3A2319", "#2D1A12"], lights: ["#6E4A38", "#7D5743"] },
  face: [[520, 200], [640, 170], [740, 240], [785, 350], [797, 450], [798, 560], [787, 655], [745, 752], [692, 818], [642, 856], [600, 866], [545, 853], [470, 818], [405, 774], [362, 712], [335, 640], [330, 540], [360, 400], [430, 270]],
  neck: [[398, 740], [418, 850], [428, 940], [395, 1015], [340, 1060], [380, 1130], [500, 1160], [640, 1140], [740, 1040], [728, 1010], [668, 975], [642, 910], [640, 830]],
  chinShade: [[398, 765], [440, 850], [505, 912], [575, 938], [642, 926], [642, 830], [560, 850], [470, 815]],
  ear: [[352, 700], [322, 706], [288, 682], [258, 640], [242, 592], [262, 572], [298, 562], [330, 590], [345, 640]],
  earIn: [[275, 588], [303, 588], [312, 620], [322, 655]],
  eyes: [
    { L: [412, 518], R: [556, 535], u: [[445, 470], [545, 462]], d: [[440, 575], [545, 580]], iris: [512, 521], r: [33, 38], out: -1, crease: [[438, 488], [475, 472], [515, 470], [548, 486]] },
    { L: [662, 531], R: [774, 500], u: [[675, 458], [750, 450]], d: [[690, 575], [765, 565]], iris: [724, 512], r: [29, 36], out: 1, crease: [[668, 478], [700, 460], [735, 457], [768, 472]] }],
  brows: [[[448, 436], [482, 424], [530, 421], [568, 425]], [[674, 424], [708, 409], [752, 409], [796, 434]]], browW: 27,
  nose: [[655, 462], [643, 515], [653, 570], [677, 622], [672, 648], [634, 667]], nostril: [[588, 652], [602, 645], [618, 654]], noseTip: [640, 628],
  mouth: [[524, 716], [694, 709]], lip: [1, 1], lipC: ["#B9503B", "#D96F55", "#7E2B22"],
  cheeks: [[455, 625], [752, 612]], age: 0,
  sil: [[500, 72], [560, 57], [640, 75], [692, 116], [760, 135], [820, 200], [860, 290], [895, 390], [945, 480], [982, 560], [992, 650], [958, 765], [982, 850], [965, 940], [900, 995], [830, 992], [770, 1024], [700, 1012], [655, 960], [640, 860], [430, 900], [425, 965], [398, 1032], [335, 1066], [270, 1050], [240, 1036], [150, 1066], [85, 1010], [70, 930], [100, 850], [58, 780], [62, 700], [92, 620], [125, 550], [130, 470], [165, 350], [230, 240], [320, 150], [420, 92]],
  left: [[655, 246, 1], [590, 238], [534, 254], [508, 325], [464, 402], [400, 468], [350, 520], [338, 560], [334, 612, 1], [312, 575], [255, 570], [240, 610], [270, 665], [310, 706], [352, 702], [398, 780], [426, 890], [424, 968], [396, 1034], [335, 1066], [270, 1050], [240, 1036], [150, 1066], [85, 1010], [70, 930], [100, 850], [58, 780], [62, 700], [92, 620], [125, 550], [130, 470], [165, 350], [230, 240], [320, 150], [420, 92], [500, 72], [560, 57], [640, 75], [690, 118], [668, 180]],
  right: [[640, 100], [692, 116], [760, 135], [820, 200], [860, 290], [895, 390], [945, 480], [982, 560], [992, 650], [958, 765], [982, 850], [965, 940], [900, 995], [830, 992], [770, 1024], [700, 1012], [655, 960], [638, 870], [650, 700], [700, 500], [680, 250]],
  bang: [[650, 246, 1], [700, 251], [745, 300], [778, 385], [793, 470], [800, 590, 1], [822, 480], [830, 380], [800, 260], [740, 180], [670, 170]],
  gl: [[[668, 150], [630, 88], [545, 66], [420, 98], [290, 185], [190, 345], [142, 480], [88, 640], [72, 760], [112, 850], [85, 930], [108, 1025], [155, 1055]],
    [[662, 185], [610, 122], [540, 112], [420, 152], [310, 272], [240, 420], [190, 560], [138, 680], [135, 800], [160, 900], [150, 990], [185, 1045]],
    [[648, 220], [560, 146], [470, 192], [400, 302], [330, 410], [250, 520], [208, 640], [212, 780], [225, 900], [215, 980], [265, 1040]],
    [[650, 236], [575, 185], [520, 235], [484, 340], [410, 442], [310, 525], [238, 590], [240, 700], [280, 800], [290, 900], [270, 1000], [310, 1050]]],
  gl2: [[[246, 640], [285, 745], [318, 850], [312, 950], [290, 1040]], [[300, 700], [350, 790], [372, 880], [365, 970], [335, 1055]], [[348, 706], [396, 795], [422, 900], [418, 975], [385, 1036]]],
  hairline: [[[640, 215], [570, 178], [512, 232], [470, 345], [395, 440], [300, 528], [250, 565]], [[650, 243], [590, 236], [530, 256], [503, 328], [458, 402], [392, 468], [325, 540]]],
  gr: [[[660, 240], [712, 255], [762, 330], [795, 430], [806, 560], [790, 700], [735, 800], [672, 870], [655, 940], [692, 1000], [752, 1018]],
    [[660, 215], [740, 215], [806, 330], [845, 470], [865, 600], [855, 740], [825, 840], [805, 920], [800, 980], [790, 1015]],
    [[658, 150], [700, 124], [760, 145], [812, 212], [872, 342], [920, 475], [962, 580], [972, 680], [942, 780], [960, 870], [942, 945], [892, 988]]],
  wisps: [[[165, 340], [118, 450], [122, 560]], [[70, 680], [36, 780], [100, 868]], [[90, 860], [52, 960], [130, 1072]], [[895, 380], [940, 440], [972, 520]], [[978, 560], [1016, 660], [964, 778]], [[966, 770], [1006, 850], [955, 975], [900, 1002]], [[600, 62], [668, 72], [704, 118]]],
  top: { base: "#A99BBE", shade: "#84749C", light: "#C2B6D1", line: "#5D4A72", cuff: "#A092B6" },
};
const MOM = {
  id: "mom", pivot: [560, 1000],
  hair: { base: "#694D40", dark: "#3F2B24", line: "#33221C", mids: ["#755849", "#7F6252", "#5B4236", "#4A342B"], lights: ["#98806F", "#A9917F"] },
  face: [[690, 200], [800, 180], [885, 262], [922, 350], [936, 440], [930, 510], [917, 570], [916, 650], [902, 722], [862, 792], [806, 858], [762, 904], [716, 918], [655, 904], [562, 856], [492, 792], [450, 730], [428, 670], [400, 600], [400, 500], [470, 380], [600, 270]],
  neck: [[446, 720], [452, 800], [436, 890], [385, 965], [320, 1010], [360, 1110], [500, 1210], [640, 1210], [715, 1120], [712, 1060], [662, 1005], [680, 900]],
  chinShade: [[446, 735], [480, 850], [548, 942], [615, 985], [662, 992], [682, 900], [600, 880], [510, 815]],
  ear: [[428, 672], [402, 696], [368, 690], [336, 655], [316, 606], [313, 570], [345, 540], [392, 520], [405, 570], [412, 630]],
  earIn: [[355, 568], [384, 556], [390, 595], [402, 628]],
  eyes: [
    { L: [598, 506], R: [720, 538], u: [[625, 465], [715, 464]], d: [[625, 556], [700, 570]], iris: [682, 514], r: [29, 34], out: -1, crease: [[606, 478], [640, 460], [680, 454], [718, 472]] },
    { L: [822, 556], R: [910, 547], u: [[835, 508], [895, 503]], d: [[845, 597], [900, 600]], iris: [868, 555], r: [25, 31], out: 1, crease: [[826, 522], [848, 501], [882, 496], [910, 516]] }],
  brows: [[[590, 428], [636, 407], [700, 402], [762, 411]], [[858, 442], [888, 446], [914, 458], [936, 486]]], browW: 25,
  nose: [[838, 478], [812, 530], [815, 588], [833, 646], [822, 680], [780, 701]], nostril: [[738, 672], [753, 664], [768, 677]], noseTip: [796, 656],
  mouth: [[634, 727], [808, 757]], lip: [.82, .9], lipC: ["#B4533F", "#D4735A", "#7E2B22"],
  cheeks: [[580, 640], [884, 655]], age: 1,
  sil: [[650, 47], [740, 65], [795, 100], [860, 95], [940, 140], [1000, 200], [1045, 290], [1050, 380], [1036, 450], [1070, 530], [1076, 600], [1050, 680], [1010, 750], [1015, 850], [960, 950], [870, 1010], [760, 1028], [690, 1010], [650, 940], [450, 780], [420, 880], [430, 930], [410, 975], [340, 1002], [260, 998], [195, 965], [180, 920], [195, 900], [130, 880], [75, 820], [65, 760], [85, 700], [52, 620], [60, 530], [110, 460], [170, 420], [185, 350], [230, 280], [295, 245], [360, 165], [460, 95], [560, 60]],
  left: [[825, 250, 1], [755, 234], [706, 250], [664, 330], [592, 400], [505, 440], [455, 490], [430, 536, 1], [402, 516], [345, 530], [312, 566], [318, 612], [345, 668], [390, 698], [430, 672], [448, 740], [446, 830], [420, 885], [430, 930], [410, 975], [340, 1002], [260, 998], [195, 965], [180, 920], [195, 900], [130, 880], [75, 820], [65, 760], [85, 700], [52, 620], [60, 530], [110, 460], [170, 420], [185, 350], [230, 280], [295, 245], [360, 165], [460, 95], [560, 60], [650, 47], [740, 65], [795, 100], [835, 170]],
  right: [[790, 98], [860, 95], [940, 140], [1000, 200], [1045, 290], [1050, 380], [1036, 450], [1070, 530], [1076, 600], [1050, 680], [1010, 750], [1015, 850], [960, 950], [870, 1010], [760, 1028], [690, 1010], [650, 940], [700, 700], [800, 500], [800, 250]],
  bang: [[815, 250, 1], [868, 262], [905, 315], [928, 400], [937, 490], [932, 560, 1], [958, 470], [965, 370], [935, 260], [880, 190], [830, 175]],
  gl: [[[838, 165], [790, 98], [720, 66], [620, 56], [470, 98], [350, 182], [250, 285], [188, 370], [112, 465], [66, 560], [66, 650], [94, 710], [80, 790], [130, 868], [205, 895]],
    [[832, 200], [790, 128], [740, 105], [600, 112], [460, 182], [340, 290], [230, 380], [135, 490], [105, 600], [132, 700], [135, 800], [205, 872], [260, 890]],
    [[826, 222], [750, 136], [650, 162], [540, 270], [420, 360], [290, 412], [195, 490], [160, 600], [185, 700], [215, 790], [280, 850], [350, 850]],
    [[828, 240], [762, 168], [700, 232], [640, 332], [520, 420], [400, 452], [300, 505], [240, 590], [235, 700], [275, 785], [350, 825], [425, 790]]],
  gl2: [[[325, 640], [300, 730], [350, 790], [430, 760]], [[290, 620], [262, 740], [320, 830], [435, 812]], [[215, 880], [225, 945], [300, 985], [385, 965], [415, 900]], [[260, 880], [275, 930], [320, 950], [365, 925], [372, 880]]],
  hairline: [[[822, 225], [750, 160], [690, 235], [630, 335], [515, 412], [400, 436], [320, 480]], [[822, 246], [755, 232], [703, 250], [660, 330], [588, 398], [500, 438], [430, 470], [350, 512]]],
  gr: [[[835, 245], [890, 258], [935, 330], [950, 440], [940, 560], [930, 700], [870, 820], [790, 900], [710, 940], [740, 1005]],
    [[835, 215], [920, 220], [985, 320], [990, 430], [1005, 540], [1000, 660], [945, 780], [930, 880], [860, 960], [790, 1015]],
    [[822, 140], [858, 104], [920, 132], [985, 195], [1036, 300], [1028, 430], [1058, 540], [1060, 620], [1005, 740], [1002, 850], [950, 945], [860, 1005]]],
  wisps: [[[292, 240], [200, 290], [168, 420]], [[165, 415], [70, 470], [42, 600]], [[80, 700], [46, 780], [110, 888]], [[935, 134], [1010, 190], [1060, 300]], [[1040, 440], [1084, 530], [1084, 620]], [[190, 965], [168, 930], [176, 905]]],
  top: { base: "#9BAA91", shade: "#75856C", light: "#B4C0A9", line: "#4F5D49", cuff: "#92A188" }, shirt: { base: "#F6E6D3", shade: "#DFC6AC", line: "#B79A80" },
};
for (const C of [LENA, MOM]) {
  const h = C.hair, s = C.id === "lena" ? 11 : 47;
  C.L = [...locks(C.gl, 46, s, h.mids, 26, 74, .6), ...locks(C.gl, 15, s + 1, h.lights, 5, 20, .3), ...locks(C.gl, 15, s + 2, [h.dark], 4, 12, .4)];
  C.L2 = [...locks(C.gl2, 13, s + 3, h.mids, 20, 50, .75), ...locks(C.gl2, 6, s + 4, h.lights, 5, 14, .4), ...locks(C.gl2, 6, s + 5, [h.dark], 5, 12, .5)];
  C.H = [...locks(C.hairline, 9, s + 6, h.mids.slice(0, 2).concat(h.lights[0]), 12, 30, .8), ...locks(C.hairline, 6, s + 7, [h.dark], 4, 8, .6)];
  C.R = [...locks(C.gr, 36, s + 8, h.mids, 24, 62, .65), ...locks(C.gr, 9, s + 9, h.lights, 5, 15, .3), ...locks(C.gr, 10, s + 10, [h.dark], 5, 14, .4)];
}

const NEUTRAL = { blink: 0, gx: 0, gy: 0, browIn: 0, browUp: 0, smile: .25, open: 0, narrow: 0, squint: 0, press: 0, yaw: 0, pitch: 0, tilt: 0, sway: 0, breath: 0 };

/* ---------- face ---------- */
function eye(C, e, s, i, uid) {
  const near = i === 0, sh = [s.yaw * 14, s.pitch * 16], T = p => [p[0] + sh[0], p[1] + sh[1]];
  const lid = clamp(s.blink + (1 - s.blink) * (.07 + clamp(s.gy, 0, 1) * .42 + s.squint * .2));
  const L = T(e.L), R = T(e.R), d = e.d.map(T), up = e.u.map(T);
  const sq = s.squint * 11, dd = d.map(p => [p[0], p[1] - sq]);
  const close = d.map(p => [p[0], p[1] - 14]);
  const u = up.map((p, k) => mix(p, close[k], lid));
  const U = cubic(L, u[0], u[1], R), D = cubic(L, dd[0], dd[1], R);
  const shape = "M" + U.concat([...D].reverse()).map(p => f1(p[0]) + "," + f1(p[1])).join("L") + "Z";
  const ix = e.iris[0] + sh[0] + s.gx * (near ? 21 : 17), iy = e.iris[1] + sh[1] + s.gy * (s.gy > 0 ? 25 : 22) * (1 - s.blink) + s.blink * 22;
  const id = `e${uid}${i}`; let o = "";
  // lid skin: soft tone where the lid has come down
  if (lid > .12) o += P(`M${[...cubic(L, up[0], up[1], R)].map(p => f1(p[0]) + "," + f1(p[1])).join("L")}L${[...U].reverse().map(p => f1(p[0]) + "," + f1(p[1])).join("L")}Z`, "#E9A07A", `opacity="${f1(lid * .75)}"`);
  if (lid < .93) {
    o += `<clipPath id="${id}"><path d="${shape}"/></clipPath>` + P(shape, "#FBF3EC") + `<g clip-path="url(#${id})">`
      + `<ellipse cx="${f1(ix)}" cy="${f1(iy)}" rx="${e.r[0]}" ry="${e.r[1]}" fill="url(#iris)"/>`
      + `<ellipse cx="${f1(ix)}" cy="${f1(iy)}" rx="${e.r[0] - 1.5}" ry="${e.r[1] - 1.5}" fill="none" stroke="#24130C" stroke-width="4"/>`
      + `<ellipse cx="${f1(ix)}" cy="${f1(iy - 1)}" rx="${e.r[0] * .5}" ry="${e.r[1] * .52}" fill="#150A06"/>`
      + P(ribbon(U.map(p => [p[0], p[1] + 9]), () => 20), "#5A3A2C", 'opacity=".28"')
      + `<ellipse cx="${f1(ix - e.r[0] * .34)}" cy="${f1(iy - e.r[1] * .36)}" rx="${e.r[0] * .24}" ry="${e.r[1] * .25}" fill="#fff"/>`
      + `<circle cx="${f1(ix + e.r[0] * .38)}" cy="${f1(iy + e.r[1] * .42)}" r="3.6" fill="#fff" opacity=".55"/></g>`;
  }
  // lash line with wing, lower lid, crease
  const lash = near ? U : U;
  o += P(ribbon(lash, t => { const q = near ? 1 - t : t; return 5 + 11 * Math.sin(Math.PI * clamp(q * .78 + .1)) * (C.age ? .88 : 1); }), LASH);
  const k = near ? L : R, m = near ? -1 : 1;
  o += P(smooth([[k[0] - m * 20, k[1] - 14 + lid * 8], [k[0] + m * 6, k[1] - 8 + lid * 5], [k[0] + m * 25, k[1] - 17 + lid * 14, 1], [k[0] + m * 8, k[1] + 3], [k[0] - m * 10, k[1] + 1]], true), LASH);
  o += ink(D.filter((_, j) => j > 2 && j < 12).map(p => [p[0], p[1] + 3]), 3.6, SKIN.line, .55);
  o += ink(e.crease.map(T).map(p => [p[0], p[1] + lid * 15 - s.browUp * 4]), C.age ? 5 : 4, SKIN.line, .6);
  if (C.age) { const c = near ? [L[0] - 26, L[1] + 14] : [R[0] + 6, R[1] + 24];
    if (near) o += ink([c, [c[0] - 14, c[1] + 6], [c[0] - 26, c[1] + 16]], 3, SKIN.line, .25 + s.smile * .3) + ink([[c[0] + 2, c[1] - 10], [c[0] - 14, c[1] - 10], [c[0] - 28, c[1] - 6]], 3, SKIN.line, .2 + s.smile * .3);
    o += ink([[lerp(L[0], R[0], .25), D[7][1] + 17], [lerp(L[0], R[0], .55), D[7][1] + 23], [lerp(L[0], R[0], .9), D[7][1] + 14]], 3, SKIN.line, .38); }
  return o;
}
function brow(C, b, s, i) {
  const inner = i === 0 ? t => t : t => 1 - t, n = b.length - 1;
  const pts = b.map((p, k) => { const q = inner(k / n); return [p[0] + s.yaw * 15 - (i ? 1 : -1) * s.browIn * 3 * q, p[1] + s.pitch * 14 - s.browUp * 20 - s.browIn * (30 * q * q - 5) + s.squint * 2]; });
  return P(ribbon(sample(pts, 20), t => { const q = inner(t); return C.browW * (q < .5 ? lerp(.22, 1, Math.pow(q * 2, .8)) : lerp(1, q > .96 ? .78 : .98, (q - .5) * 2)); }), C.id === "lena" ? "#2F1A11" : "#44291E", 'stroke-linejoin="round" stroke="' + (C.id === "lena" ? "#2F1A11" : "#44291E") + '" stroke-width="3"');
}
function mouth(C, s, uid) {
  const sh = [s.yaw * 17, s.pitch * 14], sm = s.smile;
  let [a, b] = C.mouth.map(p => [p[0] + sh[0], p[1] + sh[1]]);
  const wd = (sm - .25) * 13 - s.narrow * 30, ax = (b[0] - a[0]), ay = (b[1] - a[1]), l = Math.hypot(ax, ay), ux = ax / l, uy = ay / l;
  const lift = (sm - .25) * 19;
  a = [a[0] - ux * wd, a[1] - uy * wd - lift]; b = [b[0] + ux * wd * .7, b[1] + uy * wd * .7 - lift * .85];
  const o = s.open, A = (u, v) => { const c = 4 * u * (1 - u) * (6 + sm * 17); return [a[0] + (b[0] - a[0]) * u - uy * (v + c) * 1, a[1] + (b[1] - a[1]) * u + ux * (v + c)]; };
  const pr = 1 - s.press * .45, ul = C.lip[0] * pr, ll = C.lip[1] * pr;
  const topL = [A(0, 0), A(.18, -11 * ul - o * 3), A(.42, -24 * ul - o * 7), A(.54, -19 * ul - o * 6), A(.66, -24 * ul - o * 7), A(.85, -11 * ul - o * 3), A(1, 0)];
  const inU = [A(0, 0), A(.25, 1 - o * 3), A(.5, 3 - o * 4), A(.75, 1 - o * 3), A(1, 0)];
  const inD = [A(0, 0), A(.25, 1 + o * 38), A(.5, 3 + o * 52), A(.75, 1 + o * 38), A(1, 0)];
  const low = [A(.06, 2 + o * 8), A(.25, 25 * ll + o * 47), A(.5, 41 * ll + o * 62), A(.74, 28 * ll + o * 47), A(.94, 2 + o * 8)];
  const S = p => sample(p, 22), poly = (p, q) => "M" + S(p).concat(S(q).reverse()).map(v => f1(v[0]) + "," + f1(v[1])).join("L") + "Z";
  let g = P(poly(topL, inU), C.lipC[0]) + P(poly(inD, low), C.lipC[1]);
  if (o > .03) g += `<clipPath id="m${uid}"><path d="${poly(inU, inD)}"/></clipPath>` + P(poly(inU, inD), "#5B1C17") + `<g clip-path="url(#m${uid})">`
    + `<ellipse cx="${f1(A(.5, 0)[0])}" cy="${f1(A(.5, 20 + o * 48)[1])}" rx="46" ry="${f1(12 + o * 14)}" fill="#C9604F"/>`
    + P(poly([A(.1, -20), A(.5, -20), A(.9, -20)], [A(.1, 3 + o * 5), A(.5, 6 + o * 12), A(.9, 3 + o * 5)]), "#FCF4EC") + "</g>";
  g += ink([A(.22, -4 - o * 4 + 1), A(.42, -13 * ul - o * 6), A(.55, -11 * ul - o * 5)], 4, "#D27A63", .5);
  g += ink([A(.38, 22 * ll + o * 54), A(.52, 25 * ll + o * 57), A(.66, 22 * ll + o * 53)], 8, "#F2A58C", .6);
  g += ink([A(-.02, -2), ...S(inU).slice(2, -2), A(1.02, -2)], o > .05 ? 5 : 6.5, C.lipC[2]);
  g += ink([A(-.045, -9), A(-.03, 0), A(.0, 7)], 4, SKIN.line, .3 + clamp(sm) * .4);
  g += ink([A(.34, 56 + o * 58), A(.5, 60 + o * 60), A(.66, 55 + o * 58)], 4.5, SKIN.shade, .75);
  if (C.age) g += ink([A(-.14, 22), A(-.165, -4), A(-.1, -34), A(.1, -56)], 5, SKIN.line, .32 + clamp(sm) * .3);
  else if (sm > .5) g += ink([A(-.09, -16), A(-.1, 0), A(-.06, 14)], 4, SKIN.line, (sm - .5) * .8);
  return g;
}
function faceFill(C, s, uid) {
  const jaw = C.face.map(p => { const k = clamp((p[1] - 720) / 150); return [p[0], p[1] + k * s.open * 26 + s.pitch * 6 * k]; }), d = smooth(jaw, true);
  const y = s.yaw * 10, py = s.pitch * 12, bl = C.cheeks.map((c, i) => `<ellipse cx="${c[0] + y}" cy="${c[1] + py - s.smile * 6}" rx="${i ? 52 : 98}" ry="66" fill="url(#blush)"/>`).join("");
  return `<clipPath id="f${uid}"><path d="${d}"/></clipPath>` + P(d, "url(#skinG)", `stroke="${SKIN.line}" stroke-width="4.5"`)
    + `<g clip-path="url(#f${uid})">${bl}`
    + P(ribbon(sample([...C.hairline[1]].map(p => [p[0] + 14, p[1] + 16]), 24), t => 46), "#B9653F", 'opacity=".45" filter="url(#b14)"')            // hair casts a soft shadow
    + P(ribbon(sample(C.bang.slice(1, 6), 20), () => 34), "#B9653F", 'opacity=".4" filter="url(#b14)"')
    + `<ellipse cx="${C.noseTip[0] - 60 + y}" cy="${C.noseTip[1] - 300}" rx="105" ry="75" fill="#FFDDBB" opacity=".45" filter="url(#b22)"/></g>`;
}
function noseDraw(C, s) {
  const T = p => [p[0] + s.yaw * 22, p[1] + s.pitch * 18], n = C.nose.map(T), q = T(C.noseTip);
  return P(smooth([n[1], n[2], n[3], n[4], n[5], [q[0] - 46, q[1] + 26], [q[0] - 18, q[1] - 20]], true), SKIN.shade, 'opacity=".28" filter="url(#b8)"')
    + ink(n, 6, SKIN.line, .85) + ink(C.nostril.map(T), 7, SKIN.line, .9)
    + ink([[q[0] - 58, q[1] + 2], [q[0] - 64, q[1] + 16], [q[0] - 54, q[1] + 27]], 4, SKIN.line, .4)
    + `<ellipse cx="${q[0] - 4}" cy="${q[1] - 6}" rx="13" ry="9" fill="#FFE3C8" opacity=".75" filter="url(#b3)"/>`;
}

/* ---------- arms and hands ---------- */
// Phone held upright, back of the phone to camera. Drawn around the wrist (0,0); hand units.
const HK = .66, D2 = ps => ps.map(p => [(p[0] - 395) * HK, (p[1] - 960) * HK, p[2]]);
const PHONE = (cx, cy, rot, w, h, glow) => `<g transform="translate(${cx} ${cy}) rotate(${rot})"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="30" fill="#14161C" stroke="#0B0C10" stroke-width="4"/>`
  + `<rect x="${-w / 2 + 6}" y="${-h / 2 + 5}" width="${w - 12}" height="${h - 10}" rx="25" fill="url(#phoneG)"/><path d="M${-w / 2 + 7},${h / 2 - 50}V${-h / 2 + 32}q2,-24 26,-26H${w / 2 - 34}" fill="none" stroke="#6E7C94" stroke-width="4" stroke-linecap="round" opacity=".8"/>`
  + `<rect x="${-w / 2 + 20}" y="${-h / 2 + 22}" width="86" height="88" rx="24" fill="#303645"/><circle cx="${-w / 2 + 46}" cy="${-h / 2 + 47}" r="17" fill="#0A0B0E"/><circle cx="${-w / 2 + 46}" cy="${-h / 2 + 86}" r="17" fill="#0A0B0E"/><circle cx="${-w / 2 + 42}" cy="${-h / 2 + 42}" r="5" fill="#53617B"/><circle cx="${-w / 2 + 84}" cy="${-h / 2 + 46}" r="7" fill="#F4EDE0"/></g>`;
const HANDS = {
  hold(s) {                                      // s.f: finger tap 0..1
    const f = (s.tap || 0) * 14;
    const thumb = D2([[455, 640], [478, 540], [496, 430], [512, 378], [534, 420], [534, 540], [545, 660], [500, 760]]);
    const h = D2([[352, 1020], [322, 992], [298, 955], [288, 895], [300, 820], [296, 788], [222, 744], [130, 733], [102, 706], [128, 687], [262, 685], [330, 706], [372, 722, 1], [282, 663], [200, 657], [112, 650], [90, 628], [118, 606], [220, 592], [312, 592], [352, 612], [400, 642, 1], [368, 592], [326, 555], [240, 531 - f], [182, 514 - f], [164, 488 - f], [196, 467 - f], [290, 474 - f * .5], [372, 490], [450, 556], [522, 622], [543, 655], [534, 760], [508, 865], [500, 935], [500, 985], [440, 1030]]);
    return { under: thumb, phone: PHONE((305 - 395) * HK, (490 - 960) * HK, 5.5, 250, 452), over: h,
      lines: [[[372, 722], [402, 738]], [[400, 642], [436, 652]], [[296, 790], [318, 806], [324, 830]], [[522, 624], [478, 582]]].map(D2),
      nails: [[186, 482 - f, -4], [112, 624, 0], [122, 704, 0]].map(n => [(n[0] - 395) * HK, (n[1] - 960) * HK, n[2]]), shade: D2([[300, 830], [340, 860], [400, 1000], [350, 1100], [290, 960]]) };
  },
  ear() {                                        // phone at the far ear; wrist at (0,0)
    const E = ps => ps.map(p => [(p[0] - 318) * .857, (p[1] - 905) * .857, p[2]]);
    const palm = E([[268, 985], [240, 935], [180, 880], [142, 815], [128, 700], [124, 610], [200, 600], [330, 520], [392, 430], [300, 398], [294, 366], [318, 340], [350, 348], [412, 392], [446, 450], [462, 538], [440, 640], [412, 760], [392, 890], [394, 950], [350, 1000]]);
    const fingers = E([[462, 545], [446, 452], [420, 420], [370, 392], [318, 362], [296, 366], [300, 394], [336, 420], [372, 440], [340, 455], [314, 466], [320, 492], [350, 505], [384, 520], [402, 560], [396, 640], [440, 640]]);
    const ph = E([[262, 180], [300, 210], [330, 330], [386, 520], [384, 560], [262, 790], [238, 810], [212, 800], [120, 640], [100, 400], [180, 200]]);
    const pl = E([[372, 530], [368, 565], [262, 760], [240, 790]]);
    return { under: palm, phone: P(smooth(ph, true), "#17181D", 'stroke="#0B0C10" stroke-width="4"') + ink(pl, 17, "#3C4860") + ink(pl, 5, "#7888A2", .8), over: fingers, open: true,
      lines: [E([[262, 805], [256, 850], [280, 892]]), E([[372, 440], [420, 470], [448, 500]]), E([[396, 560], [404, 590], [392, 620]])], nails: [[-9, -462, 25], [6, -372, 25]], shade: E([[150, 820], [200, 860], [270, 960], [262, 1060], [238, 935]]) };
  },
  chin() {                                       // loosely curled hand, index resting along the jaw; wrist at (0,0), pointing up
    const h = [[-34, 30], [-58, 0], [-76, -70], [-86, -140], [-62, -196], [-18, -222], [34, -262], [92, -318], [136, -350], [160, -338], [156, -308], [112, -256], [74, -206], [112, -212], [142, -196], [140, -170], [118, -160], [132, -142], [126, -112], [104, -104], [110, -84], [98, -58], [72, -48], [60, -14], [54, 6], [30, 30]];
    return { under: null, phone: "", over: h, lines: [[[74, -206], [44, -186], [20, -176]], [[118, -160], [80, -158], [54, -146]], [[104, -104], [74, -106], [52, -98]], [[-18, -222], [2, -196], [6, -170]]], nails: [[146, -336, -48]], shade: [[-62, 60], [-64, 0], [-80, -90], [-40, -60], [-30, 60]] };
  },
  rest() {                                       // relaxed open hand; wrist at (0,0), pointing up (rotate for use)
    const h = [[-40, 34], [-58, 0], [-66, -60], [-98, -112], [-112, -150], [-96, -164], [-70, -140], [-46, -120], [-52, -190], [-50, -262], [-32, -276], [-16, -258], [-12, -196], [-6, -280], [8, -300], [26, -284], [26, -198], [38, -270], [54, -284], [68, -266], [60, -184], [74, -232], [90, -238], [98, -218], [84, -120], [66, -50], [60, 0], [36, 34]];
    return { under: null, phone: "", over: h, lines: [[[-12, -196], [-10, -168]], [[26, -198], [24, -170]], [[60, -184], [54, -160]]], nails: [], shade: [[-58, 60], [-56, 0], [-66, -60], [-34, -50], [-26, 60]] };
  },
};
function limb(a, b, ra, rb) {                    // rounded tapered segment
  const th = Math.atan2(b[1] - a[1], b[0] - a[0]), al = Math.acos(clamp((ra - rb) / (Math.hypot(b[0] - a[0], b[1] - a[1]) || 1), -1, 1));
  const q = (c, r, t) => `${f1(c[0] + Math.cos(t) * r)},${f1(c[1] + Math.sin(t) * r)}`;
  return `M${q(a, ra, th + al)}A${ra},${ra} 0 0 1 ${q(a, ra, th - al)}L${q(b, rb, th - al)}A${rb},${rb} 0 0 1 ${q(b, rb, th + al)}Z`;
}
/* arm = shoulder S, elbow E, wrist W (all free points), a hand pose drawn around the wrist, optional second pose to blend to */
function arm(C, a, uid) {
  const c = C.top, w = (a.w || [220, 205, 160]).map(v => v / 2), cuff = a.cuff ?? .58, k = a.flip ? -1 : 1, hs = a.scale || 1;
  const dir = Math.atan2(a.W[1] - a.E[1], a.W[0] - a.E[0]), len = Math.hypot(a.W[0] - a.E[0], a.W[1] - a.E[1]), K = mix(a.E, a.W, cuff);
  const at = d => [a.E[0] + Math.cos(dir) * d, a.E[1] + Math.sin(dir) * d], st = `stroke="${SKIN.line}" stroke-width="9" stroke-linejoin="round"`;
  const fore = limb(at(len * cuff - 30), at(len - 4), w[2] * .84, 65), forePatch = limb(at(len * cuff - 30), at(len - 14), w[2] * .84, 64);
  const one = (name, op, rot) => {
    const h = HANDS[name](a), tr = `transform="translate(${f1(a.W[0])} ${f1(a.W[1])}) rotate(${f1(rot)}) scale(${k * hs} ${hs})" opacity="${f1(op * 100) / 100}"`, od = smooth(h.over, true), un = h.under && smooth(h.under, true);
    return { back: `<g ${tr}>${un ? P(un, SKIN.base, st) : ""}</g>`, front: `<g ${tr}>` + (un ? P(un, h.open ? SKIN.base : "#E9A27A") : "") + (h.open ? P(smooth(h.shade, true), SKIN.shade, 'opacity=".45" filter="url(#b8)"') : "") + h.phone + (h.open ? P(od, SKIN.base, `stroke="${SKIN.line}" stroke-width="4"`) : P(od, SKIN.base, st) + P(od, "url(#handG)") + P(smooth(h.shade, true), SKIN.shade, 'opacity=".45" filter="url(#b8)"'))
      + h.lines.map(l => ink(l, 5, SKIN.line, .75)).join("") + h.nails.map(n => `<ellipse transform="translate(${n[0]} ${n[1]}) rotate(${n[2]})" rx="12" ry="7.5" fill="#F9CDB4" stroke="#D48F70" stroke-width="1.5"/>`).join("") + "</g>" };
  };
  const bl = a.blend || 0, H = bl <= 0 ? [one(a.hand, 1, a.rot)] : bl >= 1 ? [one(a.hand2, 1, a.rot2)] : [one(a.hand, 1 - bl * bl, a.rot), one(a.hand2, bl, a.rot2)];
  const cp = `clip-path="url(#cf${uid})"`, handArt = `<clipPath id="cf${uid}"><rect transform="translate(${f1(K[0])} ${f1(K[1])}) rotate(${f1(dir * 57.29578)})" x="${f1(w[2] * .55 + 20)}" y="-400" width="1600" height="800"/></clipPath>` + P(fore, SKIN.base, st + cp) + H.map(h => h.back).join("") + P(fore, SKIN.base, cp) + H.map(h => h.front).join("") + P(forePatch, SKIN.base, cp)
    + `<clipPath id="fa${uid}"><path d="${forePatch}"/></clipPath><g ${cp}><g clip-path="url(#fa${uid})">` + P(ribbon([at(len * cuff - 20).map((v, i) => v - (i ? 0 : 40)), at(len).map((v, i) => v - (i ? 0 : 52))], () => 56), SKIN.shade, 'opacity=".4" filter="url(#b14)"')
    + `<g transform="translate(${f1(K[0])} ${f1(K[1])}) rotate(${f1(dir * 57.29578)})"><rect x="${f1(w[2] * .55 + 10)}" y="-120" width="60" height="240" fill="${SKIN.deep}" opacity=".5" filter="url(#b14)"/></g></g></g>`;
  let g = "";
  // sleeve: two rounded segments drawn as one silhouette; the shoulder end fades into the torso
  const up = limb(a.S, a.E, w[0], w[1]), lo = limb(a.E, K, w[1] * .98, w[2]), id = `s${uid}`, ln = `stroke="${c.line}" stroke-width="9" stroke-linejoin="round"`;
  const F = mix(a.S, a.E, .02), G = mix(a.S, a.E, .42), ud = Math.atan2(a.E[1] - a.S[1], a.E[0] - a.S[0]), sd = a.side || 1;
  g += `<linearGradient id="g${id}" gradientUnits="userSpaceOnUse" x1="${f1(F[0])}" y1="${f1(F[1])}" x2="${f1(G[0])}" y2="${f1(G[1])}"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>`
    + `<mask id="m${id}" maskUnits="userSpaceOnUse" x="-900" y="-200" width="3200" height="4200"><rect x="-900" y="-200" width="3200" height="4200" fill="url(#g${id})"/></mask>`
    + `<clipPath id="${id}"><path d="${up}"/><path d="${lo}"/></clipPath><clipPath id="l${id}"><path d="${lo}"/></clipPath><clipPath id="ue${id}"><path d="${limb(mix(a.S, a.E, .8), a.E, w[1], w[1])}"/></clipPath><clipPath id="c${id}"><path d="${limb(mix(a.E, K, .35), at(len * cuff + 90), w[2] * 1.25, w[2] * 1.25)}"/></clipPath>`;
  const off = (p, th, d) => [p[0] + Math.cos(th) * d, p[1] + Math.sin(th) * d];
  g += `<g mask="url(#m${id})">` + P(up, c.base, ln) + P(up, c.base) + "</g>" + P(lo, c.base, ln) + `<g mask="url(#m${id})">` + P(up, c.base) + "</g>" + P(lo, c.base);
  g += `<g mask="url(#m${id})"><g clip-path="url(#${id})">` + P(ribbon([off(a.S, ud + 1.57, w[0] * .75 * sd), off(a.E, ud + 1.57, w[1] * .75 * sd)], () => 80), c.shade, 'opacity=".6" filter="url(#b22)"')
    + P(ribbon([off(a.S, ud - 1.57, w[0] * .45 * sd), off(a.E, ud - 1.57, w[1] * .45 * sd)], () => 60), c.light, 'opacity=".55" filter="url(#b22)"') + "</g></g>";
  const fold = Math.atan2(Math.sin(dir) - Math.sin(ud), Math.cos(dir) - Math.cos(ud));  // inside of the elbow bend
  g += `<g clip-path="url(#l${id})">` + P(ribbon([off(a.E, dir + 1.57, w[1] * .7), off(K, dir + 1.57, w[2] * .8)], () => 60), c.shade, 'opacity=".5" filter="url(#b14)"') + "</g>";
  const e = d => off(a.E, fold, d), t2 = fold + 1.57;
  g += `<g clip-path="url(#${id})">` + P(ribbon([off(e(w[1] * .95), t2, -60), off(e(w[1] * .95), t2, 60)], () => 60), c.shade, 'opacity=".7" filter="url(#b14)"')
    + ink([e(w[1] * 1.25), e(w[1] * .55), off(e(w[1] * .05), t2, 26)], 10, c.line, .6) + ink([off(e(w[1] * 1.0), t2, -34), off(e(w[1] * .3), t2, -44), off(e(-w[1] * .3), t2, -34)], 8, c.line, .42)
    + ink([off(e(w[1] * .9), t2, 40), off(e(w[1] * .3), t2, 60), off(e(-w[1] * .2), t2, 62)], 7, c.line, .38)
    + ink([off(mix(a.S, a.E, .5), ud + 1.57, 20), off(mix(a.S, a.E, .68), ud + 1.57, 4), off(mix(a.S, a.E, .85), ud + 1.57, 18)], 7, c.line, .28) + "</g>";
  g += handArt;
  const c0 = off(K, dir, w[2] * .55), c1 = off(K, dir, w[2] * .55 + 52), nx = -Math.sin(dir), ny = Math.cos(dir), pt = (p, r) => [p[0] + nx * r, p[1] + ny * r];
  g += P(smooth([[...pt(c0, w[2] * .9), 1], [...pt(c1, w[2] * .9), 1], off(pt(c1, 0), dir, 12), [...pt(c1, -w[2] * .9), 1], [...pt(c0, -w[2] * .9), 1], off(pt(c0, 0), dir, 6)], true), c.cuff, `stroke="${c.line}" stroke-width="5" stroke-linejoin="round"`);
  for (let i = -3; i <= 3; i++) { const p = pt(c0, i * w[2] * .23), q = off(p, dir, 44); g += line(`M${f1(p[0] + Math.cos(dir) * 14)},${f1(p[1] + Math.sin(dir) * 14)}L${f1(q[0])},${f1(q[1])}`, c.line, 2.6).replace("/>", ' opacity=".42"/>'); }
  return g;
}

/* ---------- torsos ---------- */
function torso(C, s, uid) {
  const c = C.top, b = -s.breath * 6, B = ps => ps.map(p => [p[0], p[1] + b, p[2]]);
  if (C.id === "lena") {
    const body = B([[352, 1050, 1], [240, 1062], [90, 1092], [-30, 1168], [-88, 1300], [-80, 1600], [-40, 2000], [-40, 2700, 1], [950, 2700, 1], [930, 2000], [950, 1600], [975, 1330], [950, 1180], [880, 1080], [790, 1032], [728, 1008, 1], [690, 1062], [610, 1092], [520, 1101], [430, 1088]]);
    const d = smooth(body, true), id = `t${uid}`;
    return `<clipPath id="${id}"><path d="${d}"/></clipPath>` + P(d, c.base, `stroke="${c.line}" stroke-width="5"`) + `<g clip-path="url(#${id})">`
      + P(smooth(B([[250, 1040], [420, 1180], [640, 1170], [800, 1040], [840, 1180], [600, 1330], [300, 1290]]), true), c.shade, 'opacity=".45" filter="url(#b22)"')
      + P(smooth(B([[160, 1700], [420, 1900], [700, 1780], [880, 1500], [950, 1700], [900, 2700], [0, 2700]]), true), c.shade, 'opacity=".55" filter="url(#b40)"')
      + `<ellipse cx="380" cy="${1470 + b}" rx="210" ry="200" fill="${c.light}" opacity=".3" filter="url(#b40)"/><ellipse cx="900" cy="${1130 + b}" rx="90" ry="60" fill="${c.light}" opacity=".7" filter="url(#b40)"/>`
      + ink(B([[190, 1330], [235, 1500], [215, 1720]]), 11, c.line, .35) + ink(B([[250, 1440], [300, 1660], [270, 1900]]), 9, c.line, .28) + ink(B([[830, 1330], [790, 1480], [800, 1700]]), 10, c.line, .33) + ink(B([[330, 2000], [500, 1930], [700, 1960]]), 9, c.line, .28) + "</g>"
      + P(smooth(B([[352, 1050, 1], [430, 1088], [520, 1101], [610, 1092], [690, 1062], [728, 1008, 1], [772, 1024, 1], [735, 1098], [630, 1142], [520, 1152], [400, 1136], [300, 1062, 1]]), true), c.cuff, `stroke="${c.line}" stroke-width="4"`)
      + [.12, .22, .32, .42, .52, .62, .72, .82, .9].map(t => { const u = sample(B([[352, 1050], [430, 1088], [520, 1101], [610, 1092], [690, 1062], [728, 1008]]), 60)[Math.round(t * 59)], v = sample(B([[300, 1062], [400, 1136], [520, 1152], [630, 1142], [735, 1098], [772, 1024]]), 60)[Math.round(t * 59)]; return line(`M${f1(lerp(u[0], v[0], .18))},${f1(lerp(u[1], v[1], .18))}L${f1(lerp(u[0], v[0], .85))},${f1(lerp(u[1], v[1], .85))}`, c.line, 2.4).replace("/>", ' opacity=".35"/>'); }).join("");
  }
  const h = C.shirt, sh = B([[335, 1030, 1], [372, 1084], [470, 1150], [590, 1180], [672, 1152], [706, 1082], [730, 1030, 1], [860, 1500], [880, 2700, 1], [430, 2700, 1], [380, 1600]]);
  const left = B([[338, 1002, 1], [240, 1008], [90, 1050], [-50, 1128], [-120, 1270], [-120, 1600], [-90, 2000], [-90, 2700, 1], [560, 2700, 1], [548, 2100], [505, 1560], [452, 1290], [398, 1115]]);
  const right = B([[660, 1003, 1], [760, 1034], [880, 1058], [980, 1112], [1040, 1230], [1050, 1500], [1020, 2000], [1030, 2700, 1], [800, 2700, 1], [806, 2100], [786, 1560], [750, 1290], [706, 1092]]);
  const half = (p, i, extra) => { const d = smooth(p, true), id = `t${uid}${i}`; return P(d, c.shade, 'opacity=".5" filter="url(#b14)" transform="translate(16 8)"') + `<clipPath id="${id}"><path d="${d}"/></clipPath>` + P(d, c.base, `stroke="${c.line}" stroke-width="5"`) + `<g clip-path="url(#${id})">${extra}</g>`; };
  return P(smooth(sh, true), h.base, `stroke="${h.line}" stroke-width="4"`)
    + `<clipPath id="sh${uid}"><path d="${smooth(sh, true)}"/></clipPath><g clip-path="url(#sh${uid})">` + ink(B([[395, 1140], [480, 1200], [592, 1228], [690, 1196], [722, 1130]]), 5, h.line, .7) + P(smooth(B([[460, 1500], [620, 1620], [800, 1500], [820, 2700], [480, 2700]]), true), h.shade, 'opacity=".55" filter="url(#b40)"') + ink(B([[560, 1500], [620, 1700], [600, 1950]]), 8, h.line, .4) + ink(B([[720, 1420], [690, 1600], [700, 1800]]), 7, h.line, .35) + "</g>"
    + half(left, "a", P(smooth(B([[-120, 1500], [100, 1650], [200, 2000], [180, 2700], [-140, 2700]]), true), c.shade, 'opacity=".6" filter="url(#b40)"') + `<ellipse cx="200" cy="${1300 + b}" rx="170" ry="190" fill="${c.light}" opacity=".35" filter="url(#b40)"/>` + ink(B([[250, 1010], [340, 1210], [420, 1560], [462, 2100], [470, 2700]]), 6, c.line, .5) + ink(B([[110, 1260], [170, 1440], [165, 1700]]), 11, c.line, .32) + ink(B([[250, 1600], [300, 1800], [280, 2050]]), 9, c.line, .28))
    + half(right, "b", P(smooth(B([[760, 1000], [830, 1200], [860, 1700], [860, 2700], [780, 2700], [700, 1100]]), true), c.shade, 'opacity=".5" filter="url(#b14)"') + ink(B([[752, 1036], [806, 1210], [850, 1560], [872, 2100], [870, 2700]]), 6, c.line, .5) + ink(B([[930, 1300], [900, 1500], [930, 1700]]), 10, c.line, .3));
}

/* ---------- whole character ---------- */
let UID = 0;
function draw(C, pose, arms = {}) {
  const s = { ...NEUTRAL, ...pose }, uid = C.id + (UID++), h = C.hair, b = -s.breath * 5;
  const W = p => { const k = Math.pow(clamp((p[1] - 420) / 600), 1.5); return [p[0] + s.sway * 16 * k + s.yaw * 4 * clamp((p[1] - 100) / 500), p[1], p[2]]; };
  const head = `transform="translate(0 ${f1(b)}) rotate(${f1(s.tilt * 10) / 10} ${C.pivot[0]} ${C.pivot[1]})"`;
  const Wn = ps => ps.map(W), clip = (id, d, body) => `<clipPath id="${id}${uid}"><path d="${d}"/></clipPath><g clip-path="url(#${id}${uid})">${body}</g>`;
  const rd = smooth(Wn(C.right), true), ld = smooth(Wn(C.left), true), T = p => [p[0] - s.yaw * 5, p[1]];
  const hs = `stroke="${h.line}" stroke-width="6" stroke-linejoin="round"`;
  let g = "";
  g += `<g ${head}>` + P(smooth(Wn(C.sil), true), h.dark, hs) + "</g>";
  g += `<g transform="translate(0 ${f1(b)})">` + P(smooth(C.neck, true), "url(#skinN)", `stroke="${SKIN.line}" stroke-width="4"`)
    + P(smooth(C.chinShade.map(p => [p[0] + s.tilt * .8, p[1] + s.open * 14 + s.pitch * 6]), true), SKIN.deep, 'opacity=".62"')
    + ink(C.age ? [[520, 960], [545, 1060], [580, 1150]] : [[470, 1046], [440, 1052], [400, 1050]], 5, SKIN.line, .35) + ink(C.age ? [[655, 980], [640, 1040], [630, 1090]] : [[600, 1062], [650, 1052], [690, 1030]], 5, SKIN.line, .4) + "</g>";
  g += torso(C, s, uid);
  if (arms.farBehind) g += arm(C, arms.farBehind, uid + "x");
  g += `<g ${head}>` + P(rd, h.mids[3], hs) + clip("r", rd, drawLocks(C.R, W) + P(smooth(C.face, true), "#150B07", 'opacity=".55" filter="url(#b22)" transform="translate(14 14)"')) + "</g>";
  if (arms.mid) g += arm(C, arms.mid, uid + "m");
  g += `<g ${head}>`;
  g += faceFill(C, s, uid) + noseDraw(C, s) + mouth(C, s, uid) + C.eyes.map((e, i) => eye(C, e, s, i, uid)).join("") + C.brows.map((e, i) => brow(C, e, s, i)).join("");
  const bg = smooth(C.bang.map(T), true); g += P(bg, h.base, `stroke="${h.line}" stroke-width="4"`) + clip("b", bg, drawLocks(C.R.slice(0, 40), T));
  g += P(ld, h.dark, 'opacity=".45" filter="url(#b14)" transform="translate(12 12)"').replace("<path", `<path clip-path="url(#f${uid})"`);
  g += P(ld, h.base, hs) + clip("l", ld, drawLocks(C.L, W)
    + P(smooth(Wn(C.gl2[0].concat([...C.gl2[C.id === "lena" ? 2 : 1]].reverse())), true), h.dark, 'opacity=".75" filter="url(#b14)"') + drawLocks(C.L2, W) + drawLocks(C.H, W)
    + P(ribbon(sample(C.gl[1].slice(1, 6).map(W), 24), taper(70)), "#C79A7C", 'opacity=".22" filter="url(#b14)"'));
  const ear = C.ear.map(T); g += P(smooth(ear, true), "url(#handG)", `stroke="${SKIN.line}" stroke-width="4.5"`) + P(smooth(C.earIn.map(T).concat([[C.earIn[0][0] + 6, C.earIn[2][1] + 18]]), true), SKIN.deep, 'opacity=".45" filter="url(#b3)"') + ink(C.earIn.map(T), 6, SKIN.line, .7);
  if (C.age) g += `<circle cx="384" cy="681" r="21" fill="url(#pearl)" stroke="#B9A48F" stroke-width="2"/>`;
  g += C.wisps.map(w => P(ribbon(sample(w.map(W), 26), taper(9)), h.line) + P(ribbon(sample(w.map(W), 26), taper(4)), h.mids[1])).join("") + "</g>";
  if (arms.near) g += arm(C, arms.near, uid + "n");
  if (arms.front) g += arm(C, arms.front, uid + "f");
  return g;
}
const blur = (n, v) => `<filter id="${n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${v}"/></filter>`;
const DEFS = `<defs>${blur("b3", 3)}${blur("b8", 8)}${blur("b14", 14)}${blur("b22", 22)}${blur("b40", 40)}
<radialGradient id="iris" cx=".5" cy=".7" r=".62"><stop offset="0" stop-color="#9A6038"/><stop offset=".6" stop-color="#5C3420"/><stop offset="1" stop-color="#2E180F"/></radialGradient>
<radialGradient id="blush"><stop offset="0" stop-color="${SKIN.blush}" stop-opacity=".34"/><stop offset="1" stop-color="${SKIN.blush}" stop-opacity="0"/></radialGradient>
<linearGradient id="skinG" x1="0" y1="0" x2="1" y2=".5"><stop offset="0" stop-color="#EDA47C"/><stop offset=".45" stop-color="${SKIN.base}"/><stop offset="1" stop-color="#F9C49C"/></linearGradient>
<linearGradient id="skinN" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E59C73"/><stop offset=".6" stop-color="${SKIN.base}"/></linearGradient>
<linearGradient id="handG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F7BC95"/><stop offset="1" stop-color="#EFA880"/></linearGradient>
<linearGradient id="phoneG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2C3444"/><stop offset="1" stop-color="#171A21"/></linearGradient>
<radialGradient id="pearl" cx=".35" cy=".3"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#E3D3C0"/></radialGradient></defs>`;
