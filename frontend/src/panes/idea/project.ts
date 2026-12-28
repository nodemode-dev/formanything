import { errorText, qs, setAttr, setText } from '../../shell';
import type { Project, ShellContext } from '../../shell';
import { I } from './strings';
import type { Brief, Model } from './model';

type None = 'reading' | 'none' | 'project' | null;

export function mountProjectBrief(el: HTMLElement, ctx: ShellContext, m: Model, write: (p: Project) => Promise<void>, open: (idea: string | null, still: () => boolean) => Promise<unknown>): { refresh(): void; stop(): void } {
  const box = qs(el, '.idea-none');
  const text = qs(box, '.idea-none-text');
  const go = qs<HTMLButtonElement>(box, '.idea-none-go');
  let shownId = '';
  let token = 0;
  let state: None = 'project';

  function show(s: None, said = ''): void {
    state = s;
    setAttr(el, 'data-none', s);
    setText(text, said || (s === 'none' ? I.briefNone : s === 'reading' ? I.briefReading : s === 'project' ? I.briefNoProject : ''));
    go.hidden = s !== 'none';
  }

  async function read(p: Project | null): Promise<void> {
    const mine = ++token;
    const still = (): boolean => mine === token;
    if (!p || !p.exists) {
      await open(null, still);
      if (mine === token) show('project');
      return;
    }
    if (m.current()?.project !== p.id) show('reading');
    try {
      const got = await ctx.engine.get<{ brief: Brief | null }>(`/api/projects/${encodeURIComponent(p.id)}/brief`);
      if (mine !== token) return;
      if (got.brief?.idea) {
        if (m.current()?.idea !== got.brief.idea) await open(got.brief.idea, still);
        if (mine === token) show(null);
      } else {
        await open(null, still);
        if (mine === token) show('none');
      }
    } catch (err) {
      if (mine === token && m.current()?.project !== p.id) await open(null, still);
      if (mine === token) show(m.current() ? null : 'none', errorText(err));
    }
  }

  go.addEventListener('click', async () => {
    const p = ctx.projects.current();
    if (!p) return;
    try {
      await write(p);
      show(null);
    } catch (err) {
      setText(text, errorText(err));
    }
  });

  const off = ctx.projects.watch((s) => {
    const p = s.list.find((x) => x.id === s.currentId) ?? null;
    const id = p && p.exists ? p.id : '';
    if (id === shownId && state !== 'reading') return;
    shownId = id;
    void read(p);
  });
  return {
    refresh() {
      if (state === 'none' || state === 'reading') void read(ctx.projects.current());
    },
    stop: off,
  };
}
