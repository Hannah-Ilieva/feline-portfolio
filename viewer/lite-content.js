// Everything the 2D page shows, built from content.js.
// Shared by lite.js (in the browser) and tools/build-site.mjs (which writes the same
// markup into lite.html so search engines and link previews see the full page).
import { profile, education, credentials, experience, projects, competitions, activities, volunteer, skills } from '../content.js';
import { el, icon, contactLinks, row, projectCard, techIcon } from './render.js';

// Returns { elementId: [nodes or strings] } for every container in lite.html.
export function liteContent({ night = true } = {}) {
  const actions = [contactLinks(profile)];
  if (profile.cv) actions.push(el('a', { class: 'l-pill l-cv', href: profile.cv, target: '_blank', rel: 'noopener' }, icon('download', 16), el('span', { text: 'CV' })));
  actions.push(el('a', { class: 'l-pill l-world l-world--hero', href: './', 'data-enter-3d': true, 'aria-label': 'Open the 3D bakery' }, icon('cube', 16), el('span', { text: '3D' })));

  return {
    'hero-location': [icon('pin', 14), el('span', { text: profile.location })],
    'hero-name': [profile.name],
    'hero-bio': profile.bio.map((p, i) => el('p', { text: p, class: i === profile.bio.length - 1 ? 'is-strong' : null })),
    'hero-actions': actions,
    'education-list': education.map(e => row(e)),
    'credentials-list': credentials.map(e => row(e, { org: 'subtitle' })),
    'experience-list': experience.map(e => row(e, { org: 'subtitle' })),
    'projects-list': projects.map(p => projectCard(p, { night })),
    'competitions-list': competitions.map(p => projectCard(p, { night })),
    'activities-list': activities.map(e => row(e, { org: 'subtitle' })),
    'volunteer-list': volunteer.map(e => row(e, { org: 'subtitle' })),
    'skills-list': skills.map(({ group, items }) =>
      el('div', {}, el('dt', { text: group }), el('dd', {}, el('ul', { class: 'f-tags f-tags--lg' }, items.map(s => el('li', {}, techIcon(s), el('span', { text: s }))))))),
    'footer-line': [`© ${new Date().getFullYear()} ${profile.name}`],
  };
}

// Optional sections that stay hidden while empty.
export const optionalSections = { activities: activities.length > 0, volunteer: volunteer.length > 0 };
