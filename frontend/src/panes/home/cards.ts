import { ago, esc, icon, qs, setAttr, setText } from '../../shell';
import type { KeyedSpec, Project, ShellContext } from '../../shell';
import { kindHue, paintIcon } from './art';
import { HI } from './strings';

export function projectMeta(p: Project): string {
  return [p.kind ?? HI.noKind, p.id].join(' · ');
}

export function cardSpec(ctx: ShellContext): KeyedSpec<Project> {
  return {
    key: (p) => p.id,
    create: () => {
      const card = document.createElement('article');
      card.className = 'rcard home-card';
      card.tabIndex = 0;
      card.innerHTML = `
        <div class="rcard-banner"><span class="rcard-icon home-card-icon" aria-hidden="true"></span></div>
        <div class="rcard-body">
          <div class="rcard-title"><b class="home-card-name"></b><small><span class="hue home-card-kind"></span> · <span class="home-card-id"></span></small></div>
          <div class="rcard-meta"><span class="mono home-card-ver"></span><span class="home-card-when"></span></div>
          <div class="rcard-acts">
            <button class="btn ghost icon sm home-card-forget" type="button" data-act="forget">${icon('close')}</button>
            <button class="btn primary sm home-card-open" type="button" data-act="open">${esc(HI.open)}</button>
          </div>
        </div>`;
      return card;
    },
    update: (card, p) => {
      setAttr(card, 'data-kind-hue', kindHue(p.kind));
      setAttr(card, 'data-missing', p.exists ? null : '');
      setAttr(card, 'aria-current', ctx.projects.state().currentId === p.id ? 'true' : null);
      setAttr(card, 'aria-label', HI.cardLabel(p.name, p.kind ?? HI.noKind));
      setAttr(card, 'title', p.path);
      paintIcon(qs(card, '.home-card-icon'), ctx, p);
      const name = qs(card, '.home-card-name');
      setText(name, p.name);
      setText(qs(card, '.home-card-kind'), p.kind ?? HI.noKind);
      setText(qs(card, '.home-card-id'), p.id);
      setText(qs(card, '.home-card-ver'), p.version ?? '');
      const when = qs(card, '.home-card-when');
      setText(when, p.exists ? ago(p.opened_at) : HI.missing);
      const open = qs<HTMLButtonElement>(card, '.home-card-open');
      if (open.disabled === p.exists) open.disabled = !p.exists;
      setAttr(open, 'aria-label', HI.openLabel(p.name));
      const forget = qs(card, '.home-card-forget');
      setAttr(forget, 'aria-label', HI.forgetLabel(p.name));
      setAttr(forget, 'title', HI.forget);
    },
  };
}

export interface CardActs {
  error(text: string): void;
  after?(what: 'open' | 'forget', p: Project, next: Project | undefined): void;
}

export async function actOn(ctx: ShellContext, shown: Project[], id: string, what: 'open' | 'forget', acts: CardActs): Promise<void> {
  const p = shown.find((x) => x.id === id);
  if (!p) return;
  acts.error('');
  try {
    if (what === 'open') {
      if (!p.exists) return;
      await ctx.projects.open(p.path);
      ctx.openPane('project');
      acts.after?.('open', p, undefined);
    } else {
      const at = shown.indexOf(p);
      const next = shown[at + 1] ?? shown[at - 1];
      await ctx.projects.forget(p.id);
      acts.after?.('forget', p, next);
    }
  } catch (err) {
    acts.error(err instanceof Error ? err.message : String(err));
  }
}
