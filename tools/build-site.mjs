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
