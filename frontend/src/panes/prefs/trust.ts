import { ago, errorText, esc, icon, patchList, qs, setAttr, setText } from '../../shell';
import type { PrefsSection } from './section';
import type { Trust } from '../../shell/approval';

const T = {
  title: 'Trusted agents',
  text: 'When you answer Always allow in this project, that agent program runs its steps in that project without asking you. Making a new app, Submit, and stopping a build it did not start still ask every time. An agent outside the dock is never trusted.',
  none: 'No agent is trusted. Every step that changes something asks you first.',
  reading: 'Reading the trusted agents.',
  takeBack: 'Take back',
  taking: 'Taking back',
  given: (when: string, at: string) => `Given ${when}, ${at}`,
  void: 'Not in force: the folder was moved or replaced, so FormAnything asks again.',
  row: (program: string, project: string) => `${program} in ${project}`,
};

interface Trusts { trusts?: Trust[] }

const key = (t: Trust) => `${t.project}\u0000${t.program}`;

export const trust: PrefsSection = {
  id: 'trust',
  html: () => `
    <div class="card-head">${icon('shield')}<h2 id="prefs-trust">${esc(T.title)}</h2><span></span></div>
    <p>${esc(T.text)}</p>
    <p class="prefs-hint fa-trust-state" role="status">${esc(T.reading)}</p>
    <ul class="fa-trust-list" aria-labelledby="prefs-trust"></ul>`,
  mount(box, ctx) {
    const list = qs(box, '.fa-trust-list');
    const state = qs(box, '.fa-trust-state');
    const read = async () => {
      let rows: Trust[];
      try {
        rows = (await ctx.engine.get<Trusts>('/api/trust')).trusts ?? [];
      } catch (err) {
        setText(state, errorText(err));
        return;
      }
      setText(state, rows.length ? '' : T.none);
      state.classList.toggle('is-quiet', rows.length > 0);
      patchList(list, rows, {
        key,
        create: () => {
          const li = document.createElement('li');
          li.className = 'fa-trust-row';
          li.innerHTML = '<div class="fa-trust-what"><span class="fa-trust-name"></span><span class="fa-trust-when"></span></div><button class="btn" type="button" data-act="revoke"></button>';
          qs(li, '[data-act="revoke"]').addEventListener('click', async (ev) => {
            const btn = ev.currentTarget as HTMLButtonElement;
            const [project, program] = (li.dataset.key ?? '').split('\u0000');
            btn.disabled = true;
            setText(btn, T.taking);
            try {
              await ctx.engine.post('/api/trust/revoke', { project, program });
            } catch (err) {
              setText(state, errorText(err));
              state.classList.remove('is-quiet');
            }
            btn.disabled = false;
            setText(btn, T.takeBack);
            void read();
          });
          return li;
        },
        update: (li, t) => {
          setText(qs(li, '.fa-trust-name'), T.row(t.title, t.name));
          const at = new Date(t.given * 1000).toLocaleString();
          setText(qs(li, '.fa-trust-when'), t.in_force ? T.given(ago(t.given), at) : T.void);
          li.classList.toggle('is-void', !t.in_force);
          setAttr(li, 'title', t.folder);
          const btn = qs<HTMLButtonElement>(li, '[data-act="revoke"]');
          if (!btn.disabled) setText(btn, T.takeBack);
          setAttr(btn, 'aria-label', `${T.takeBack}: ${T.row(t.title, t.name)}`);
        },
      });
    };
    const offs = [ctx.live.on('trust', () => void read()), ctx.live.on(ctx.live.opened, () => void read()), ctx.live.on('projects', () => void read())];
    void read();
    return () => offs.forEach((off) => off());
  },
};
