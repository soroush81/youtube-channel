// quick still: node still.js out.png "<js returning svg inner>" w h
const { chromium } = require("playwright"), path = require("path");
(async () => { const [out, js, w = 1080, h = 1920, dsf = 1] = process.argv.slice(2);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dsf });
  p.on("pageerror", e => console.log("ERR", e.message)); p.on("console", m => console.log(m.text()));
  await p.goto("file://" + path.join(__dirname, "stage.html"));
  await p.evaluate(({ js, w, h }) => { document.body.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${DEFS}${eval(js)}</svg>`; }, { js, w, h });
  await p.screenshot({ path: out }); await b.close(); })();
