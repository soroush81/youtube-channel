// node render.js out.mp4            full render (1080x1920, 30 fps)
// node render.js stills out.png t1 t2 ...   contact sheet for review
const { chromium } = require("playwright"), path = require("path"), { spawn, execFileSync } = require("child_process"), fs = require("fs"), os = require("os");
const FPS = 30, url = "file://" + path.join(__dirname, "stage.html");
(async () => {
  const a = process.argv.slice(2), b = await chromium.launch(), open = async () => { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on("pageerror", e => { console.error(e.message); process.exit(1); }); await p.goto(url); await p.evaluate(() => setup()); return p; };
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "vs2-"));
  if (a[0] === "stills") { const p = await open(), ts = a.slice(2);
    for (const [i, t] of ts.entries()) { await p.evaluate(t => frame(t), +t); await p.screenshot({ path: `${tmp}/${String(i).padStart(3, "0")}.png` }); }
    execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", `${tmp}/%03d.png`, "-vf", `scale=${process.env.W||540}:-1,tile=${Math.min(ts.length, 4)}x${Math.ceil(ts.length / 4)}`, "-frames:v", "1", a[1]]);
  } else { const ps = await Promise.all([0, 1, 2, 3].map(open)), N = Math.round(await ps[0].evaluate(() => DUR3) * FPS);
    const M = +process.env.FRAMES || N; await Promise.all(ps.map(async (p, w) => { for (let i = Math.floor(M * w / 4); i < Math.floor(M * (w + 1) / 4); i++) { await p.evaluate(t => frame(t), i / FPS); await p.screenshot({ path: `${tmp}/${String(i).padStart(4, "0")}.jpg`, type: "jpeg", quality: 97 }); } }));
    execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", `${tmp}/%04d.jpg`, "-vf", "noise=alls=3:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", a[0]]); console.log(M, "frames"); }
  fs.rmSync(tmp, { recursive: true }); await b.close(); })();
