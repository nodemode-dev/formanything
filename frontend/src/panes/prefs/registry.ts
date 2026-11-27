import { errorText, esc, icon, qs, setAttr, setText, S } from '../../shell';
import type { PrefsSection } from './section';
import { whenSeen } from './seen';

const P = S.prefs;

interface SubmitStatus {
  registry: { path: string; ok: boolean; problem: string } | null;
}

export const registry: PrefsSection = {
  id: 'registry',
  html: () => `
    <div class="card-head">${icon('send')}<h2 id="prefs-registry">${esc(P.registryTitle)}</h2><button class="btn" type="button" data-act="submit">${icon('arrow')}<span>${esc(P.openSubmit)}</span></button></div>
    <p>${esc(P.registryText)}</p>
    <div class="prefs-row">
      <span class="prefs-label" data-field="for">${esc(P.registryNoProject)}</span>
      <input class="prefs-control input mono" type="text" readonly data-field="clone" value="" aria-label="${esc(P.registryTitle)}">
      <p class="prefs-hint prefs-two" data-field="clone-note"></p>
    </div>`,
  mount(box, ctx) {
    const label = qs(box, '[data-field="for"]');
    const clone = qs<HTMLInputElement>(box, '[data-field="clone"]');
    const note = qs(box, '[data-field="clone-note"]');
    const go = qs<HTMLButtonElement>(box, '[data-act="submit"]');
    let seen = false;
    let asked = '';
    let gen = 0;

    const say = (text: string) => {
      setText(note, text);
      setAttr(note, 'title', text || null);
    };

    const read = async () => {
      const project = ctx.projects.current();
      go.disabled = !project;
      const name = project?.name ?? project?.id ?? '';
      setText(label, project ? P.registryFor(name) : P.folder);
      setAttr(label, 'title', project ? P.registryFor(name) : null);
      if (!project) {
        asked = '';
        clone.value = '';
        say(P.registryNoProject);
        return;
      }
      if (!seen || asked === project.id) return;
      asked = project.id;
      const mine = ++gen;
      say(P.registryReading);
      try {
        const st = await ctx.engine.get<SubmitStatus>(`/api/projects/${encodeURIComponent(project.id)}/submit`, 20000);
        if (mine !== gen) return;
        const r = st.registry;
        clone.value = r?.path ?? '';
        say(!r ? P.registryNone : r.ok ? '' : P.registryBad(r.problem));
      } catch (err) {
        if (mine !== gen) return;
        asked = '';
        say(errorText(err));
      }
    };

    go.addEventListener('click', () => ctx.openPane('submit'));
    const offSeen = whenSeen(box, ctx, () => {
      seen = true;
      void read();
    });
    const offProjects = ctx.projects.watch(() => void read());
    const offLive = ctx.live.on('submit', () => {
      asked = '';
      void read();
    });
    void read();
    return () => {
      offSeen();
      offProjects();
      offLive();
    };
  },
};
