/* Design sheets. Used through still.js: sheet(LENA) / sheet(MOM) */
function sheet(C) {
  const mom = C.age === 1, T = (x, y, t, s, w = 800) => `<text x="${x}" y="${y}" font-family="Nunito" font-weight="${w}" font-size="${s}" fill="#34383D" text-anchor="middle">${t}</text>`;
  const g = (x, y, k, b, id, w, h) => `<clipPath id="q${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="28"/></clipPath><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="28" fill="${mom ? "#E6DCCB" : "#E4DCE4"}"/><g clip-path="url(#q${id})"><g transform="translate(${x + w / 2 - (mom ? 560 : 530) * k} ${y + 24}) scale(${k})">${b}</g></g>`;
  const near = mom ? { S: [5, 1330], E: [-10, 2060], W: [400, 2300], hand: "rest", rot: 70, w: [250, 230, 170] } : { S: [35, 1300], E: [-5, 1990], W: [360, 2260], hand: "rest", rot: 75, w: [250, 225, 165] };
  const hold = mom ? { S: [945, 1320], E: [1050, 2090], W: [850, 1800], hand: "hold", rot: -7, cuff: .32, w: [220, 215, 170] } : { S: [858, 1290], E: [985, 2040], W: [872, 1740], hand: "hold", rot: -5, cuff: .3, w: [215, 210, 168] };
  const ear = { S: [945, 1320], E: [1130, 2010], W: [962, 1106], hand: "ear", rot: 0, cuff: .7, w: [220, 215, 170] }, chin = { S: [35, 1300], E: [90, 2000], W: [432, 1176], hand: "chin", rot: 5, cuff: .6, w: [250, 225, 165] };
  const X = mom ? [["Neutral", { smile: .25 }], ["Warm smile", { smile: 1, squint: .5 }], ["Speaking", { open: .8, smile: .5, browUp: .5 }], ["Worried", { browIn: 1, open: .35, smile: -.35, browUp: .3 }], ["Looking down", { gy: .9, pitch: 1, tilt: 4, smile: .6 }], ["Eyes closed", { blink: 1, smile: .9, tilt: 4 }]]
    : [["Neutral", { smile: .25 }], ["Thoughtful", { gx: .75, gy: -.8, browIn: .85, browUp: .25, press: .45, smile: .1, tilt: 4 }], ["Soft smile", { smile: .95, squint: .45 }], ["Worried", { browIn: 1, open: .25, smile: -.3, browUp: .3 }], ["Reading", { gy: .95, gx: .2, pitch: 1, tilt: 5 }], ["Eyes closed", { blink: 1, smile: .55, tilt: 4 }]];
  let o = `<rect width="2000" height="2050" fill="#F3EBDD"/>` + T(1000, 96, mom ? "Mom · late 50s to 60s" : "Lena · early 30s", 58);
  X.forEach(([n, p], i) => { const x = 60 + (i % 3) * 640, y = 140 + Math.floor(i / 3) * 560; o += g(x, y, .42, draw(C, p), "a" + i, 600, 480) + T(x + 300, y + 522, n, 32); });
  const A = mom ? [["Arm: phone at ear", { near, mid: ear }, { open: .5, smile: .5 }], ["Arm: phone lowered", { near, mid: hold }, { gy: .85, pitch: .9, tilt: 5, smile: .9 }], ["Arm at rest", { near }, {}]] : [["Arm: holding phone", { near, front: hold }, { gy: .9, pitch: 1, tilt: 5 }], ["Arm: hand to chin", { near: chin }, { gx: .75, gy: -.8, browIn: .8, tilt: 4 }], ["Arm at rest", { near }, {}]];
  A.forEach(([n, a, p], i) => { const x = 60 + i * 640; o += g(x, 1270, .29, draw(C, p, a), "b" + i, 600, 680) + T(x + 300, 1996, n, 32); });
  return o;
}
