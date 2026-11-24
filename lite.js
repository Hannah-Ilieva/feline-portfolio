import { profile, education, credentials, experience, projects, competitions, activities, volunteer, skills } from './content.js';
import { el, icon, contactLinks, row, projectCard, techIcon, storedTheme, saveTheme } from './viewer/render.js';

const $ = (id) => document.getElementById(id);
const root = document.documentElement;
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const isNight = () => root.dataset.theme !== 'day';

/* ── Content ─────────────────────────────────────────────────────────────── */
document.title = `${profile.name.replace(/[\[\]]/g, '')} · Feline`;
$('hero-location').append(icon('pin', 14), el('span', { text: profile.location }));
$('hero-name').textContent = profile.name;
profile.bio.forEach((p, i) => $('hero-bio').append(el('p', { text: p, class: i === profile.bio.length - 1 ? 'is-strong' : null })));

const actions = $('hero-actions');
actions.append(contactLinks(profile));
if (profile.cv) actions.append(el('a', { class: 'l-pill l-cv', href: profile.cv, target: '_blank', rel: 'noopener' }, icon('download', 16), el('span', { text: 'CV' })));
actions.append(el('a', { class: 'l-pill l-world l-world--hero', href: './', 'data-enter-3d': true, 'aria-label': 'Open the 3D bakery' }, icon('cube', 16), el('span', { text: '3D' })));

education.forEach(e => $('education-list').append(row(e)));
credentials.forEach(e => $('credentials-list').append(row(e, { org: 'subtitle' })));
experience.forEach(e => $('experience-list').append(row(e, { org: 'subtitle' })));
projects.forEach(p => $('projects-list').append(projectCard(p, { night: isNight() })));
competitions.forEach(p => $('competitions-list').append(projectCard(p, { night: isNight() })));
if (activities.length) {
  activities.forEach(e => $('activities-list').append(row(e, { org: 'subtitle' })));
  $('activities').hidden = false;
  document.querySelector('[data-nav="activities"]').hidden = false;
}
if (volunteer.length) {
  volunteer.forEach(e => $('volunteer-list').append(row(e, { org: 'subtitle' })));
  $('volunteer').hidden = false;
  document.querySelector('[data-nav="volunteer"]').hidden = false;
}
skills.forEach(({ group, items }) => $('skills-list').append(
  el('div', {}, el('dt', { text: group }), el('dd', {}, el('ul', { class: 'f-tags f-tags--lg' }, items.map(s => el('li', {}, techIcon(s), el('span', { text: s }))))))
));
['education-list', 'credentials-list', 'experience-list', 'projects-list', 'competitions-list', 'activities-list', 'volunteer-list', 'skills-list'].forEach(id => $(id).classList.add('l-stagger'));

// Optional photo of you: shown as a framed portrait in place of the bakery picture.
if (profile.photo) {
  const art = $('hero-art');
  art.src = profile.photo; art.alt = profile.name; art.dataset.photo = '';
  art.closest('figure').classList.add('is-photo');
}

$('footer-line').textContent = `© ${new Date().getFullYear()} ${profile.name}`;
if (profile.credit !== false) {
  $('footer-line').after(el('p', { class: 'l-footer-credit' },
    el('span', { text: 'Layout inspired by ' }),
    el('a', { href: 'https://nicholasxydis.ca/en', target: '_blank', rel: 'noopener', text: 'koi by Nicholas Xydis' })));
}

/* ── Deep links (#projects…): content is built by script, so re-align after rendering. ── */
if (location.hash.length > 1) {
  const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (target) requestAnimationFrame(() => target.scrollIntoView({ behavior: 'instant', block: 'start' }));
}

/* ── Arrived here because the 3D view can't run? Say so, gently. ─────────── */
const reason = new URLSearchParams(location.search).get('from');
if (reason) {
  const notice = $('notice');
  notice.textContent = reason === 'slow'
    ? 'This device has no graphics acceleration, so you’re seeing the 2D version. Everything is here.'
    : 'The 3D bakery couldn’t open on this device, so here’s the 2D version. Everything is here.';
  notice.hidden = false;
}
// Links into 3D carry a flag so the 3D page skips its intro if the visitor already chose.
document.querySelectorAll('[data-enter-3d]').forEach(a => a.addEventListener('click', () => {
  try { sessionStorage.setItem('feline-entered', '1'); } catch { /* ignore */ }
}));

/* ── Theme ───────────────────────────────────────────────────────────────── */
const toggle = $('theme-toggle');
const art = $('hero-art');
function applyTheme(theme) {
  root.dataset.theme = theme;
  document.querySelector('meta[name="theme-color"]').content = theme === 'day' ? '#fbf3f9' : '#170e20';
  toggle.setAttribute('aria-label', theme === 'day' ? 'Switch to night' : 'Switch to daylight');
  toggle.title = toggle.getAttribute('aria-label');
  toggle.querySelector('.l-theme-icon').replaceChildren(icon(theme === 'day' ? 'sun' : 'moon', 17));
  if (!('photo' in art.dataset)) art.src = theme === 'day' ? './previews/Day.jpg' : './previews/Night.jpg';
  document.querySelectorAll('.f-card-pic img[data-night]').forEach(img => {
    const next = theme === 'day' ? img.dataset.day : (img.dataset.night || img.dataset.day);
    if (next) img.src = next;
  });
}
applyTheme(storedTheme() || 'night');
toggle.addEventListener('click', () => {
  const next = isNight() ? 'day' : 'night';
  saveTheme(next);
  if (document.startViewTransition && !reduced.matches) document.startViewTransition(() => applyTheme(next));
  else applyTheme(next);
});

/* ── Active section + sliding pill ───────────────────────────────────────── */
const links = [...document.querySelectorAll('[data-nav]')].filter(a => !a.hidden);
const thumb = document.querySelector('.l-pillnav-thumb');
const track = document.querySelector('.l-pillnav');
let active = null, lockUntil = 0;
function setActive(id) {
  if (id === active) return;
  active = id;
  links.forEach(a => a.toggleAttribute('aria-current', a.dataset.nav === id));
  const link = links.find(a => a.dataset.nav === id);
  if (!link) return;
  thumb.style.width = `${link.offsetWidth}px`;
  thumb.style.transform = `translateX(${link.offsetLeft}px)`;
  // Keep the active pill visible when the nav scrolls sideways on phones.
  const { scrollLeft, clientWidth } = track;
  if (link.offsetLeft < scrollLeft || link.offsetLeft + link.offsetWidth > scrollLeft + clientWidth)
    track.scrollTo({ left: link.offsetLeft - 16, behavior: reduced.matches ? 'auto' : 'smooth' });
}
function compute() {
  if (performance.now() < lockUntil) return;
  const view = innerHeight, docH = document.documentElement.scrollHeight;
  const remaining = docH - view - scrollY;
  const tail = Math.min(1, Math.max(0, 1 - remaining / (view * .55)));
  const line = view * (.42 + .58 * tail);
  let current = links[0].dataset.nav;
  for (const a of links) {
    const s = document.getElementById(a.dataset.nav);
    if (s && s.getBoundingClientRect().top <= line) current = a.dataset.nav;
  }
  setActive(current);
}
// Header: hairline once scrolled; on landscape phones the brand row tucks away (koi's headerTuck idea).
const header = document.querySelector('.l-header');
const sideways = matchMedia('(max-height: 500px) and (orientation: landscape)');
function headerState() {
  header.classList.toggle('is-scrolled', scrollY > 8);
  const nav = document.querySelector('.l-nav'), brand = document.querySelector('.l-brand');
  const tuck = sideways.matches ? Math.max(0, nav.offsetTop - 6) : 0;
  header.style.setProperty('--l-tuck', `${tuck}px`);
  header.classList.toggle('is-tucked', tuck > brand.offsetTop + 4 && scrollY > 40);
}
let ticking = false;
addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { ticking = false; compute(); headerState(); }); } }, { passive: true });
sideways.addEventListener('change', headerState);
headerState();
addEventListener('resize', () => { const a = active; active = null; setActive(a || 'about'); compute(); }, { passive: true });
links.forEach(a => a.addEventListener('click', () => { lockUntil = performance.now() + 900; active = null; setActive(a.dataset.nav); }));
['wheel', 'touchstart', 'keydown'].forEach(t => addEventListener(t, () => { lockUntil = 0; }, { passive: true }));
requestAnimationFrame(() => { root.classList.add('is-ready'); compute(); });

/* ── Reveal on scroll ────────────────────────────────────────────────────── */
const reveal = [...document.querySelectorAll('[data-reveal]')];
if (!reduced.matches && 'IntersectionObserver' in window) {
  document.body.dataset.revealReady = '';
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.dataset.visible = ''; io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -8% 0px' });
  const target = location.hash && document.getElementById(location.hash.slice(1));
  reveal.forEach(s => io.observe(s));
  // Deep links (#projects) should land on already-visible content.
  if (target) reveal.forEach(s => { if (s.getBoundingClientRect().top < innerHeight * 1.2 || s === target) { s.dataset.instant = ''; s.dataset.visible = ''; } });
}
