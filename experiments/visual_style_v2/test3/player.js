/* TEST 3 player: camera with real layer parallax, light pass, paper texture. */
"use strict";
let curSet = null, S3 = null;
const CACHE = {};
function setup() {
  document.body.innerHTML = `<svg width="0" height="0" style="position:absolute">${DEFS}${WDEFS}${SKY}</svg><div id="stage" style="position:relative;width:1080px;height:1920px;overflow:hidden;background:#2A1F2A;isolation:isolate"><div id="set"></div><div id="tint" style="position:absolute;inset:0;mix-blend-mode:multiply"></div><svg id="light" width="1080" height="1920" style="position:absolute;overflow:visible;mix-blend-mode:screen;left:0;top:0"></svg><svg width="1080" height="1920" style="position:absolute;left:0;top:0;mix-blend-mode:soft-light;opacity:.34"><filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="4"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  .0 0 0 0 1"/></filter><filter id="paper2"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="9"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1920" filter="url(#paper2)"/></svg><div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 46%,rgba(35,18,28,0) 60%,rgba(35,18,28,.34))"></div><div id="fade" style="position:absolute;inset:0;background:#1d1620;opacity:0"></div></div>`;
}
const svgBox = (id, inner, st = "") => `<svg id="${id}" width="1080" height="1920" style="position:absolute;left:0;top:0;overflow:visible;transform-origin:0 0;${st}">${inner}</svg>`;
function frame(t) {
  const shot = SHOTS3.find(k => t < k.to) || SHOTS3[SHOTS3.length - 1], u = t - shot.from, $ = i => document.getElementById(i);
  if (curSet !== shot.set) { curSet = shot.set; CID = 10000; UID = 5000; S3 = CACHE[curSet] || (CACHE[curSet] = SETS[curSet]()); $("set").innerHTML = S3.layers.map((l, i) => svgBox("L" + i, l.s || "")).join(""); $("tint").style.background = S3.tint; }
  CID = 0; UID = 0; const o = shot.draw(u), [cx, cy, z] = o.cam, [px, py] = o.pan || [0, 0], T = d => { const s = z * (1 + (z - 1) * .10 * d); return `translate(${540 - (cx + px * d) * s}px,${960 - (cy + py * d) * s}px) scale(${s})`; };
  S3.layers.forEach((l, i) => { const e = $("L" + i); if (l.f) e.innerHTML = l.f(u + (shot.t0 || 0), o); e.style.transform = T(l.d); const b = (l.blur || 0) + (o.dof && l.d < .1 ? o.dof : 0); e.style.filter = b ? `blur(${b}px)` : ""; });
  $("light").innerHTML = `<g>${S3.light(u + (shot.t0 || 0))}</g>`; $("light").style.transformOrigin = "0 0"; $("light").style.transform = T(.1); $("fade").style.opacity = o.fade || 0;
}
