/* EXPERIMENT ONLY. Backgrounds + the four animated shots. frame(t) paints the stage at time t (seconds). */
"use strict";
const ease = t => t * t * (3 - 2 * t), DUR = 11.8;
function kf(t, keys) { if (t <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [a, v] = keys[i - 1], [b, w] = keys[i], u = ease((t - a) / (b - a)); return Array.isArray(v) ? v.map((x, k) => lerp(x, w[k], u)) : lerp(v, w, u); } return keys[keys.length - 1][1]; }
const blinks = (t, at) => Math.max(0, ...at.map(a => { const d = t - a; return d < 0 || d > .27 ? 0 : d < .09 ? ease(d / .09) : d < .12 ? 1 : 1 - ease((d - .12) / .15); }));
const idle = (t, ph = 0) => ({ breath: Math.sin(t * 1.9 + ph), sway: .5 * Math.sin(t * 1.25 + ph) + .25 * Math.sin(t * 2.3 + ph) });
const speak = (t, syl) => syl.reduce((m, [a, o, n = 0]) => { const g = Math.exp(-Math.pow((t - a) / .062, 2)); return { open: Math.max(m.open, o * g), narrow: Math.max(m.narrow, n * g) }; }, { open: 0, narrow: 0 });

const R = (x, y, w, h, f, rx = 0, e = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${f}" ${e}/>`;
const leaf = (x, y, l, a, f) => `<path transform="translate(${x} ${y}) rotate(${a})" d="M0,0C${l * .32},${-l * .25} ${l * .3},${-l * .8} 0,${-l}C${-l * .3},${-l * .8} ${-l * .32},${-l * .25} 0,0Z" fill="${f}"/><path transform="translate(${x} ${y}) rotate(${a})" d="M0,0V${-l * .9}" stroke="#5E7058" stroke-width="3" opacity=".5"/>`;
const plant = (x, y, k, d) => `<g transform="translate(${x} ${y}) scale(${k})">${[[-62, 150], [58, 155], [-34, 205], [30, 215], [-5, 235], [-82, 105], [80, 110]].map(([a, l], i) => leaf(a * .25, 0, l, a, (d ? ["#4F6158", "#5B6E61", "#455650"] : ["#8A9C7C", "#73886A", "#9BAA91"])[i % 3])).join("")}<path d="M-62,-6H62L48,112Q0,124 -48,112Z" fill="${d ? "#8E5F52" : "#C98972"}"/><path d="M-68,-14H68V14H-68Z" fill="${d ? "#9C6A5B" : "#D69A83"}"/></g>`;
const BG = {
  living: `<linearGradient id="wl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6F7488"/><stop offset=".55" stop-color="#85768A"/><stop offset="1" stop-color="#A88579"/></linearGradient><linearGradient id="dk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F4A66"/><stop offset="1" stop-color="#8C9EAD"/></linearGradient><radialGradient id="lg"><stop offset="0" stop-color="#FFDDA6" stop-opacity=".95"/><stop offset=".35" stop-color="#FFC98A" stop-opacity=".45"/><stop offset="1" stop-color="#FFC98A" stop-opacity="0"/></radialGradient>
    <g filter="url(#dof)">${R(-200, -200, 1500, 2400, "url(#wl)")}${R(-60, 130, 380, 800, "#5B5268", 8)}${R(-36, 154, 332, 752, "url(#dk)")}<circle cx="70" cy="560" r="16" fill="#FFD79A" opacity=".8"/><circle cx="190" cy="640" r="12" fill="#FFD79A" opacity=".7"/><circle cx="140" cy="760" r="18" fill="#FFCB8A" opacity=".55"/>${R(122, 154, 16, 752, "#5B5268")}${R(-120, 60, 130, 1100, "#A89A98", 30)}${R(300, 60, 120, 1100, "#B9A9A0", 34)}${R(336, 60, 14, 1100, "#8E7F7C", 7, 'opacity=".5"')}
    ${R(560, 230, 250, 320, "#67564B", 6)}${R(578, 248, 214, 284, "#E9DECE")}<path d="M590,500Q650,380 700,440T786,400V525H590Z" fill="#C98972"/><circle cx="722" cy="330" r="34" fill="#D9CBB8"/>
    <circle cx="930" cy="720" r="470" fill="url(#lg)"/><path d="M850,620H1010L1060,810H800Z" fill="#FFE3B5"/>${R(922, 810, 16, 330, "#67564B")}${R(760, 1130, 420, 40, "#7B6353", 8)}${plant(700, 1010, .9, true)}
    ${R(-150, 1180, 1400, 900, "#6E6A80", 90)}${R(-150, 1180, 1400, 120, "#817C94", 60)}${R(-150, 1380, 1400, 700, "#5F5B72", 50)}</g>`,
  kitchen: `<linearGradient id="wk" x1="0" y1="0" x2="1" y2=".7"><stop offset="0" stop-color="#F6E3C8"/><stop offset="1" stop-color="#DDB998"/></linearGradient><linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#AEBDC4"/><stop offset=".6" stop-color="#9BAA91"/><stop offset="1" stop-color="#7F9477"/></linearGradient><radialGradient id="sun"><stop offset="0" stop-color="#FFF1D6" stop-opacity=".95"/><stop offset="1" stop-color="#FFE9C4" stop-opacity="0"/></radialGradient>
    <g filter="url(#dof)">${R(-200, -200, 1500, 2400, "url(#wk)")}${R(-200, 700, 800, 620, "#EFDCC6")}${Array.from({ length: 7 }, (_, r) => Array.from({ length: 6 }, (_, c) => R(-190 + c * 132 + (r % 2) * 66, 706 + r * 88, 124, 80, (r * 3 + c) % 4 ? "#F3E3CF" : "#EAD5BD", 6)).join("")).join("")}
    ${R(-160, 60, 620, 330, "#C9A98A", 10)}${R(-140, 80, 280, 290, "#D6B898", 8)}${R(160, 80, 280, 290, "#D6B898", 8)}<circle cx="120" cy="330" r="10" fill="#8B6A50"/><circle cx="184" cy="330" r="10" fill="#8B6A50"/>${R(-160, 610, 640, 30, "#A9805F", 6)}${R(30, 500, 66, 110, "#C98972", 14)}${R(112, 530, 80, 80, "#F3EBDD", 12)}${R(210, 478, 56, 132, "#8C9EAD", 16)}${plant(370, 505, .85)}
    ${R(640, 120, 640, 1010, "#B08A6B", 10)}${R(672, 152, 640, 946, "url(#gd)")}<circle cx="790" cy="760" r="150" fill="#7F9477" opacity=".7"/><circle cx="1010" cy="860" r="210" fill="#6F8569" opacity=".7"/><circle cx="960" cy="300" r="260" fill="url(#sun)"/>${R(930, 152, 22, 946, "#B08A6B")}${R(600, 1090, 700, 50, "#C39C7C", 8)}
    ${R(-200, 1300, 1500, 70, "#B58D6C", 8)}${R(-200, 1365, 1500, 800, "#D9BC9E")}${R(120, 1400, 12, 700, "#B99A7E")}${R(560, 1400, 12, 700, "#B99A7E")}<circle cx="60" cy="1210" r="0" /></g><circle cx="160" cy="420" r="560" fill="url(#sun)" opacity=".55"/>`,
};
const rain = t => Array.from({ length: 30 }, (_, i) => { const r = rng(i * 77 + 5), x = 690 + r() * 420, sp = 620 + r() * 420, y = 152 + ((r() * 946 + t * sp) % 946), l = 26 + r() * 30; if (x > 922 && x < 958) return ""; return `<path d="M${f1(x)},${f1(y)}l-3,${f1(Math.min(l, 1098 - y))}" stroke="#F3F6F4" stroke-width="3" stroke-linecap="round" opacity=".5"/>`; }).join("");

const sceneBG = { A: "living", B: "living", C: "kitchen", D: "kitchen" };
const SHOTS = [
  { id: "A", from: 0, to: 2.9, draw(t) {                       // Lena reads her phone, medium shot
    const z = kf(t, [[0, .715], [2.9, .76]]), tap = Math.max(0, Math.sin((t - .5) * 5)) * (t > .5 && t < 1.7 ? 1 : 0), bob = Math.sin(t * 1.9) * 4;
    const pose = { ...idle(t), blink: blinks(t, [1.15]), gx: kf(t, [[0, .3], [1.3, .1], [2.2, .35]]), gy: kf(t, [[0, .85], [1.4, 1], [2.3, .9]]), pitch: 1.15, tilt: kf(t, [[0, 4.5], [2.9, 6.5]]), smile: .18 };
    const W = [872, 1740 + bob];
    return { bg: [1.06 + t * .008, -10, -20], fg: `translate(${540 - 505 * z} ${300 - t * 8}) scale(${z})`, light: "eve",
      body: draw(LENA, pose, { near: { S: [35, 1300], E: [-5, 1990], W: [360, 2260], hand: "rest", rot: 75, w: [250, 225, 165] }, front: { S: [858, 1290], E: [985, 2040], W, hand: "hold", rot: -5 + Math.sin(t * 1.4) * .8, tap, cuff: .3, w: [215, 210, 168] } }) }; } },
  { id: "B", from: 2.9, to: 6.0, draw(t) {                     // close-up: neutral, blink, thoughtful; hand comes up to the chin
    const z = kf(t, [[0, 1.0], [3.1, 1.075]]), th = kf(t, [[.75, 0], [1.55, 1]]), up = kf(t, [[.85, 0], [1.75, 1]]), arc = Math.sin(up * Math.PI);
    const pose = { ...idle(t, 1), blink: blinks(t, [.62, 2.35]), gx: lerp(.1, .75, th), gy: lerp(.12, -.8, th), browIn: th * .85, browUp: th * .25, smile: lerp(.25, .1, th), press: th * .45, tilt: lerp(1, 4.2, th) + Math.sin(t * 1.1) * .4, yaw: th * .5, pitch: lerp(.2, -.35, th), squint: th * .15 };
    return { bg: [1.42 + t * .012, -130, -250], fg: `translate(${545 - 540 * z} ${260 - t * 10}) scale(${z})`, light: "eve",
      body: draw(LENA, pose, { front: { S: [858, 1290], E: [985, 2140], W: [895, 1890], hand: "hold", rot: -5, cuff: .3, w: [215, 210, 168] }, near: { S: [35, 1300], E: [lerp(20, 90, up), 2000], W: [lerp(300, 432, up) - arc * 40, lerp(2330, 1176, up)], hand: "chin", rot: lerp(-14, 5, up), cuff: .6, w: [250, 225, 165] } }) }; } },
  { id: "C", from: 6.0, to: 8.8, draw(t) {                     // Mom on the phone, talking
    const z = kf(t, [[0, .87], [2.8, .92]]), m = speak(t, [[.3, .75], [.55, .55], [.73, .35], [1.12, .3], [1.32, .4], [1.7, .3], [1.9, .62], [2.08, .35], [2.27, .35], [2.42, .6, .7], [2.6, .32]]);
    const pose = { ...idle(t, 2), blink: blinks(t, [.95, 2.15]), gx: kf(t, [[0, .3], [.9, .1], [1.6, .5]]), gy: kf(t, [[0, 0], [.95, .3], [1.7, 0]]), ...m, smile: kf(t, [[0, .45], [.6, .6], [1.4, .35], [2.6, .55]]), browIn: kf(t, [[0, .1], [.5, .35], [1.3, .1], [2, .5]]), browUp: kf(t, [[0, 0], [.35, .7], [1, .1], [1.9, .6], [2.6, .2]]), tilt: kf(t, [[0, -1], [.6, 1.6], [1.4, -.4], [2.1, 2.2], [2.8, 1]]), pitch: m.open * .15 };
    return { bg: [1.18 + t * .01, -150, -60], fg: `translate(${520 - 575 * z} ${325 - t * 8}) scale(${z})`, light: "day", rain: t,
      body: draw(MOM, pose, { mid: { S: [945, 1320], E: [1130, 2010], W: [962 + pose.tilt * -1.2, 1106], hand: "ear", rot: pose.tilt * .5, cuff: .7, w: [220, 215, 170] }, near: { S: [5, 1330], E: [-10, 2060], W: [400, 2300], hand: "rest", rot: 70, w: [250, 230, 170] } }) }; } },
  { id: "D", from: 8.8, to: 11.8, draw(t) {                    // Mom smiles, lowers the phone, looks at it
    const z = kf(t, [[0, .70], [3, .74]]), sm = kf(t, [[.1, .5], [1, 1]]), dn = kf(t, [[.75, 0], [1.75, 1]]), lk = kf(t, [[1.05, 0], [1.7, 1]]), m = speak(t, [[.12, .35]]), arc = Math.sin(dn * Math.PI);
    const pose = { ...idle(t, 3), ...m, blink: Math.max(blinks(t, [.55, 1.12]), kf(t, [[2.35, 0], [2.65, 1]])), gx: lerp(.35, .4, lk), gy: lk * .85, smile: sm, squint: sm * .45, browIn: kf(t, [[0, .2], [2.4, .45]]), pitch: lk * .9, tilt: lerp(1, 5, lk), };
    return { bg: [1.02 + t * .008, -40, 0], fg: `translate(${505 - 545 * z} ${345 - t * 6}) scale(${z})`, light: "day", rain: t + 2.8,
      body: draw(MOM, pose, { mid: { S: [945, 1320], E: [lerp(1130, 1050, dn) + arc * 50, lerp(2010, 2090, dn)], W: [lerp(962, 850, dn) + arc * 120, lerp(1106, 1800, dn)], hand: "ear", rot: lerp(0, -46, dn), hand2: "hold", rot2: lerp(16, -7, clamp(dn * 1.1)), blend: dn > .26 ? 1 : 0, cuff: lerp(.7, .32, dn), w: [220, 215, 170] }, near: { S: [5, 1330], E: [-10, 2060], W: [400, 2300], hand: "rest", rot: 70, w: [250, 230, 170] } }) }; } },
];
const LIGHT = { eve: "radial-gradient(circle at 92% 34%,rgba(255,205,140,.55),rgba(255,190,130,0) 48%),linear-gradient(200deg,rgba(255,214,170,.10),rgba(52,56,95,.34))", day: "radial-gradient(circle at 8% 18%,rgba(255,240,208,.6),rgba(255,226,180,0) 55%),linear-gradient(160deg,rgba(255,236,205,.16),rgba(140,95,70,.2))" };
let current = null;
function setup() {
  document.body.innerHTML = `<div id="stage" style="position:relative;width:1080px;height:1920px;overflow:hidden"><svg id="bg" width="1080" height="1920" style="position:absolute;overflow:visible;transform-origin:0 0;will-change:transform"></svg><svg id="mid" width="1080" height="1920" style="position:absolute;overflow:visible;transform-origin:0 0"></svg><svg id="fg" width="1080" height="1920" style="position:absolute"></svg><div id="light" style="position:absolute;inset:0;mix-blend-mode:soft-light"></div><div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(40,24,20,0) 58%,rgba(40,24,20,.26))"></div></div>`;
}
function frame(t) {
  UID = 0; const s = SHOTS.find(k => t < k.to) || SHOTS[SHOTS.length - 1], o = s.draw(t - s.from), $ = i => document.getElementById(i);
  if (current !== sceneBG[s.id]) { current = sceneBG[s.id]; $("bg").innerHTML = `<defs><filter id="dof" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter></defs>` + BG[current]; }
  const tr = `translate(${o.bg[1]}px,${o.bg[2]}px) scale(${o.bg[0]})`; $("bg").style.transform = $("mid").style.transform = tr;
  $("mid").innerHTML = o.rain !== undefined ? rain(o.rain) : ""; $("light").style.background = LIGHT[o.light];
  $("fg").innerHTML = DEFS + `<g transform="${o.fg}">${o.body}</g>`;
}
