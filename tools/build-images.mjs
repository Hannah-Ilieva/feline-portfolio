// Renders the favicons and link-preview cards with headless Chrome. No npm packages.
//
//   node tools/build-images.mjs          (then: node tools/build-site.mjs)
//
// Inputs:  favicon.svg (the cat mark), previews/Night.jpg (the bakery art), content.js (name, role, URL).
// Outputs: favicon.ico (16/32/48), favicon-32/96.png, apple-touch-icon.png (180),
//          icon-192/512.png, icon-maskable-512.png, og-card.jpg (1200×630), og-square.jpg (800×800).
// Set CHROME=/path/to/chrome if Chrome or Edge isn't found automatically.
import { readFileSync, writeFileSync, existsSync, mkdtempSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, join } from 'node:path';
import { tmpdir } from 'node:os';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const { profile, site } = await import('../content.js');

const CHROME = [
  process.env.CHROME,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
].find((p) => p && existsSync(p));
if (!CHROME) throw new Error('Chrome/Edge not found. Set CHROME=/path/to/chrome');

const TMP = mkdtempSync(join(tmpdir(), 'feline-img-'));
const page = (name, html) => { const f = join(TMP, name); writeFileSync(f, html); return pathToFileURL(f).href; };
const chrome = (...args) => execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', `--user-data-dir=${join(TMP, 'profile')}`, ...args], { maxBuffer: 64 << 20, stdio: ['ignore', 'pipe', 'ignore'] });
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// Runs a page that draws into canvases and prints {name: dataURL} as JSON into <pre id="out">.
function canvasJob(script) {
  const url = page('job.html', `<!doctype html><pre id="out"></pre><script>(async()=>{const out={};${script};document.getElementById('out').textContent=JSON.stringify(out)})()</script>`);
  const dom = chrome('--virtual-time-budget=10000', '--dump-dom', url).toString();
  const json = dom.match(/<pre id="out">([\s\S]*?)<\/pre>/)[1].replace(/&quot;/g, '"').replace(/&amp;/g, '&');
  return Object.fromEntries(Object.entries(JSON.parse(json)).map(([k, v]) => [k, Buffer.from(v.split(',')[1], 'base64')]));
}
const save = (file, buf) => { writeFileSync(join(ROOT, file), buf); console.log(`✓ ${file}  ${(buf.length / 1024).toFixed(1)} KB`); };

/* ── Icons: the SVG drawn straight at each size (sharper than shrinking a big PNG) ── */
const svg = readFileSync(join(ROOT, 'favicon.svg'), 'utf8');
const svgUrl = 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
// Maskable icons get cropped to a circle by Android, so the cat sits inside the central 80 %.
const icons = canvasJob(`
  const img = new Image(); img.src = ${JSON.stringify(svgUrl)}; await img.decode();
  const draw = (n, maskable) => {
    const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d');
    g.imageSmoothingQuality = 'high';
    if (maskable) {
      const bg = g.createLinearGradient(0, 0, 0, n); bg.addColorStop(0, '#3a2150'); bg.addColorStop(1, '#1c1028');
      g.fillStyle = bg; g.fillRect(0, 0, n, n);
      g.drawImage(img, n * .14, n * .14, n * .72, n * .72);
    } else if (n === 180) {
      g.fillStyle = '#1c1028'; g.fillRect(0, 0, n, n);       // iOS adds its own rounded corners; no transparency
      g.drawImage(img, 0, 0, n, n);
    } else g.drawImage(img, 0, 0, n, n);
    return c.toDataURL('image/png');
  };
  for (const n of [16, 32, 48, 96, 180, 192, 512]) out['i' + n] = draw(n);
  out.mask = draw(512, true);
`);
save('favicon-32.png', icons.i32);
save('favicon-96.png', icons.i96);
save('apple-touch-icon.png', icons.i180);
save('icon-192.png', icons.i192);
save('icon-512.png', icons.i512);
save('icon-maskable-512.png', icons.mask);

// favicon.ico holding PNG frames (supported by every browser since IE 11 and by Windows).
const frames = [[16, icons.i16], [32, icons.i32], [48, icons.i48]];
const header = Buffer.alloc(6 + 16 * frames.length);
header.writeUInt16LE(0, 0); header.writeUInt16LE(1, 2); header.writeUInt16LE(frames.length, 4);
let offset = header.length;
frames.forEach(([n, png], i) => {
  const e = 6 + 16 * i;
  header.writeUInt8(n, e); header.writeUInt8(n, e + 1); header.writeUInt16LE(1, e + 4); header.writeUInt16LE(32, e + 6);
  header.writeUInt32LE(png.length, e + 8); header.writeUInt32LE(offset, e + 12);
  offset += png.length;
});
save('favicon.ico', Buffer.concat([header, ...frames.map(([, png]) => png)]));

/* ── Link-preview cards ─────────────────────────────────────────────────── */
const host = site.url.replace(/^https?:\/\//, '').replace(/\/$/, '');
const [study, school] = (profile.tagline || '').split('·').map((s) => s.trim());
const art = pathToFileURL(join(ROOT, 'previews/Night.jpg')).href;
const mark = svgUrl;
const css = `
  *{box-sizing:border-box;margin:0}
  html,body{width:var(--w);height:var(--h);overflow:hidden;background:#170e20;color:#f8e9f4;font-family:"Segoe UI",system-ui,sans-serif}
  .serif{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif}
  .art{position:absolute;background:url("${art}") center/cover no-repeat}
  .brand{display:flex;align-items:center;gap:14px;font:italic 30px/1 "Palatino Linotype",Palatino,Georgia,serif;letter-spacing:-.04em}
  .brand img{width:52px;height:52px;border-radius:13px;box-shadow:0 8px 24px -8px #000}
  .brand b{font-weight:400}.brand i{color:#ecbfe0;font-style:normal}
  h1{font-weight:400;letter-spacing:-.025em;line-height:1}
  .role{color:#e4cfe6;line-height:1.35}
  .role strong{display:block;color:#f8e9f4;font-weight:600}
  .tags{display:flex;flex-wrap:wrap;gap:10px}
  .tags span{padding:7px 15px;border:1.5px solid rgba(236,191,224,.38);border-radius:999px;color:#ecbfe0;font-size:19px;letter-spacing:.02em;background:rgba(236,191,224,.07)}
  .url{color:#a089a8;font-size:19px;letter-spacing:.03em}
  .rule{width:64px;height:3px;border-radius:3px;background:#ffd59a}
`;
const brand = `<div class="brand"><img src="${mark}" alt=""><b>Feline<i>.</i></b></div>`;
const tags = `<div class="tags"><span>Quant finance</span><span>Actuarial</span><span>Python</span><span>C++</span></div>`;

const wide = page('wide.html', `<!doctype html><meta charset="utf-8"><style>:root{--w:1200px;--h:630px}${css}
  .art{inset:0 0 0 400px;background-position:42% 60%}
  .fade{position:absolute;inset:0;background:linear-gradient(90deg,#170e20 0 36%,rgba(23,14,32,.92) 46%,rgba(23,14,32,.25) 70%,rgba(23,14,32,0) 100%),linear-gradient(0deg,rgba(23,14,32,.6),transparent 30%)}
  .text{position:absolute;left:72px;top:64px;bottom:58px;width:600px;display:flex;flex-direction:column}
  h1{font-size:88px;margin:auto 0 22px}
  .role{font-size:25px;margin:20px 0 28px}
</style><div class="art"></div><div class="fade"></div>
<div class="text">${brand}<h1 class="serif">${esc(profile.name)}</h1><div class="rule"></div>
<p class="role"><strong>${esc(study)}</strong>${esc(school)} · ${esc(profile.location.split(',')[0])}</p>${tags}<p class="url" style="margin-top:auto;padding-top:26px">${esc(host)}</p></div>`);

const square = page('square.html', `<!doctype html><meta charset="utf-8"><style>:root{--w:800px;--h:800px}${css}
  .art{inset:300px 0 0 0;background-position:50% 55%}
  .fade{position:absolute;inset:0;background:linear-gradient(180deg,#170e20 0 40%,rgba(23,14,32,.75) 52%,rgba(23,14,32,0) 75%)}
  .text{position:absolute;left:60px;right:60px;top:56px}
  h1{font-size:84px;margin:44px 0 22px}
  .role{font-size:25px;margin:20px 0 0}
</style><div class="art"></div><div class="fade"></div>
<div class="text">${brand}<h1 class="serif">${esc(profile.name)}</h1><div class="rule"></div>
<p class="role"><strong>${esc(study)}</strong>${esc(school)} · ${esc(profile.location.split(',')[0])}</p></div>`);

// A .jpeg screenshot path makes Chrome encode JPEG, keeping previews small
// (WhatsApp skips preview images over ~300 KB).
const shot = (url, w, h, file) => {
  const f = join(TMP, 'shot.jpeg');
  chrome(`--window-size=${w},${h}`, '--virtual-time-budget=5000', `--screenshot=${f}`, url);
  save(file, readFileSync(f));
};
shot(wide, 1200, 630, 'og-card.jpg');
shot(square, 800, 800, 'og-square.jpg');

rmSync(TMP, { recursive: true, force: true });
