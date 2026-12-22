import { esc, icon, qs, setText } from '../../shell';
import type { PrefsSection } from './section';

const T = {
  title: 'Agent dock',
  text: 'Claude Code, the other agent programs and the assistant work in the dock at the edge of the window.',
  label: 'Agent dock tour',
  again: 'Show agent dock tour again',
  hint: 'A short tour of the agent dock. It shows by itself once.',
  next: 'The tour starts the next time you open the agent dock.',
};

export const dockSection: PrefsSection = {
  id: 'dock',
  html: () => `
    <div class="card-head">${icon('terminal')}<h2 id="prefs-dock">${esc(T.title)}</h2><span></span></div>
    <p>${esc(T.text)}</p>
    <div class="prefs-row">
      <span class="prefs-label">${esc(T.label)}</span>
      <div class="prefs-control"><button class="btn" type="button" data-act="tour" aria-describedby="prefs-tour-hint">${esc(T.again)}</button></div>
      <p class="prefs-hint" id="prefs-tour-hint" role="status">${esc(T.hint)}</p>
    </div>`,
  mount(box, ctx) {
    qs(box, '[data-act="tour"]').addEventListener('click', () => {
      if (!ctx.dock.tour()) setText(qs(box, '#prefs-tour-hint'), T.next);
    });
    return () => undefined;
  },
};
