// Writes the search-engine copy of the site from content.js. No dependencies, Node 22+.
//
//   node tools/build-site.mjs
//
// • lite.html / index.html: <title>, description, canonical, Open Graph, Twitter and
//   JSON-LD structured data between <!-- seo:start --> and <!-- seo:end -->.
// • lite.html: the full 2D page content as static HTML between <!-- build:id --> markers,
//   rendered by the same builders the browser uses (viewer/render.js). The page still
//   rebuilds itself live, so visitors see no difference; crawlers that don't run
//   JavaScript (LinkedIn, Slack, iMessage, many search and AI bots) now see everything.
// • index.html: the intro-screen credit line and a <noscript> summary.
// • 404.html: a self-contained "page not found" page with root-relative links.
// • sitemap.xml and robots.txt.
// Safe to run repeatedly: each run replaces what the previous one wrote.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');

/* ── A tiny DOM: just enough for viewer/render.js to build markup in Node ── */
const VOID = new Set(['img', 'br', 'hr', 'input', 'meta', 'link', 'source']);
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const escAttr = (s) => esc(s).replace(/"/g, '&quot;');
const kebab = (k) => k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());

class FakeNode {
  constructor(tag) {
    this.tag = tag; this.attrs = new Map(); this.children = []; this.html = null;
    const styles = this._styles = new Map();
    this.style = new Proxy({ setProperty: (k, v) => styles.set(k, v) }, {
      get: (t, k) => (k in t ? t[k] : styles.get(kebab(k))),
      set: (_, k, v) => { styles.set(kebab(k), v); return true; },
    });
    this.classList = { add: (...c) => { this.className = [this.className, ...c].filter(Boolean).join(' '); } };
  }
  set className(v) { this.attrs.set('class', v); }
  get className() { return this.attrs.get('class') || ''; }
  set textContent(v) { this.children = [String(v)]; this.html = null; }
  set innerHTML(v) { this.html = v; this.children = []; }
  set inert(v) { if (v) this.attrs.set('inert', ''); else this.attrs.delete('inert'); }
  setAttribute(k, v) { this.attrs.set(k, String(v)); }
  getAttribute(k) { return this.attrs.get(k) ?? null; }
  append(...nodes) { this.children.push(...nodes); }
  addEventListener() {}
  get outerHTML() {
    const attrs = new Map(this.attrs);
    if (this._styles.size) attrs.set('style', [...this._styles].map(([k, v]) => `${k}: ${v};`).join(' '));
    const open = `<${this.tag}${[...attrs].map(([k, v]) => (v === '' ? ` ${k}` : ` ${k}="${escAttr(v)}"`)).join('')}>`;
    if (VOID.has(this.tag)) return open;
    return `${open}${this.html ?? serialize(this.children)}</${this.tag}>`;
  }
}
const serialize = (nodes) => nodes.map((n) => (typeof n === 'string' ? esc(n) : n.outerHTML)).join('');

const content = await import('../content.js');
const { site, profile, education, experience, credentials, skills } = content;
const SITE = site.url.endsWith('/') ? site.url : site.url + '/';
const abs = (path) => new URL(path.replace(/^\.\//, ''), SITE).href;

globalThis.document = { createElement: (t) => new FakeNode(t), baseURI: abs('lite.html') };
globalThis.matchMedia = () => ({ matches: false, addEventListener() {} });
const { liteContent, optionalSections } = await import('../viewer/lite-content.js');

/* ── Structured data (schema.org) ───────────────────────────────────────── */
const current = (e) => /present/i.test(e.dates || '') && !/incoming/i.test(e.title || '');
const person = {
  '@type': 'Person',
  '@id': SITE + '#person',
  name: profile.name,
  ...(site.alternateNames?.length ? { alternateName: site.alternateNames } : {}),
  url: SITE,
  image: abs(site.image),
  description: profile.bio.join(' '),
  ...(profile.tagline ? { jobTitle: profile.tagline.split('·')[0].trim() + ' student' } : {}),
  ...(profile.email ? { email: 'mailto:' + profile.email } : {}),
  address: (() => {
    const [city, region] = profile.location.split(',').map((s) => s.trim());
    return { '@type': 'PostalAddress', addressLocality: city, addressRegion: region, addressCountry: 'CA' };
  })(),
  alumniOf: education.map((e) => ({ '@type': 'CollegeOrUniversity', name: e.title })),
  worksFor: experience.filter(current).map((e) => ({ '@type': 'Organization', name: e.subtitle })),
  hasCredential: credentials.filter((c) => !/planned/i.test(c.dates || '')).map((c) => ({
    '@type': 'EducationalOccupationalCredential', name: c.title,
    recognizedBy: { '@type': 'Organization', name: c.subtitle },
  })),
  knowsAbout: [
    'Mathematical finance', 'Computational finance', 'Actuarial science', 'Quantitative finance',
    'Machine learning', 'Portfolio optimization', 'Insurance pricing',
    ...skills.flatMap((g) => g.items).filter((s) => !/excel|word|powerpoint|365|vs code|visual studio|pycharm/i.test(s)),
  ],
  sameAs: [profile.linkedin, profile.github].filter(Boolean),
};
const jsonLd = (pageUrl, name, description) => JSON.stringify({
  '@context': 'https://schema.org',
  '@graph': [
    { '@type': 'WebSite', '@id': SITE + '#website', url: SITE, name: profile.name, alternateName: 'Feline', inLanguage: 'en' },
    {
      '@type': 'ProfilePage', '@id': pageUrl + '#page', url: pageUrl, name, description,
      isPartOf: { '@id': SITE + '#website' }, mainEntity: { '@id': SITE + '#person' },
      primaryImageOfPage: { '@type': 'ImageObject', url: abs(site.image), width: 1200, height: 630 },
      dateModified: new Date().toISOString().slice(0, 10),
    },
    person,
  ],
}, null, 1).replace(/</g, '\\u003c');

/* ── <head> block ───────────────────────────────────────────────────────── */
function head({ path, title, description }) {
  const url = abs(path || './');
  const image = abs(site.image);
  const m = (attr, key, value) => `<meta ${attr}="${key}" content="${escAttr(value)}">`;
  return [
    `<title>${esc(title)}</title>`,
    // Icons (made by tools/build-images.mjs). ICO first for old browsers and crawlers,
    // SVG for modern tabs, 96px PNG for Google's search-result favicon.
    '<link rel="icon" href="./favicon.ico" sizes="48x48">',
    '<link rel="icon" href="./favicon.svg" type="image/svg+xml">',
    '<link rel="icon" href="./favicon-96.png" sizes="96x96" type="image/png">',
    '<link rel="icon" href="./favicon-32.png" sizes="32x32" type="image/png">',
    '<link rel="apple-touch-icon" href="./apple-touch-icon.png">',
    '<link rel="mask-icon" href="./safari-pinned-tab.svg" color="#b25aa0">',
    '<link rel="manifest" href="./site.webmanifest">',
    m('name', 'application-name', 'Feline'),
    m('name', 'apple-mobile-web-app-title', 'Feline'),
    m('name', 'description', description),
    m('name', 'author', profile.name),
    m('name', 'robots', 'index, follow, max-image-preview:large, max-snippet:-1'),
    `<link rel="canonical" href="${escAttr(url)}">`,
    site.googleVerification && m('name', 'google-site-verification', site.googleVerification),
    site.bingVerification && m('name', 'msvalidate.01', site.bingVerification),
    m('property', 'og:type', 'profile'),
    m('property', 'og:site_name', profile.name),
    m('property', 'og:locale', 'en_CA'),
    m('property', 'og:url', url),
    m('property', 'og:title', title),
    m('property', 'og:description', description),
    m('property', 'og:image', image),
    m('property', 'og:image:secure_url', image),
    m('property', 'og:image:type', 'image/jpeg'),
    m('property', 'og:image:width', '1200'),
    m('property', 'og:image:height', '630'),
    m('property', 'og:image:alt', site.imageAlt),
    ...(site.imageSquare ? [
      m('property', 'og:image', abs(site.imageSquare)),
      m('property', 'og:image:type', 'image/jpeg'),
      m('property', 'og:image:width', '800'),
      m('property', 'og:image:height', '800'),
      m('property', 'og:image:alt', site.imageAlt),
    ] : []),
    m('property', 'profile:first_name', profile.name.split(' ')[0]),
    m('property', 'profile:last_name', profile.name.split(' ').slice(1).join(' ')),
    m('name', 'twitter:card', 'summary_large_image'),
    m('name', 'twitter:title', title),
    m('name', 'twitter:description', description),
    m('name', 'twitter:image', image),
    m('name', 'twitter:image:alt', site.imageAlt),
    `<script type="application/ld+json">${jsonLd(url, title, description)}</script>`,
  ].filter(Boolean).join('\n');
}

/* ── File helpers ───────────────────────────────────────────────────────── */
function edit(file, fn) {
  const full = join(ROOT, file);
  const raw = readFileSync(full, 'utf8');
  const bom = raw.startsWith('﻿') ? '﻿' : '';
  const out = fn(raw.slice(bom.length));
  writeFileSync(full, bom + out);
  console.log(`✓ ${file}`);
}
function fill(html, id, inner) {
  const re = new RegExp(`(<!-- build:${id} -->)[\\s\\S]*?(<!-- /build -->)`);
  if (!re.test(html)) throw new Error(`Missing <!-- build:${id} --> marker`);
  return html.replace(re, (_, a, b) => a + inner + b);
}
function seo(html, block) {
  const re = /(<!-- seo:start -->)[\s\S]*?(<!-- seo:end -->)/;
  if (!re.test(html)) throw new Error('Missing <!-- seo:start --> marker');
  return html.replace(re, (_, a, b) => `${a}\n${block}\n${b}`);
}

/* ── lite.html ──────────────────────────────────────────────────────────── */
edit('lite.html', (html) => {
  html = seo(html, head({ path: 'lite.html', title: site.liteTitle, description: site.liteDescription }));
  for (const [id, nodes] of Object.entries(liteContent({ night: true }))) html = fill(html, id, serialize(nodes));
  for (const [id, show] of Object.entries(optionalSections)) {
    // Optional sections: visible in the static copy only when they have entries.
    html = html.replace(new RegExp(`(<section id="${id}"[^>]*?)( hidden)?>`), (_, a) => a + (show ? '' : ' hidden') + '>');
    html = html.replace(new RegExp(`(<a href="#${id}" data-nav="${id}")( hidden)?>`), (_, a) => a + (show ? '' : ' hidden') + '>');
  }
  return html;
});

/* ── index.html ─────────────────────────────────────────────────────────── */
edit('index.html', (html) => {
  html = seo(html, head({ path: '', title: site.title, description: site.description }));
  // Same text viewer/gate.js writes, so the intro screen reads the same before scripts run.
  const credit = [profile.name, profile.tagline].filter((s) => s && !/^\[.*\]$/.test(s)).join('  ·  ');
  html = fill(html, 'gate-credit', esc(credit));
  const link = (href, text) => `<a href="${escAttr(href)}" style="color:inherit">${esc(text)}</a>`;
  const noscript = `<noscript><div style="position:fixed;inset:0;z-index:100;overflow:auto;padding:max(24px,env(safe-area-inset-top)) 24px 24px;background:#170e20;color:#f4e9f7;font:16px/1.6 system-ui,sans-serif">`
    + `<div style="max-width:640px;margin:8vh auto">`
    + `<h1 style="font:italic 44px/1.1 Georgia,serif;margin:0 0 8px">${esc(profile.name)}</h1>`
    + `<p style="margin:0 0 20px;opacity:.75">${esc(profile.tagline)} · ${esc(profile.location)}</p>`
    + profile.bio.map((p) => `<p>${esc(p)}</p>`).join('')
    + `<p>The 3D bakery needs JavaScript. ${link('./lite.html', 'Read the full résumé on the 2D page')}.</p>`
    + `<p>${[profile.cv && link(profile.cv, 'CV (PDF)'), profile.linkedin && link(profile.linkedin, 'LinkedIn'), profile.github && link(profile.github, 'GitHub'), profile.email && link('mailto:' + profile.email, 'Email')].filter(Boolean).join(' · ')}</p>`
    + `</div></div></noscript>`;
  return fill(html, 'noscript', noscript);
});

/* ── 404.html ───────────────────────────────────────────────────────────── */
// GitHub Pages (and most static hosts) serve this for any missing address, at any depth:
// /feline-portfolio/oops and /feline-portfolio/a/b/c both show it without changing the URL.
// So every link and asset is root-relative (from site.url's path) and all CSS and art is
// inline: the page can't depend on where it was served from.
{
  const BASE = new URL(SITE).pathname;               // e.g. /feline-portfolio/
  const at = (p) => BASE + p.replace(/^\.\//, '');
  const tokens = readFileSync(join(ROOT, 'viewer/tokens.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/\s+/g, ' ').trim();
  const sections = ['about', 'education', 'credentials', 'experience', 'projects', 'competitions', 'skills',
    ...Object.entries(optionalSections).filter(([, on]) => on).map(([id]) => id)];
  const ext = (href, label, text) => `<a href="${escAttr(href)}"${/^https?:/.test(href) ? ' target="_blank" rel="noopener noreferrer"' : ''} aria-label="${escAttr(label)}">${esc(text)}</a>`;
  const page = `<!doctype html>
<html lang="en" data-theme="night">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#170e20">
<meta name="robots" content="noindex, follow">
<title>Page not found · ${esc(profile.name)}</title>
<meta name="description" content="This page doesn’t exist. Visit ${escAttr(profile.name)}’s portfolio instead.">
<link rel="icon" href="${at('favicon.ico')}" sizes="48x48">
<link rel="icon" href="${at('favicon.svg')}" type="image/svg+xml">
<link rel="apple-touch-icon" href="${at('apple-touch-icon.png')}">
<script>try{if(sessionStorage.getItem('feline-theme')==='day')document.documentElement.dataset.theme='day'}catch(e){}</script>
<style>
${tokens}
*,*::before,*::after{box-sizing:border-box}
html,body{margin:0;min-height:100%}
body{
  min-height:100vh;min-height:100dvh;display:grid;place-items:center;
  padding:max(24px,env(safe-area-inset-top)) max(20px,env(safe-area-inset-right)) max(24px,env(safe-area-inset-bottom)) max(20px,env(safe-area-inset-left));
  background:var(--f-bg);color:var(--f-ink);font:16px/1.6 var(--f-font-body);
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;
}
body::before{
  content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;
  background:
    radial-gradient(60% 50% at 50% 38%,var(--f-glow-soft),transparent 70%),
    linear-gradient(180deg,color-mix(in srgb,var(--f-bg) 72%,transparent),var(--f-bg) 78%),
    url("${at('previews/Night.jpg')}") center 30%/cover no-repeat;
  opacity:.9;
}
html[data-theme="day"] body::before{background:
    radial-gradient(60% 50% at 50% 38%,var(--f-glow-soft),transparent 70%),
    linear-gradient(180deg,color-mix(in srgb,var(--f-bg) 70%,transparent),var(--f-bg) 78%),
    url("${at('previews/Day.jpg')}") center 30%/cover no-repeat}
main{width:100%;max-width:560px;text-align:center}
.cat{width:min(132px,34vw);height:auto;margin:0 auto 18px;display:block;filter:drop-shadow(0 14px 30px rgba(236,191,224,.28));animation:float 5.5s var(--f-ease) infinite}
.cat .eye{transform-box:fill-box;transform-origin:center;animation:blink 6s infinite}
.cat .spark{transform-box:fill-box;transform-origin:center;animation:twinkle 2.8s ease-in-out infinite}
.eyebrow{margin:0 0 10px;font-size:var(--f-text-label);letter-spacing:var(--f-track-label);text-transform:uppercase;color:var(--f-ink-faint)}
.eyebrow b{color:var(--f-glow);font-weight:600}
h1{margin:0 0 14px;font:italic 400 clamp(34px,8vw,52px)/1.08 var(--f-font-display);letter-spacing:-.01em;text-wrap:balance}
.lede{margin:0 auto 26px;max-width:42ch;color:var(--f-ink-dim);text-wrap:pretty}
.path{display:inline-block;max-width:100%;overflow-wrap:anywhere;padding:1px 8px;border-radius:8px;background:var(--f-glow-soft);border:1px solid var(--f-line);color:var(--f-ink);font:.88em/1.5 ui-monospace,SFMono-Regular,Consolas,monospace}
.guess{margin:-8px 0 22px}
.guess[hidden]{display:none}
.guess a{color:var(--f-glow);text-underline-offset:3px}
.actions{display:flex;flex-wrap:wrap;justify-content:center;gap:10px 12px}
.btn{
  display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 20px;
  border-radius:var(--f-radius-pill);border:1px solid var(--f-line-strong);background:var(--f-glass);color:var(--f-ink);
  font:inherit;font-size:14.5px;letter-spacing:.02em;text-decoration:none;white-space:nowrap;
  -webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);
  transition:border-color var(--f-dur) var(--f-ease),background-color var(--f-dur) var(--f-ease),box-shadow var(--f-dur) var(--f-ease),transform var(--f-dur-fast) var(--f-ease);
}
.btn:hover{border-color:var(--f-glow);box-shadow:var(--f-halo);transform:translateY(-1px)}
.btn:active{transform:scale(.97)}
.btn:focus-visible,.foot a:focus-visible,.guess a:focus-visible{outline:2px solid var(--f-glow);outline-offset:3px}
.btn--main{background:var(--f-glow);border-color:var(--f-glow);color:var(--f-on-glow);font-weight:600}
.btn--main:hover{background:var(--f-glow)}
.btn svg{width:17px;height:17px;flex:none}
.foot{margin:34px 0 0;font-size:13.5px;color:var(--f-ink-faint)}
.foot a{color:var(--f-ink-dim);text-decoration:none;border-bottom:1px solid var(--f-line-strong);transition:color var(--f-dur) var(--f-ease),border-color var(--f-dur) var(--f-ease)}
.foot a:hover{color:var(--f-glow);border-color:var(--f-glow)}
.foot .sep{margin:0 8px;opacity:.5}
.rise{animation:rise var(--f-dur-slow) var(--f-ease) both}
.rise:nth-child(2){animation-delay:60ms}.rise:nth-child(3){animation-delay:120ms}.rise:nth-child(4){animation-delay:180ms}
.rise:nth-child(5){animation-delay:240ms}.rise:nth-child(6){animation-delay:300ms}.rise:nth-child(7){animation-delay:360ms}
@keyframes rise{from{opacity:0;transform:translateY(12px)}}
@keyframes float{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-8px) rotate(2deg)}}
@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
@keyframes twinkle{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.45;transform:scale(.7) rotate(45deg)}}
@media (max-width:420px){.actions{flex-direction:column;align-items:stretch}.btn{width:100%}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<main>
  <svg class="cat rise" viewBox="0 0 64 64" role="img" aria-label="Feline cat">
    <defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6d3ec"/><stop offset="1" stop-color="#d9a2d0"/></linearGradient></defs>
    <path fill="url(#c)" d="M13.2 12.6c.8-1 2.3-1.1 3.3-.3l8.5 7.4a25 25 0 0 1 14 0l8.5-7.4c1-.8 2.5-.7 3.3.3.4.5.6 1.2.5 1.8l-1.5 13.8A18.6 18.6 0 0 1 52.5 38c0 10-9.2 16.5-20.5 16.5S11.5 48 11.5 38c0-3.6 1-7 2.7-9.8l-1.5-13.8c-.1-.6.1-1.3.5-1.8z"/>
    <ellipse class="eye" cx="24.2" cy="37.2" rx="2.6" ry="3.1" fill="#2a1438"/>
    <ellipse class="eye" cx="39.8" cy="37.2" rx="2.6" ry="3.1" fill="#2a1438"/>
    <path fill="#b8578f" d="M32 42.6c-1.5 0-2.6.5-2.6 1.2 0 .9 1.5 2 2.6 2s2.6-1.1 2.6-2c0-.7-1.1-1.2-2.6-1.2z"/>
    <path class="spark" fill="#ffd59a" d="M52 7.5l1.1 2.7 2.7 1.1-2.7 1.1L52 15.1l-1.1-2.7-2.7-1.1 2.7-1.1z"/>
  </svg>
  <p class="eyebrow rise"><b>404</b> · Page not found</p>
  <h1 class="rise">This page wandered off.</h1>
  <p class="lede rise">Like a cat at closing time, <span class="path" id="path">this page</span> isn’t where you’d expect. The bakery is still open, though.</p>
  <p class="guess rise" id="guess" hidden></p>
  <div class="actions rise">
    <a class="btn btn--main" href="${at('./')}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.8 20 7.4v9.2L12 21.2 4 16.6V7.4z"/><path d="M4 7.4 12 12l8-4.6M12 12v9.2"/></svg>Enter the 3D bakery</a>
    <a class="btn" href="${at('lite.html')}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h5"/></svg>Read the résumé</a>
    ${profile.cv ? `<a class="btn" href="${at(profile.cv)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M5 19.5h14"/></svg>CV (PDF)</a>` : ''}
  </div>
  <p class="foot rise">${esc(profile.name)}${[
    profile.linkedin && ext(profile.linkedin, `${profile.name} on LinkedIn`, 'LinkedIn'),
    profile.github && ext(profile.github, `${profile.name} on GitHub`, 'GitHub'),
    profile.email && ext('mailto:' + profile.email, `Email ${profile.name}`, 'Email'),
  ].filter(Boolean).map((a) => `<span class="sep" aria-hidden="true">·</span>${a}`).join('')}</p>
</main>
<script>
(function () {
  var base = ${JSON.stringify(BASE)}, sections = ${JSON.stringify(sections)};
  var path = decodeURIComponent(location.pathname);
  var rel = path.indexOf(base) === 0 ? path.slice(base.length - 1) : path;
  document.getElementById('path').textContent = rel.length > 60 ? rel.slice(0, 57) + '…' : rel;
  // A mistyped section address (/projects, /about.html, /Experience/) → offer that section.
  var word = rel.toLowerCase().replace(/\\.html?$/, '').split('/').filter(Boolean).pop() || '';
  var hit = sections.filter(function (s) { return word === s || (word.length > 3 && s.indexOf(word) === 0); })[0];
  if (hit) {
    var g = document.getElementById('guess'), a = document.createElement('a');
    a.href = base + 'lite.html#' + hit;
    a.textContent = hit.charAt(0).toUpperCase() + hit.slice(1);
    g.append('Looking for ', a, '?');
    g.hidden = false;
  }
})();
</script>
</body>
</html>
`;
  writeFileSync(join(ROOT, '404.html'), page);
  console.log('✓ 404.html');
}

/* ── sitemap.xml + robots.txt ───────────────────────────────────────────── */
const today = new Date().toISOString().slice(0, 10);
const pages = [['', '1.0'], ['lite.html', '0.9'], [profile.cv || '', '0.6']].filter(([p], i) => i === 0 || p);
writeFileSync(join(ROOT, 'sitemap.xml'),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n`
  + pages.map(([p, pr]) => `  <url><loc>${esc(abs(p || './'))}</loc><lastmod>${today}</lastmod><priority>${pr}</priority></url>`).join('\n')
  + `\n</urlset>\n`);
console.log('✓ sitemap.xml');
writeFileSync(join(ROOT, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${abs('sitemap.xml')}\n`);
console.log('✓ robots.txt');
console.log(`\nSite URL: ${SITE}  (change site.url in content.js if this is wrong)`);
