import { esc, qs } from '../../shell';
import type { ShellContext } from '../../shell';
import { NB } from './strings';

export interface PickBrief {
  idea: string;
  name: string;
  id: string;
  kind: string;
  summary: string;
  words: string;
  state: string;
  project: string | null;
}

export function ideaPickHtml(): string {
  return `<div class="field new-wide new-idea-pick">
    <label for="new-idea">${esc(NB.idea)}</label>
    <select class="select new-idea" id="new-idea" aria-describedby="new-idea-hint"><option value="" selected>${esc(NB.ideaBlank)}</option></select>
    <div class="field-hint" id="new-idea-hint">${esc(NB.ideaHint)}</div>
  </div>`;
}

export function pickName(b: PickBrief): string {
  if (b.name) return b.name;
  const words = b.words.replace(/\s+/g, ' ').trim();
  return words.length > 48 ? `${words.slice(0, 47)}…` : words || b.idea;
}

export interface IdeaPick {
  set(idea: string): void;
  find(idea: string): PickBrief | undefined;
  stop(): void;
}

export function mountIdeaPick(el: HTMLElement, ctx: ShellContext, onPick: (b: PickBrief | null) => void): IdeaPick {
  const select = qs<HTMLSelectElement>(el, '#new-idea');
  let briefs: PickBrief[] = [];
  let timer = 0;

  function fill(list: PickBrief[]): void {
    const want = new Map(list.map((b) => [b.idea, NB.ideaOption(pickName(b))]));
    for (const o of Array.from(select.options)) {
      if (o.value && !want.has(o.value) && o.value !== select.value) o.remove();
    }
    const have = new Map(Array.from(select.options, (o) => [o.value, o]));
    for (const [id, text] of want) {
      const o = have.get(id);
      if (o) {
        if (o.textContent !== text) o.textContent = text;
        continue;
      }
      const option = document.createElement('option');
      option.value = id;
      option.textContent = text;
      select.append(option);
    }
  }

  async function load(): Promise<void> {
    try {
      const got = await ctx.engine.get<{ ideas?: PickBrief[] }>('/api/ideas');
      briefs = (Array.isArray(got.ideas) ? got.ideas : []).filter((b) => b.state === 'settled' && !b.project);
      fill(briefs);
    } catch {
      return;
    }
  }

  function later(): void {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => void load(), 300);
  }

  select.addEventListener('change', () => {
    const b = briefs.find((x) => x.idea === select.value) ?? null;
    onPick(b);
  });

  const offLive = ctx.live.on('idea', later);
  const offOpened = ctx.live.on(ctx.live.opened, later);
  const offEngine = ctx.engine.watch((s) => {
    if (s.state === 'up') void load();
  });
  return {
    set(idea: string) {
      if (idea && !Array.from(select.options).some((o) => o.value === idea)) {
        const b = briefs.find((x) => x.idea === idea);
        const option = document.createElement('option');
        option.value = idea;
        option.textContent = b ? NB.ideaOption(pickName(b)) : idea;
        select.append(option);
      }
      if (select.value !== idea) select.value = idea;
      if (!idea) later();
    },
    find: (idea: string) => briefs.find((x) => x.idea === idea),
    stop() {
      window.clearTimeout(timer);
      offLive();
      offOpened();
      offEngine();
    },
  };
}
