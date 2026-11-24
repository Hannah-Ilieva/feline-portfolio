// Intro screen for the 3D bakery: loading progress → "Enter the bakery", with a 2D escape hatch.
// The scene renders behind the gate the whole time, so entering is instant.
import { profile } from '../content.js';

const root = document.getElementById('gate');
const bar = root.querySelector('.g-ring-fill');
const pct = root.querySelector('[data-g-pct]');
const title = root.querySelector('[data-g-title]');
const line = root.querySelector('[data-g-line]');
const enter = root.querySelector('[data-g-enter]');
const credit = root.querySelector('[data-g-credit]');
const RING = 2 * Math.PI * 46;

credit.textContent = [profile.name, profile.tagline].filter(s => s && !/^\[.*\]$/.test(s)).join('  ·  ') || 'A portfolio in a lavender bakery';
bar.style.strokeDasharray = `${RING}`;
bar.style.strokeDashoffset = `${RING}`;

let shown = 0, target = 0, raf = 0;
function tick() {
  shown += (target - shown) * .18;
  if (Math.abs(target - shown) < .002) shown = target;
  bar.style.strokeDashoffset = `${RING * (1 - shown)}`;
  pct.textContent = `${Math.round(shown * 100)}%`;
  raf = shown === target ? 0 : requestAnimationFrame(tick);
}

function skipIntro() {
  try { if (sessionStorage.getItem('feline-entered')) return true; } catch { /* ignore */ }
  return location.hash.length > 1;   // deep links (#projects, #bridge…) go straight in
}

export const gate = {
  progress(fraction) {
    target = Math.max(target, Math.min(.97, fraction));
    if (!raf) raf = requestAnimationFrame(tick);
  },
  ready(onEnter) {
    target = 1; if (!raf) raf = requestAnimationFrame(tick);
    const go = () => {
      try { sessionStorage.setItem('feline-entered', '1'); } catch { /* ignore */ }
      root.classList.add('is-leaving');
      root.addEventListener('transitionend', () => { root.hidden = true; }, { once: true });
      setTimeout(() => { root.hidden = true; }, 900);   // in case transitions are disabled
      onEnter?.();
    };
    if (skipIntro()) { root.hidden = true; onEnter?.(); return; }
    root.classList.add('is-ready');
    title.textContent = 'The bakery is open.';
    line.textContent = 'Nine cats are on shift. Miette has the kettle on.';
    enter.hidden = false;
    enter.addEventListener('click', go, { once: true });
    enter.focus({ preventScroll: true });
  },
  fail() {
    root.hidden = false;
    root.classList.add('is-failed');
    title.textContent = 'The ovens wouldn’t light.';
    line.textContent = 'The 3D bakery couldn’t start on this device. The 2D version has everything.';
    enter.hidden = true;
    root.querySelector('[data-g-2d]').classList.add('is-primary');
  },
};
