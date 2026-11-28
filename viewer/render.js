// Shared DOM builders for portfolio entries. Used by the 2D page and the 3D panels.
// All text goes through textContent, so content.js can never inject HTML.
// Several patterns (collapsible bullets, copy-email, card glow, picture viewer, tech icons)
// are adapted from Nicholas Xydis's koi portfolio, with his permission.

export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children.flat()) if (c) node.append(c);
  return node;
}

const ICONS = {
  mail: '<path d="M3.5 6.5h17v11h-17z"/><path d="m4 7 8 6 8-6"/>',
  github: '<path d="M9 19c-4 1.3-4-2-6-2.5m12 4.5v-3.4a3 3 0 0 0-.8-2.3c2.7-.3 5.5-1.3 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.3 4.3 0 0 0-.1-3.2s-1-.3-3.4 1.3a11.6 11.6 0 0 0-6 0C6.6 2.3 5.6 2.6 5.6 2.6a4.3 4.3 0 0 0-.1 3.2A4.6 4.6 0 0 0 4.2 9c0 4.6 2.8 5.6 5.5 6a3 3 0 0 0-.8 2.2V21"/>',
  linkedin: '<path d="M4 9.5h3.2V20H4zM5.6 4a1.8 1.8 0 1 1 0 3.6 1.8 1.8 0 0 1 0-3.6zM10 9.5h3v1.5c.5-.9 1.7-1.8 3.4-1.8 3.3 0 3.6 2.1 3.6 4.6V20h-3.2v-5.4c0-1.3 0-2.9-1.8-2.9s-2 1.4-2 2.8V20H10z"/>',
  download: '<path d="M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M5 19.5h14"/>',
  globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.3 3.6 5.1 3.6 8.5s-1.2 6.2-3.6 8.5c-2.4-2.3-3.6-5.1-3.6-8.5s1.2-6.2 3.6-8.5z"/>',
  pin: '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 1 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
  cube: '<path d="M12 2.8 20 7.4v9.2l-8 4.6-8-4.6V7.4z"/><path d="M4 7.4 12 12l8-4.6M12 12v9.2"/>',
  chevron: '<path d="m7 10 5 5 5-5"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  expand: '<path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/>',
  camera: '<path d="M4 8.5A1.5 1.5 0 0 1 5.5 7h2.2l1.4-2h5.8l1.4 2h2.2A1.5 1.5 0 0 1 20 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5z"/><circle cx="12" cy="13" r="3.4"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/>',
  moon: '<path d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z"/>',
};

export function icon(name, size = 18) {
  const span = document.createElement('span');
  span.className = 'f-icon';
  span.innerHTML = `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${ICONS[name]}</svg>`;
  return span;
}

/* ── Tech icons (Simple Icons, CC0) ─────────────────────────────────────── */
// Name as written in content.js → file in icons/tech/. Unknown names simply show no icon.
const TECH = {
  'python': 'python', 'javascript': 'javascript', 'typescript': 'typescript', 'react': 'react',
  'next.js': 'nextdotjs', 'vite': 'vite', 'webgl': 'webgl', 'three.js': 'threedotjs', 'blender': 'blender',
  'figma': 'figma', 'git': 'git', 'github': 'github', 'github actions': 'githubactions', 'docker': 'docker',
  'linux': 'linux', 'unity': 'unity', 'c++': 'cplusplus', '.net': 'dotnet', 'c#': 'dotnet', 'postgresql': 'postgresql',
  'sqlite': 'sqlite', 'mysql': 'mysql', 'mongodb': 'mongodb', 'node.js': 'nodedotjs', 'html': 'html5', 'html5': 'html5',
  'tailwind': 'tailwindcss', 'tailwind css': 'tailwindcss', 'sass': 'sass', 'kotlin': 'kotlin', 'swift': 'swift',
  'go': 'go', 'rust': 'rust', 'php': 'php', 'c': 'c', 'pytorch': 'pytorch', 'tensorflow': 'tensorflow',
  'scikit-learn': 'scikitlearn', 'pandas': 'pandas', 'numpy': 'numpy', 'jupyter': 'jupyter', 'flask': 'flask',
  'django': 'django', 'fastapi': 'fastapi', 'nginx': 'nginx', 'jest': 'jest', 'vercel': 'vercel',
  'cloudflare': 'cloudflare', 'firebase': 'firebase', 'supabase': 'supabase', 'godot': 'godotengine',
  'unreal engine': 'unrealengine', 'photoshop': 'adobephotoshop', 'illustrator': 'adobeillustrator', 'canva': 'canva',
  'notion': 'notion', 'arduino': 'arduino', 'raspberry pi': 'raspberrypi', 'r': 'r', 'latex': 'latex',
  'bash': 'gnubash', 'streamlit': 'streamlit', 'duckdb': 'duckdb', 'pycharm': 'pycharm', 'roblox': 'roblox', 'roblox studio': 'robloxstudio', 'luau': 'roblox', 'vue': 'vuedotjs', 'svelte': 'svelte', 'angular': 'angular', 'android studio': 'androidstudio',
};
let techBase = './icons/tech/';
export function setTechBase(path) { techBase = path; }
export function techIcon(name) {
  const file = TECH[String(name).replace(/[\[\]]/g, '').toLowerCase().trim()];
  if (!file) return null;
  const span = el('span', { class: 'f-tech', 'aria-hidden': 'true' });
  // Absolute URL: a relative url() inside a CSS variable would resolve against the stylesheet's folder.
  span.style.setProperty('--icon', `url("${new URL(`${techBase}${file}.svg`, document.baseURI).href}")`);
  return span;
}

const isPlaceholder = (s) => typeof s === 'string' && /^\[.*\]$/.test(s.trim());

/* ── Contact links, with click-to-copy email ────────────────────────────── */
export function contactLinks(profile) {
  const list = el('ul', { class: 'f-contacts' });
  const add = (href, name, label, copy) => {
    if (!href) return;
    const external = href.startsWith('http');
    const a = el('a', { class: 'f-iconbtn', href, 'aria-label': label, title: label,
      ...(external ? { target: '_blank', rel: 'noopener noreferrer' } : {}) }, icon(name, 19));
    const li = el('li', { class: 'f-contact' }, a);
    if (copy && navigator.clipboard) {
      a.addEventListener('click', () => {
        navigator.clipboard.writeText(copy).then(() => {
          a.replaceChildren(icon('check', 19));
          const tip = el('span', { class: 'f-copied', role: 'status', text: 'Email copied' });
          li.append(tip);
          setTimeout(() => { a.replaceChildren(icon(name, 19)); tip.remove(); }, 1600);
        }).catch(() => {});
      });
    }
    list.append(li);
  };
  add(profile.email && `mailto:${profile.email}`, 'mail', 'Email', profile.email);
  add(profile.github, 'github', 'GitHub');
  add(profile.linkedin, 'linkedin', 'LinkedIn');
  return list;
}

/* ── Logo badge: image if given, else a monogram ────────────────────────── */
function monogram(text) {
  const clean = String(text || '').replace(/[\[\]]/g, '').trim();
  const letters = clean.split(/\s+/).filter(w => /^[A-Za-zÀ-ÿ0-9]/.test(w)).slice(0, 2).map(w => w[0]).join('') || '·';
  return el('span', { class: 'f-mono', 'aria-hidden': 'true', text: letters.toUpperCase() });
}
function logo(src, fallbackText) {
  if (!src) return monogram(fallbackText);
  const wrap = el('span', { class: 'f-logo', 'aria-hidden': 'true' });
  const img = el('img', { src, alt: '', width: 44, height: 44, loading: 'lazy', decoding: 'async' });
  img.addEventListener('error', () => wrap.replaceWith(monogram(fallbackText)), { once: true });
  wrap.append(img);
  return wrap;
}

/* ── Bullets that fold after `visible`, with a smooth height animation ──── */
let uid = 0;
export function bullets(items = [], visible = 2) {
  if (!items.length) return null;
  const id = `f-more-${++uid}`;
  const first = el('ul', { class: 'f-bullets' }, items.slice(0, visible).map(b => el('li', { text: b })));
  if (items.length <= visible) return first;
  const extra = items.length - visible;
  const rest = el('div', { class: 'f-fold', id, 'aria-hidden': 'true' },
    el('div', {}, el('ul', { class: 'f-bullets f-bullets--rest' }, items.slice(visible).map(b => el('li', { text: b })))));
  rest.inert = true;
  const label = el('span', { text: `Show ${extra} more` });
  const toggle = el('button', { type: 'button', class: 'f-more', 'aria-expanded': 'false', 'aria-controls': id }, icon('chevron', 14), label);
  toggle.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(open));
    rest.setAttribute('aria-hidden', String(!open));
    rest.inert = !open;
    rest.classList.toggle('is-open', open);
    label.textContent = open ? 'Show less' : `Show ${extra} more`;
  });
  return el('div', {}, first, rest, toggle);
}

export function tags(list = []) {
  if (!list.length) return null;
  return el('ul', { class: 'f-tags', 'aria-label': 'Skills used' }, list.map(t => el('li', {}, techIcon(t), el('span', { text: t }))));
}

export function entryLinks(links = {}, name = '') {
  const out = el('div', { class: 'f-links' });
  if (links.website) out.append(el('a', { class: 'f-chip', href: links.website, target: '_blank', rel: 'noopener noreferrer', 'aria-label': `${name} website` }, icon('globe', 14), el('span', { text: 'Website' })));
  if (links.github) out.append(el('a', { class: 'f-chip', href: links.github, target: '_blank', rel: 'noopener noreferrer', 'aria-label': `${name} on GitHub` }, icon('github', 14), el('span', { text: 'GitHub' })));
  return out.children.length ? out : null;
}

/* ── Cursor-following border glow (skipped for touch and reduced motion) ── */
const fine = matchMedia('(hover: hover) and (pointer: fine)');
const still = matchMedia('(prefers-reduced-motion: reduce)');
export function glow(card) {
  card.append(el('span', { class: 'f-glow', 'aria-hidden': 'true' }));
  card.addEventListener('pointermove', (e) => {
    if (!fine.matches || still.matches) return;
    const r = card.getBoundingClientRect();
    card.style.setProperty('--gx', `${e.clientX - r.left}px`);
    card.style.setProperty('--gy', `${e.clientY - r.top}px`);
    card.classList.add('is-glowing');
  });
  card.addEventListener('pointerleave', () => card.classList.remove('is-glowing'));
  return card;
}

/* ── Picture viewer (one shared <dialog>; a gallery when given several pictures) ── */
let viewer, gallery = [], at = 0;
function showAt(i, dir = 0) {
  at = (i + gallery.length) % gallery.length;
  const { src, alt } = gallery[at];
  const [img, cap] = viewer.querySelector('figure').children;
  img.src = src; img.alt = alt;
  cap.textContent = gallery.length > 1 ? `${at + 1} / ${gallery.length}  ·  ${alt}` : alt;
  viewer.setAttribute('aria-label', alt);
  if (dir && !still.matches) img.animate([{ opacity: 0, transform: `translateX(${dir * 18}px)` }, { opacity: 1, transform: 'none' }], { duration: 280, easing: 'cubic-bezier(.22,.61,.36,1)' });
  if (gallery.length > 1) new Image().src = gallery[(at + 1) % gallery.length].src;   // preload the next one
}
function openViewer(items, index, returnFocus) {
  if (!viewer) {
    const img = el('img', { class: 'f-viewer-img', alt: '' });
    const cap = el('figcaption', { class: 'f-viewer-cap', 'aria-live': 'polite' });
    const close = el('button', { type: 'button', class: 'f-iconbtn f-viewer-close', 'aria-label': 'Close picture', title: 'Close' }, icon('close', 16));
    const prev = el('button', { type: 'button', class: 'f-iconbtn f-viewer-nav f-viewer-prev', 'aria-label': 'Previous picture', title: 'Previous' }, icon('chevron', 18));
    const next = el('button', { type: 'button', class: 'f-iconbtn f-viewer-nav f-viewer-next', 'aria-label': 'Next picture', title: 'Next' }, icon('chevron', 18));
    const fig = el('figure', { class: 'f-viewer-fig' }, img, cap);
    viewer = el('dialog', { class: 'f-viewer' }, fig, prev, next, close);
    viewer.addEventListener('click', (e) => { if (e.target === viewer) viewer.close(); });
    close.addEventListener('click', () => viewer.close());
    prev.addEventListener('click', () => showAt(at - 1, -1));
    next.addEventListener('click', () => showAt(at + 1, 1));
    viewer.addEventListener('keydown', (e) => {
      // Escape closes only the picture, not the 3D section panel underneath it.
      if (e.key === 'Escape') { e.stopPropagation(); return; }
      if (gallery.length < 2) return;
      if (e.key === 'ArrowLeft') { e.preventDefault(); showAt(at - 1, -1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); showAt(at + 1, 1); }
    });
    // Swipe left/right on touch screens.
    let x0 = null;
    fig.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
    fig.addEventListener('pointerup', (e) => {
      if (x0 === null || gallery.length < 2) return;
      const dx = e.clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) showAt(at + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
    });
    viewer.addEventListener('close', () => viewer._return?.focus({ preventScroll: true }));
    document.body.append(viewer);
  }
  gallery = items;
  viewer.classList.toggle('is-gallery', items.length > 1);
  showAt(index);
  viewer._return = returnFocus;
  viewer.showModal();
}

/* ── A strip of photo thumbnails; each opens the gallery at that photo ──── */
export function thumbs(images = [], title = '') {
  if (!images.length) return null;
  const photos = images.map(i => ({ src: i.src, alt: i.alt || title }));
  return el('ul', { class: 'f-thumbs', 'aria-label': `Photos: ${title}` }, photos.map((ph, i) => {
    const btn = el('button', { type: 'button', class: 'f-thumb', 'aria-label': `Open photo ${i + 1} of ${photos.length}: ${ph.alt}`, 'aria-haspopup': 'dialog' },
      el('img', { src: ph.src, alt: '', loading: 'lazy', decoding: 'async', width: 120, height: 80 }));
    btn.addEventListener('click', () => openViewer(photos, i, btn));
    return el('li', {}, btn);
  }));
}

/* ── A row entry (education, experience, activities) ────────────────────── */
// `org` picks which field names the organisation for the badge:
// education → the school (title), experience → the company (subtitle).
export function row(entry, { headingLevel = 'h3', org = 'title' } = {}) {
  const meta = [entry.dates, entry.place].filter(Boolean).join('  ·  ');
  return el('li', { class: 'f-row' + (isPlaceholder(entry.title) ? ' is-placeholder' : '') },
    el('div', { class: 'f-row-head' },
      logo(entry.logo, entry[org] || entry.title),
      el('div', {},
        el(headingLevel, { class: 'f-row-title', text: entry.title }),
        entry.subtitle && el('p', { class: 'f-row-sub', text: entry.subtitle }),
        meta && el('p', { class: 'f-row-meta', text: meta }),
      ),
    ),
    el('div', { class: 'f-row-body' }, bullets(entry.bullets), thumbs(entry.images, entry.title), tags(entry.tags), entryLinks(entry.links, entry.title)),
  );
}

/* ── A project card ─────────────────────────────────────────────────────── */
export function projectCard(p, { night = true, headingLevel = 'h3', zoom = true } = {}) {
  const src = night && p.imageNight ? p.imageNight : p.image;
  let picture;
  if (p.images?.length) {
    // Photo set: the first is the cover; selecting it opens the gallery.
    const photos = p.images.map(i => ({ src: i.src, alt: i.alt || p.title }));
    const [first] = p.images;
    const img = el('img', { src: first.src, alt: photos[0].alt, loading: 'lazy', decoding: 'async', width: 960, height: 600 });
    if (first.position) img.style.objectPosition = first.position;
    const count = photos.length > 1 && el('span', { class: 'f-card-count', 'aria-hidden': 'true' }, icon('camera', 14), el('span', { text: `${photos.length} photos` }));
    picture = zoom
      ? el('button', { type: 'button', class: 'f-card-pic', 'aria-label': `Open photos: ${p.title} (${photos.length})`, 'aria-haspopup': 'dialog' }, img, count,
          el('span', { class: 'f-card-hint', 'aria-hidden': 'true' }, icon('expand', 14)))
      : el('div', { class: 'f-card-pic' }, img, count);
    if (zoom) picture.addEventListener('click', () => openViewer(photos, 0, picture));
  } else if (src) {
    const img = el('img', { src, alt: p.title, loading: 'lazy', decoding: 'async', width: 960, height: 600, 'data-day': p.image || '', 'data-night': p.imageNight || '' });
    if (p.imageFit) img.style.objectFit = p.imageFit;
    if (p.imagePosition) img.style.objectPosition = p.imagePosition;
    picture = zoom
      ? el('button', { type: 'button', class: 'f-card-pic', 'aria-label': `Open picture: ${p.title}`, 'aria-haspopup': 'dialog' }, img,
          el('span', { class: 'f-card-hint', 'aria-hidden': 'true' }, icon('expand', 14)))
      : el('div', { class: 'f-card-pic' }, img);
    if (p.imageBg) picture.style.background = p.imageBg;
    if (zoom) picture.addEventListener('click', () => openViewer([{ src: img.currentSrc || img.src, alt: p.title }], 0, picture));
  } else if (p.imageSlot) {
    // Reserved spot for a photo that will be added later.
    picture = el('div', { class: 'f-card-pic is-slot', 'aria-hidden': 'true' }, icon('camera', 26), el('span', { text: p.imageSlot }));
  } else {
    picture = el('div', { class: 'f-card-pic is-empty', 'aria-hidden': 'true' }, monogram(p.title));
  }
  const card = el('article', { class: 'f-card' + (isPlaceholder(p.title) ? ' is-placeholder' : '') },
    picture,
    el('div', { class: 'f-card-text' },
      el('div', { class: 'f-card-head' },
        p.logo ? logo(p.logo, p.title) : null,
        el('div', {},
          el(headingLevel, { class: 'f-card-title', text: p.title }),
          p.subtitle && el('p', { class: 'f-row-sub', text: p.subtitle }),
          p.dates && el('p', { class: 'f-row-meta', text: p.dates }),
        ),
      ),
      bullets(p.bullets),
      tags(p.tags),
      entryLinks(p.links, p.title),
    ),
  );
  return glow(card);
}

/* ── Theme helpers shared by both pages (per visit, like a light switch) ── */
export const THEME_KEY = 'feline-theme';
export function storedTheme() {
  try { const v = sessionStorage.getItem(THEME_KEY); return v === 'day' || v === 'night' ? v : null; } catch { return null; }
}
export function saveTheme(theme) {
  try { sessionStorage.setItem(THEME_KEY, theme); } catch { /* private mode */ }
}
