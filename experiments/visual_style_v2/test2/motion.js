/* TEST 2, motion layer. Uses ../rig.js unchanged (same faces, hair, clothes). Adds:
   1. springs: every control follows its target like a damped spring (ease in/out, slight follow-through, no pops)
   2. a jointed gesture hand: each finger has its own base, middle and tip, plus a curl value
   3. a phone grip that stays the same from ear to lap, so no hand swap is needed */
"use strict";
const HZ = 240;
function target(keys, t) {                       // keys: [time, value]; linear ramps, the spring does the smoothing
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], (t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]));
  return keys[keys.length - 1][1];
}
function spring(src, f = 2.2, z = .9, dur = 8) { // second-order follower, simulated once and then looked up
  const fn = typeof src === "function" ? src : t => target(src, t), w = 2 * Math.PI * f, out = [];
  let x = fn(0), v = 0;
  for (let i = 0; i <= dur * HZ; i++) { out.push(x); const a = w * w * (fn(i / HZ) - x) - 2 * z * w * v; v += a / HZ; x += v / HZ; }
  return t => { const u = clamp(t, 0, dur) * HZ, k = Math.min(out.length - 2, Math.floor(u)); return lerp(out[k], out[k + 1], u - k); };
}
const spring2 = (keys, f, z) => { const a = spring(keys.map(k => [k[0], k[1][0]]), f, z), b = spring(keys.map(k => [k[0], k[1][1]]), f, z); return t => [a(t), b(t)]; };
function darts(seed, size) {                     // tiny eye movements, held then moved, like real fixations
  const r = rng(seed), ks = []; let t = 0, p = 0;
  while (t < 8) { const q = (r() - .5) * 2 * size; ks.push([t, p], [t + .05, q]); p = q; t += .45 + r() * .9; }
  return spring(ks, 9, 1);
}
function blinkTrack(list) { return t => Math.max(0, ...list.map(([a, amt = 1]) => { const d = t - a; return d < 0 || d > .34 ? 0 : amt * (d < .1 ? ease(d / .1) : d < .13 ? 1 : 1 - ease((d - .13) / .21)); })); }
// speech: [time, openness, narrow, length]; overlapping syllables blend, then the jaw spring softens them
function speech(syl) {
  const env = k => t => syl.reduce((m, s) => { const L = s[3] || .15, d = (t - s[0]) / L; return Math.abs(d) < 1 ? Math.max(m, (s[k] || 0) * .5 * (1 + Math.cos(Math.PI * d))) : m; }, 0);
  return { open: spring(env(1), 7.5, .95), narrow: spring(env(2), 6, 1) };
}
/* one performance = named tracks -> pose(t). Hair swing comes from the head's own motion. */
function performance_(k, seed) {
  const Z = { gx: [5.5, 1], gy: [5.5, 1], browIn: [2.4, 1], browUp: [3, .9], smile: [1.8, 1], squint: [2, 1], press: [2, 1], tilt: [1.25, .82], yaw: [1.3, .9], pitch: [1.4, .9], lean: [.8, .9] }, tr = {};
  for (const n in Z) tr[n] = spring(k[n] || [[0, 0]], ...Z[n]);
  const wob = t => .35 * Math.sin(t * .83 + seed) + .22 * Math.sin(t * 1.71 + seed * 2), tilt = t => tr.tilt(t) + wob(t), lag = spring(tilt, 1.0, .55);
  const dx = darts(seed * 13 + 1, .055), dy = darts(seed * 17 + 2, .045), bl = blinkTrack(k.blinks || []), sp = k.speech ? speech(k.speech) : null, held = k.close ? spring(k.close, 2.4, 1) : () => 0;
  return t => { const o = sp ? clamp(sp.open(t)) : 0; return { gx: tr.gx(t) + dx(t), gy: tr.gy(t) + dy(t), browIn: tr.browIn(t), browUp: tr.browUp(t) + o * .18, smile: tr.smile(t), squint: tr.squint(t), press: tr.press(t) * (1 - o),
    tilt: tilt(t) + o * .5, yaw: tr.yaw(t) + Math.sin(t * .6 + seed) * .06, pitch: tr.pitch(t) + o * .1, blink: Math.max(bl(t), held(t)), open: o, narrow: sp ? clamp(sp.narrow(t)) : 0,
    breath: Math.sin(t * 1.75 + seed), sway: clamp((lag(t) - tilt(t)) * .55, -1.6, 1.6) + .22 * Math.sin(t * 1.3 + seed), lean: tr.lean(t) + .12 * Math.sin(t * .7 + seed) }; };
}

/* ---------- phone grip with adjustable viewing angle (turn: 0 = facing camera, 1 = turned toward the ear) ---------- */
HANDS.grip = s => { const h = HANDS.hold(s), k = s.turn || 0, cx = 66, cy = -310;
  h.under = h.under.map(p => [p[0] - k * 100 * ease(clamp((-p[1] - 185) / 160)), p[1] + k * 22 * clamp((-p[1] - 185) / 160)]);   // thumb stays on the phone
  h.phone = `<g transform="translate(${f1(cx - k * 74)} ${f1(cy - k * 26)}) rotate(${f1(k * 8)}) scale(${Math.round((1 - k * .2) * 1000) / 1000} 1) translate(${-cx} ${-cy})">${h.phone}</g>`; return h; };

/* ---------- jointed hand, wrist at (0,0), fingers up, thumb on the left ---------- */
const FING = [ // base, middle, tip, width at base / tip
  { b: [54, -128], m: [66, -184], t: [74, -236], w: [31, 23] }, { b: [24, -150], m: [30, -220], t: [35, -288], w: [35, 26] },
  { b: [-9, -157], m: [-10, -233], t: [-8, -308], w: [36, 27] }, { b: [-41, -146], m: [-49, -214], t: [-52, -282], w: [35, 26] }];
const THUMB = { b: [-44, -48], m: [-92, -104], t: [-112, -172], w: [47, 30] };
function finger(F, curl, spread) {
  const len = 1 - curl * .3, bend = curl * .3 + spread, rot = (p, o, a, l) => { const x = p[0] - o[0], y = p[1] - o[1]; return [o[0] + (x * Math.cos(a) - y * Math.sin(a)) * l, o[1] + (x * Math.sin(a) + y * Math.cos(a)) * l]; };
  const m = rot(F.m, F.b, bend * .5, lerp(1, len, .4)), t0 = rot(F.t, F.b, bend * .5, lerp(1, len, .4)), t = rot(t0, m, bend * .9, len);
  const c = sample([F.b, m, t], 16), L = [], Rr = [];
  c.forEach((p, i) => { const u = i / 15, a = c[Math.max(0, i - 1)], b = c[Math.min(15, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, r = lerp(F.w[0], F.w[1], u) / 2 * (1 + .07 * Math.exp(-Math.pow((u - .5) / .12, 2)));
    L.push([p[0] + dy / l * r, p[1] - dx / l * r]); Rr.push([p[0] - dy / l * r, p[1] + dx / l * r]); });
  const r = F.w[1] / 2, q = a => a.map(p => f1(p[0]) + "," + f1(p[1])).join("L"), d = `M${q(L)}A${r},${r} 0 0 1 ${f1(Rr[15][0])},${f1(Rr[15][1])}L${q(Rr.slice(0, 15).reverse())}`;
  const e = c[13], ang = Math.atan2(c[15][1] - c[11][1], c[15][0] - c[11][0]) * 57.3 + 90, k = c[8], g = c[9], nx = (L[8][0] - k[0]) * .5, ny = (L[8][1] - k[1]) * .5;
  return P(d, SKIN.base) + line(d, SKIN.line, 4.5) + ink([[k[0] - nx, k[1] - ny], [g[0], g[1] - 1], [k[0] + nx, k[1] + ny]], 3, SKIN.line, .4)
    + `<ellipse transform="translate(${f1(e[0])} ${f1(e[1])}) rotate(${f1(ang)})" rx="${f1(r * .62)}" ry="${f1(r * .85)}" fill="#F9CDB4" stroke="#D48F70" stroke-width="1.5"/>`;
}
HANDS.soft = s => { const c = s.curl || [0, 0, 0, 0, 0], sp = s.spread || 0;
  const palm = smooth([[-30, 30], [-52, 0], [-62, -52], [-66, -104], [-60, -140], [-24, -168], [14, -166], [50, -148], [70, -118], [66, -56], [55, 0], [30, 30]], true);
  const art = P(palm, SKIN.base, `stroke="${SKIN.line}" stroke-width="9" stroke-linejoin="round"`) + P(palm, SKIN.base)
    + FING.map((F, i) => finger(F, c[i], (1.5 - i) * -sp * .1 * -1)).join("") + P(smooth([[-46, -30], [-54, -110], [-20, -150], [30, -145], [58, -115], [52, -20]], true), SKIN.base)
    + finger(THUMB, c[4] * .6, 0) + P(smooth([[-20, 10], [-34, -40], [-52, -64], [-50, -30], [-40, 10]], true), SKIN.base)
    + [[[-26, -146], [-23, -120]], [[7, -152], [8, -126]], [[39, -140], [38, -116]]].map(l => ink([l[0], mix(l[0], l[1], .5), l[1]], 4, SKIN.line, .5)).join("")
    + P(smooth([[60, 0], [66, -56], [66, -112], [40, -70], [30, 10]], true), SKIN.shade, 'opacity=".4" filter="url(#b8)"') + `<ellipse cx="-8" cy="-100" rx="34" ry="46" fill="${SKIN.light}" opacity=".5" filter="url(#b14)"/>`;
  const off = [[9000, 9000], [9001, 9000], [9001, 9001]];                     // rig.js expects an outline; this hand draws itself
  return { under: null, phone: art, over: off, shade: off, lines: [], nails: [] }; };
