/* TEST 4, full bodies. rig.js is untouched: draw() still paints the same head, hair and neck. This file swaps in a new body
   under that head, built on a skeleton (7 heads tall, H = 6100 units = 1.68 m), so characters can sit, stand and be measured. */
"use strict";
const HU = 6100, K = 1.35;                                     // body height in rig units; arm/hand scale relative to test 1-3
const spring0 = spring, arm0 = arm, torso0 = torso;
spring = (a, f, z, d = 15) => spring0(a, f, z, d);
arm = (C, a, uid) => { if (!a.k) return arm0(C, a, uid); const q = p => [p[0] / a.k, p[1] / a.k]; return `<g transform="scale(${a.k})">${arm0(C, { ...a, S: q(a.S), E: q(a.E), W: q(a.W) }, uid)}</g>`; };
let BODY = null; torso = (C, s, uid) => BODY ? BODY(s, uid) : torso0(C, s, uid);

/* two-bone IK: only the wrist is animated, the elbow always follows, so arms can never come apart */
function ik(S, W, l1, l2, side) { const dx = W[0] - S[0], dy = W[1] - S[1], d = clamp(Math.hypot(dx, dy), Math.abs(l1 - l2) + 20, l1 + l2 - 4), th = Math.atan2(dy, dx), a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); return [S[0] + Math.cos(th + side * a) * l1, S[1] + Math.sin(th + side * a) * l1]; }
const armTo = (S, W, side, o) => { const E = o.E || ik(S, W, o.l1 || 1040, o.l2 || 860, side), dir = Math.atan2(W[1] - E[1], W[0] - E[0]) * 57.3; return { k: K, w: [225, 210, 165], cuff: .6, ...o, S, E, W, rot: o.rot ?? dir + 90 + (o.wrist || 0) }; };

/* relaxed hand: fingers together and softly curled, one clean silhouette. wrist (0,0), fingers up, thumb on the left */
HANDS.relax = s => { const c = s.curl0 ?? .45, th = s.thumb ?? 0, st = `stroke="${SKIN.line}" stroke-width="9" stroke-linejoin="round"`;
  const F = [[-42, 37, 268], [-9, 38, 296], [24, 36, 280], [54, 31, 236]].map(([x, w, L], i) => { const l = 140 + (L - 140) * (1 - c * .3), b = [x, -128], m = [x * .96 + c * 8, -lerp(140, l, .5)], t = [x * .86 + c * (30 - i * 4), -l]; return { b, m, t, w }; });
  const seg = f => [limb(f.b, f.m, f.w / 2, f.w / 2 - 1), limb(f.m, f.t, f.w / 2 - 1, f.w / 2 - 5)];
  const T = [[-44, -44], [-84 - th * 26, -112], [-80 - th * 40 + c * 10, -178]], tp = [limb(T[0], T[1], 27, 21), limb(T[1], T[2], 21, 15)];
  const palm = smooth([[-32, 40], [-52, 0], [-60, -50], [-62, -110], [-58, -150], [70, -146], [72, -108], [64, -50], [53, 0], [32, 40]], true), all = [palm, ...F.flatMap(seg)];
  const art = tp.map(d => P(d, SKIN.base, st)).join("") + all.map(d => P(d, SKIN.base, st)).join("") + tp.map(d => P(d, SKIN.base)).join("") + all.map(d => P(d, SKIN.base)).join("")
    + [0, 1, 2].map(i => { const a = F[i], b = F[i + 1], q = (p, r) => mix(p, r, .5); return ink([[(a.b[0] + b.b[0]) / 2, -150], q(a.m, b.m), [q(a.t, b.t)[0], Math.max(a.t[1], b.t[1]) - 2]], 5.5, SKIN.line, .8); }).join("")
    + F.map(f => ink([[f.b[0] - 9, -146], [f.b[0], -152], [f.b[0] + 9, -146]], 3.5, SKIN.line, .35)).join("") + ink([[-58, -122], [-52, -86], [-34, -52]], 5, SKIN.line, .55)
    + P(smooth([[64, 0], [70, -60], [74, -130], [56, -210], [40, -130], [36, 0]], true), SKIN.shade, 'opacity=".45" filter="url(#b8)"') + `<ellipse cx="-12" cy="-96" rx="34" ry="46" fill="${SKIN.light}" opacity=".55" filter="url(#b14)"/>`;
  const off = [[9000, 9000], [9001, 9000], [9001, 9001]]; return { under: null, phone: art, over: off, shade: off, lines: [], nails: [] }; };
/* arm poses are keyed as wrist + elbow + rotation and follow springs, so shoulder, elbow, wrist and hand always stay one limb */
function track(keys, f = 1.15, z = .92) { const n = Object.keys(keys[0][1]), tr = {}; for (const k of n) { const v = keys.map(q => q[1][k]); tr[k] = Array.isArray(v[0]) ? spring2(keys.map((q, i) => [q[0], v[i]]), k === "E" ? f * .92 : f, z) : spring(keys.map((q, i) => [q[0], v[i]]), f, z); } return t => { const o = {}; for (const k of n) o[k] = tr[k](t); return o; }; }

/* legs: hip -> knee -> ankle as one continuous form with cloth shading, then a socked foot */
const PANTS = { base: "#66708A", shade: "#474E68", light: "#8791AA", line: "#333850" }, SOCK = { base: "#EFE3D0", shade: "#CDB9A0", line: "#8F7963" };
function leg(h, k, a, r, uid, p = PANTS) {
  const th = limb(h, k, r[0], r[1]), calf = mix(k, a, .32), dx = a[0] - k[0], dy = a[1] - k[1], sh = P(ribbon(sample([k, calf, mix(k, a, .7), a], 24), t => 2 * (t < .3 ? lerp(r[1] * .9, r[1] * .86, t / .3) : lerp(r[1] * .86, r[2], ease((t - .3) / .7)))), "X").match(/d="([^"]+)"/)[1], id = `lg${uid}`;
  const st = `stroke="${p.line}" stroke-width="16" stroke-linejoin="round"`;
  return P(sh, p.base, st) + P(th, p.base, st) + P(sh, p.base) + P(th, p.base) + `<clipPath id="${id}"><path d="${sh}"/><path d="${th}"/></clipPath><g clip-path="url(#${id})">`
    + P(ribbon([[k[0] - r[1] * .8, k[1] + 40], mix([k[0] - r[1] * .8, k[1]], [a[0] - r[2] * .9, a[1]], .5), [a[0] - r[2] * .9, a[1]]], () => 150), p.shade, 'opacity=".7" filter="url(#b40)"')
    + P(ribbon([[h[0] - 40, h[1] - r[0] * .5], [k[0] + 20, k[1] - r[1] * .55]], () => 150), p.light, 'opacity=".6" filter="url(#b40)"') + P(ribbon([[k[0] + r[1] * .3, k[1] + 60], mix(k, a, .6), a], () => 70), p.light, 'opacity=".4" filter="url(#b40)"')
    + P(ribbon([[k[0] - r[1], k[1] + r[1] * .75], [k[0], k[1] + r[1] * 1.05], [k[0] + r[1], k[1] + r[1] * .75]], () => 80), p.shade, 'opacity=".55" filter="url(#b22)"')
    + ink([[k[0] - r[1] * .7, k[1] + r[1] * .5], [k[0] - 20, k[1] + r[1] * .85], [k[0] + r[1] * .5, k[1] + r[1] * .6]], 15, p.line, .5) + ink([[k[0] - r[1] * .8, k[1] + r[1] * 1.1], [k[0] - 40, k[1] + r[1] * 1.3], [k[0] + r[1] * .3, k[1] + r[1] * 1.15]], 12, p.line, .35)
    + ink([[a[0] - r[2] * .8, a[1] - 170], [a[0], a[1] - 130], [a[0] + r[2] * .7, a[1] - 180]], 12, p.line, .4) + ink([mix(h, k, .3), mix(h, k, .6).map((v, i) => v + (i ? 40 : 30)), mix(h, k, .85)], 12, p.line, .25) + "</g>"
    + P(limb([a[0] - r[2] * .92, a[1]], [a[0] + r[2] * .92, a[1]], 30, 30), p.shade, `stroke="${p.line}" stroke-width="10"`);
}
function foot(a, rot = 0, len = 1) {                            // three-quarter foot in a sock, toes toward the viewer and right
  const d = smooth([[-95, -90], [-108, 20], [-112, 110], [-70, 165], [40, 215 * len], [180 * len, 240 * len], [262 * len, 215 * len], [262 * len, 150], [180, 85], [105, 10], [95, -90]], true);
  return `<g transform="translate(${f1(a[0])} ${f1(a[1])}) rotate(${f1(rot)})"><ellipse cx="50" cy="205" rx="260" ry="46" fill="#24121E" opacity=".6" filter="url(#b14)"/>` + P(d, SOCK.base, `stroke="${SOCK.line}" stroke-width="12" stroke-linejoin="round"`) + P(smooth([[-112, 110], [-70, 165], [40, 215], [180, 240], [250, 220], [120, 170], [-40, 90]], true), SOCK.shade, 'opacity=".7" filter="url(#b14)"')
    + [-40, -8, 24].map(y => ink([[-96, y], [0, y + 18], [98, y]], 7, SOCK.line, .4)).join("") + ink([[205, 176], [218, 196], [214, 226]], 8, SOCK.line, .5) + "</g>";
}

/* torsos: same garments and collars as rig.js, on believable shoulders (1.6 heads wide) and a real waist and hip line */
function ribCollar(C, B) { const c = C.top; return P(smooth(B([[352, 1050, 1], [430, 1088], [520, 1101], [610, 1092], [690, 1062], [728, 1008, 1], [776, 1022, 1], [738, 1104], [632, 1154], [520, 1166], [396, 1148], [294, 1062, 1]]), true), c.cuff, `stroke="${c.line}" stroke-width="4"`)
  + [.12, .22, .32, .42, .52, .62, .72, .82, .9].map(t => { const u = sample(B([[352, 1050], [430, 1088], [520, 1101], [610, 1092], [690, 1062], [728, 1008]]), 60)[Math.round(t * 59)], v = sample(B([[294, 1062], [396, 1148], [520, 1166], [632, 1154], [738, 1104], [776, 1022]]), 60)[Math.round(t * 59)]; return line(`M${f1(lerp(u[0], v[0], .18))},${f1(lerp(u[1], v[1], .18))}L${f1(lerp(u[0], v[0], .85))},${f1(lerp(u[1], v[1], .85))}`, c.line, 3).replace("/>", ' opacity=".35"/>'); }).join(""); }
function sweater(C, s, uid, o) {
  const c = C.top, up = -s.breath * 10 - (s.shrug || 0) * 55, B = ps => ps.map(p => { const k = clamp((Math.abs(p[0] - 520) - 180) / 380) * clamp((2300 - p[1]) / 900); return [p[0] + (Math.sign(p[0] - 520)) * s.breath * 5 * k, p[1] + up * k - s.breath * 6 * (1 - k), p[2]]; });
  const y = o.hem || 3060, x = o.shift || 0, hw = o.sit ? -14 : 0;
  const d = smooth(B([[352, 1050, 1], [250, 1078], [60, 1128], [-70, 1215], [-140, 1370], [-96, 1620], [0, 1950], [50, 2280], [x + 34 - hw, y - 420], [x + 6 - hw, y - 150], [x + 44, y, 1], [x + 270, y + 52], [x + 520, y + 66], [x + 780, y + 48], [x + 1000, y - 6, 1], [x + 1034 + hw, y - 160], [x + 1008 + hw, y - 430], [990, 2280], [1040, 1950], [1130, 1620], [1160, 1370], [1090, 1205], [955, 1112], [835, 1050], [728, 1008, 1], [690, 1062], [610, 1092], [520, 1101], [430, 1088]]), true), id = `sw${uid}`;
  const hemB = sample([[x + 44, y], [x + 270, y + 52], [x + 520, y + 66], [x + 780, y + 48], [x + 1000, y - 6]], 40), hemT = hemB.map(p => [p[0], p[1] - 120]);
  return `<clipPath id="${id}"><path d="${d}"/></clipPath>` + P(d, c.base, `stroke="${c.line}" stroke-width="13" stroke-linejoin="round"`) + `<g clip-path="url(#${id})">`
    + P(smooth(B([[250, 1040], [420, 1190], [640, 1180], [800, 1040], [860, 1190], [600, 1360], [280, 1310]]), true), c.shade, 'opacity=".5" filter="url(#b22)"')
    + P(smooth([[-150, 1700], [60, 1900], [80, 2400], [40, 3100], [-300, 3100], [-300, 1700]], true), c.shade, 'opacity=".6" filter="url(#b40)"') + P(smooth([[300, 2500], [620, 2620], [1000, 2380], [1250, 2300], [1250, 3200], [100, 3200]], true), c.shade, 'opacity=".5" filter="url(#b40)"')
    + `<ellipse cx="400" cy="1560" rx="250" ry="240" fill="${c.light}" opacity=".5" filter="url(#b40)"/><ellipse cx="960" cy="1230" rx="130" ry="80" fill="${c.light}" opacity=".7" filter="url(#b40)"/><ellipse cx="840" cy="1750" rx="150" ry="230" fill="${c.light}" opacity=".35" filter="url(#b40)"/>`
    + [[[130, 1560], [190, 1760], [150, 2010]], [[900, 1560], [850, 1740], [880, 1980]], [[20, 2300], [260, 2400], [520, 2340]], [[1040, 2240], [820, 2380], [600, 2400]], [[x + 30, y - 330], [x + 260, y - 250], [x + 480, y - 290]], [[x + 1010, y - 380], [x + 830, y - 270], [x + 640, y - 280]]].map((p, i) => ink(p, i > 1 ? 13 : 15, c.line, o.sit || i < 2 ? .34 : .2)).join("")
    + P("M" + hemT.concat([...hemB].reverse()).map(p => f1(p[0]) + "," + f1(p[1] + 8)).join("L") + "Z", c.cuff) + line("M" + hemT.map(p => f1(p[0]) + "," + f1(p[1])).join("L"), c.line, 7).replace("/>", ' opacity=".6"/>') + hemT.map((p, i) => i % 2 ? line(`M${f1(p[0])},${f1(p[1] + 16)}V${f1(hemB[i][1] - 8)}`, c.line, 4).replace("/>", ' opacity=".3"/>') : "").join("") + "</g>" + ribCollar(C, B);
}
function cardigan(C, s, uid) {
  const c = C.top, h = C.shirt, up = -s.breath * 10 - (s.shrug || 0) * 55, B = ps => ps.map(p => { const k = clamp((Math.abs(p[0] - 560) - 180) / 380) * clamp((2300 - p[1]) / 900); return [p[0], p[1] + up * k - s.breath * 6 * (1 - k), p[2]]; });
  const sh = smooth(B([[335, 1030, 1], [372, 1084], [470, 1150], [590, 1180], [672, 1152], [706, 1082], [730, 1030, 1], [880, 1500], [930, 3300, 1], [330, 3300, 1], [340, 1600]]), true);
  const L = B([[338, 1002, 1], [220, 1014], [40, 1068], [-100, 1160], [-176, 1320], [-150, 1600], [-110, 2050], [-110, 2500], [-150, 3300, 1], [490, 3300, 1], [500, 2500], [470, 1700], [440, 1300], [398, 1115]]), Rg = B([[660, 1003, 1], [770, 1036], [920, 1076], [1070, 1152], [1160, 1290], [1160, 1560], [1130, 2050], [1130, 2500], [1170, 3300, 1], [810, 3300, 1], [850, 2500], [836, 1700], [770, 1300], [706, 1092]]);
  const half = (p, i, ex) => { const d = smooth(p, true), id = `cd${uid}${i}`; return P(d, c.shade, 'opacity=".5" filter="url(#b14)" transform="translate(16 8)"') + `<clipPath id="${id}"><path d="${d}"/></clipPath>` + P(d, c.base, `stroke="${c.line}" stroke-width="12"`) + `<g clip-path="url(#${id})">${ex}</g>`; };
  return P(sh, h.base, `stroke="${h.line}" stroke-width="8"`) + `<clipPath id="ts${uid}"><path d="${sh}"/></clipPath><g clip-path="url(#ts${uid})">` + ink(B([[395, 1140], [480, 1200], [592, 1228], [690, 1196], [722, 1130]]), 7, h.line, .7) + P(smooth([[430, 1800], [640, 1950], [860, 1800], [900, 3300], [400, 3300]], true), h.shade, 'opacity=".55" filter="url(#b40)"') + [[[560, 1600], [630, 1850], [600, 2150]], [[760, 1500], [710, 1750], [730, 2000]], [[520, 2300], [640, 2420], [780, 2360]]].map(p => ink(p, 12, h.line, .4)).join("") + "</g>"
    + half(L, "a", P(smooth([[-220, 1700], [60, 1900], [180, 2300], [150, 3300], [-240, 3300]], true), c.shade, 'opacity=".6" filter="url(#b40)"') + `<ellipse cx="170" cy="1420" rx="220" ry="240" fill="${c.light}" opacity=".45" filter="url(#b40)"/>` + ink(B([[250, 1012], [320, 1260], [385, 1700], [410, 2500], [396, 3300]]), 10, c.line, .5) + ink([[70, 1500], [130, 1720], [110, 2000]], 15, c.line, .32) + ink([[-60, 2300], [140, 2420], [330, 2360]], 13, c.line, .28) + [1750, 2150, 2550].map(y => `<circle cx="${450 + (y - 1750) * .02}" cy="${y}" r="26" fill="#C9A27A" stroke="${c.line}" stroke-width="6"/>`).join(""))
    + half(Rg, "b", P(smooth([[760, 1000], [860, 1300], [920, 1900], [920, 3300], [780, 3300], [700, 1100]], true), c.shade, 'opacity=".5" filter="url(#b14)"') + ink(B([[752, 1036], [840, 1300], [905, 1700], [930, 2500], [900, 3300]]), 10, c.line, .5) + ink([[1040, 1500], [1000, 1720], [1030, 1960]], 15, c.line, .3));
}

/* figure: skeleton pose -> complete character. lean turns the upper body around the pelvis while the legs stay planted */
function figure(C, p, o = {}) {
  const px = 520, py = o.sit ? 2850 : 3000, sh = -p.breath * 10 - (p.shrug || 0) * 55, S = C.id === "lena" ? [[10, 1400 + sh], [1010, 1395 + sh]] : [[-40, 1420 + sh], [1040, 1410 + sh]];
  const A = o.arms ? o.arms(S, p) : {}, L = o.legs, ln = p.lean || 0;
  BODY = (s, uid) => (L ? `<g transform="rotate(${f1(-ln * 100) / 100} ${px} ${py})">${L(uid)}</g>` : "") + (C.id === "lena" ? sweater(C, s, uid, o) : cardigan(C, s, uid));
  const g = `<g transform="rotate(${f1(ln * 100) / 100} ${px} ${py})">${draw(C, p, A)}</g>`; BODY = null; return g;
}
const LEGS = {
  sit: (q = {}) => uid => { const t = q.t || 0, a = [830, 4560], b = [1330, 4470 + Math.min(0, q.tap || 0)], kx = q.kx || 0; return foot(b, -4, .95) + leg([760, 2800], [1410 + kx, 2990], b, [250, 205, 110], uid + "r") + foot(a) + leg([330, 2830], [930 + kx, 3130], a, [275, 218, 114], uid + "l"); },
  stand: (q = {}) => uid => { const w = q.w || 0; return foot([790, 5860]) + leg([730 + w, 3060], [760 + w * .7, 4440], [790, 5850], [290, 190, 112], uid + "r") + foot([330, 5890]) + leg([310 + w, 3070], [310 + w * .6, 4470], [330, 5880], [300, 196, 114], uid + "l"); },
};
/* arm poses (rig units). Right arm holds the phone; left arm rests, touches the chest, or gestures. */
const R_ = { read: { W: [840, 2030], E: [1235, 2400], rot: -5, turn: 0, cuff: .5 }, ear: { W: [842, 1178], E: [1230, 2030], rot: 13, turn: 1, cuff: .68 }, lap: { W: [905, 2560], E: [1200, 2330], rot: -24, turn: 0, cuff: .5 }, hang: { W: [1165, 3130], E: [1180, 2330], rot: 176, turn: 0, cuff: .62 } };
const L_ = { lap: { W: [600, 2735], E: [-95, 2360], rot: 113, curl0: .55, thumb: 0, cuff: .66 }, chest: { W: [262, 1800], E: [-170, 2310], rot: 52, curl0: .25, thumb: .35, cuff: .66 }, hang: { W: [-128, 3130], E: [-140, 2320], rot: 183, curl0: .65, thumb: -.2, cuff: .66 }, quilt: { W: [330, 3010], E: [-150, 2360], rot: 120, curl0: .5, thumb: 0, cuff: .66 } };
const RA = (S, v, o = {}) => ({ k: K, w: [225, 205, 160], hand: "grip", ...v, S, ...o }), LA = (S, v, o = {}) => ({ k: K, w: [225, 205, 160], hand: "relax", scale: 1.12, ...v, S, ...o });
const place = (x, floorY, h, sit, body) => { const k = h / HU, fy = sit ? 4760 : 6100; return at(f1((x - 520 * k) * 10) / 10, f1((floorY - fy * k) * 10) / 10, Math.round(k * 1e5) / 1e5, body); };   // h = standing height in set pixels
