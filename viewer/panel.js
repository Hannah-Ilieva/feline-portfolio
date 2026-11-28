// Real portfolio content for the 3D section panels (About / Projects / Experience / Education).
import { profile, education, credentials, experience, projects, competitions, activities, volunteer, skills } from '../content.js';
import { el, icon, contactLinks, row, projectCard, techIcon } from './render.js';

export function panelContent(key, { night = true } = {}) {
  const wrap = el('div', { class: 'f-panel-content' });
  if (key === 'about') {
    wrap.append(el('p', { class: 'p-name', text: profile.name }),
      el('p', { class: 'p-loc' }, icon('pin', 13), el('span', { text: profile.location })));
    profile.bio.forEach((p, i) => wrap.append(el('p', { class: 'p-bio' + (i === profile.bio.length - 1 ? ' is-strong' : ''), text: p })));
    const actions = el('div', { class: 'p-actions' }, contactLinks(profile));
    if (profile.cv) actions.append(el('a', { class: 'f-chip', href: profile.cv, target: '_blank', rel: 'noopener' }, icon('download', 14), el('span', { text: 'CV' })));
    wrap.append(actions);
    wrap.append(el('h3', { class: 'p-sub', text: 'Skills' }));
    skills.forEach(({ group, items }) => wrap.append(el('p', { class: 'p-skill-group', text: group }),
      el('ul', { class: 'f-tags' }, items.map(s => el('li', {}, techIcon(s), el('span', { text: s }))))));
  } else if (key === 'education') {
    wrap.append(el('ul', { class: 'f-rows' }, education.map(e => row(e, { org: 'title' }))));
    if (credentials.length) wrap.append(el('h3', { class: 'p-sub', text: 'Actuarial exams & certifications' }),
      el('ul', { class: 'f-rows f-rows--compact' }, credentials.map(e => row(e, { org: 'subtitle' }))));
  } else if (key === 'experience') {
    wrap.append(el('ul', { class: 'f-rows' }, experience.map(e => row(e, { org: 'subtitle' }))));
    for (const [label, list] of [['Activities', activities], ['Volunteer work', volunteer]]) {
      if (!list.length) continue;
      wrap.append(el('h3', { class: 'p-sub', text: label }), el('ul', { class: 'f-rows' }, list.map(e => row(e, { org: 'subtitle' }))));
    }
  } else if (key === 'competitions') {
    // Compact rows so all competitions are visible at a glance. Entries with photos get a
    // thumbnail strip that opens the same gallery as the 2D page's photo cards.
    wrap.append(el('ul', { class: 'f-rows' }, competitions.map(e => row(e, { org: 'title' }))));
  } else if (key === 'projects') {
    wrap.append(el('div', { class: 'f-cards f-cards--panel' }, projects.map(p => projectCard(p, { night }))));
  }
  wrap.append(el('a', { class: 'p-2d', href: `./lite.html#${key}` }, el('span', { text: 'Read it all on the 2D page' }), el('span', { 'aria-hidden': 'true', text: '→' })));
  return wrap;
}
