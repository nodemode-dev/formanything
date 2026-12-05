import '../../styles/docs.css';
import '../../styles/markdown.css';
import { ago, errorText, esc, icon, openOutside, patchList, qs, setAttr, setText, S } from '../../shell';
import type { EngineStatus, PaneDef, ShellContext } from '../../shell';
import { storage } from '../../shell/storage';
import { defaultLinks, render } from './markdown';
import type { Heading, LinkResolver } from './markdown';
import { split } from './sections';

const D = S.docs;
const LAST = 'formanything.docs.section';
const INTRO = 'intro';
const ON_PAGE = 'On this page';
const CONTRACT = 'the-form-app-contract';

interface Manual {
  found: boolean;
  text: string;
  bytes: number;
  modified: string | null;
  digest: string | null;
  packed?: string | null;
  problem: string | null;
}

interface Part {
  key: string;
  title: string;
  text: string;
  subs: Heading[];
  nodes: DocumentFragment;
}

function layout(el: HTMLElement): void {
  el.innerHTML = `
    <div class="docs">
      <nav class="docs-toc" aria-labelledby="docs-toc-title">
        <div class="docs-toc-head">
          <span class="pane-head-icon">${icon('docs')}</span>
          <h1 id="docs-toc-title" class="docs-title">${esc(D.title)}</h1>
          <button class="btn icon ghost" type="button" data-act="again" title="${esc(D.readAgain)}" aria-label="${esc(D.readAgain)}">${icon('undo')}</button>
        </div>
        <p class="docs-state" role="status" data-tone="wait">${esc(D.reading)}</p>
        <div class="docs-toc-label">${esc(D.contents)}</div>
        <ol class="docs-toc-list"></ol>
      </nav>
      <article class="docs-read" tabindex="0">
        <div class="docs-page">
          <p class="docs-wait">${esc(D.waiting)}</p>
        </div>
      </article>
      <aside class="docs-on" aria-label="${esc(ON_PAGE)}">
        <div class="docs-toc-label">${esc(ON_PAGE)}</div>
        <ol class="docs-on-list"></ol>
      </aside>
    </div>`;
}

function parts(text: string, links: LinkResolver): Part[] {
  const ids = new Map<string, number>([[INTRO, 0]]);
  return split(text).sections.map((s) => {
    const r = render(s.text, links, ids);
    if (s.intro) {
      const h = document.createElement('h2');
      h.className = 'md-h';
      h.id = INTRO;
      h.textContent = s.title;
      r.nodes.prepend(h);
    }
    for (const a of r.nodes.querySelectorAll<HTMLAnchorElement>('a.md-link[data-kind="outside"]')) a.title ||= D.outside(a.getAttribute('href') ?? '');
    for (const span of r.nodes.querySelectorAll<HTMLElement>('.md-deadlink')) span.title = D.dead(span.title);
    const head = s.intro ? null : r.headings.find((h) => h.level === 2);
    return {
      key: s.intro ? INTRO : (head?.id ?? INTRO),
      title: s.title,
      text: s.text,
      subs: r.headings.filter((h) => h.level === 3),
      nodes: r.nodes,
    };
  });
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  layout(el);
  const toc = qs(el, '.docs-toc-list');
  const read = qs(el, '.docs-read');
  const page = qs(el, '.docs-page');
  const on = qs(el, '.docs-on-list');
  const subsOf = new Map<string, Heading[]>();
  const state = qs(el, '.docs-state');
  const wait = qs(el, '.docs-wait');
  const texts = new WeakMap<HTMLElement, string>();
  let digest = '';
  let current = '';
  let loading = false;
  let pending = '';
  let keys: string[] = [];

  const say = (text: string, tone: 'wait' | 'up' | 'down') => {
    setText(state, text);
    setAttr(state, 'title', text);
    setAttr(state, 'data-tone', tone);
  };

  const links: LinkResolver = defaultLinks;

  function reveal(id: string): boolean {
    const target = page.querySelector<HTMLElement>(`[id="${CSS.escape(id)}"]`);
    const sec = target?.closest<HTMLElement>('.docs-section');
    if (!target || !sec?.dataset.key) return false;
    show(sec.dataset.key);
    if (!target.matches('h2')) target.scrollIntoView({ block: 'start' });
    return true;
  }

  function paintOn(): void {
    patchList(on, subsOf.get(current) ?? [], {
      key: (h) => h.id,
      create: () => {
        const li = document.createElement('li');
        li.innerHTML = '<button class="docs-on-item" type="button"></button>';
        return li;
      },
      update: (li, h) => {
        const b = qs(li, '.docs-on-item');
        b.dataset.target = h.id;
        setText(b, h.text);
        setAttr(b, 'title', h.text);
      },
    });
  }

  function show(key: string): void {
    if (!keys.includes(key)) return;
    for (const sec of page.querySelectorAll<HTMLElement>('.docs-section')) setAttr(sec, 'hidden', sec.dataset.key === key ? null : '');
    for (const btn of toc.querySelectorAll<HTMLElement>('.docs-toc-item')) {
      setAttr(btn, 'aria-current', btn.dataset.target === key ? 'true' : null);
      const stop = btn.dataset.target === key ? 0 : -1;
      if (btn.tabIndex !== stop) btn.tabIndex = stop;
    }
    if (current !== key) read.scrollTop = 0;
    current = key;
    paintOn();
    storage.set(LAST, key);
  }

  function apply(m: Manual): number {
    const list = parts(m.text, links);
    const first = !keys.length;
    let changed = 0;
    keys = list.map((p) => p.key);
    patchList(page, list, {
      key: (p) => p.key,
      create: (p) => {
        const sec = document.createElement('section');
        sec.className = 'docs-section';
        sec.hidden = true;
        sec.setAttribute('aria-label', p.title);
        sec.append(p.nodes);
        texts.set(sec, p.text);
        if (!first) changed++;
        return sec;
      },
      update: (sec, p) => {
        if (texts.get(sec) === p.text) return;
        changed++;
        sec.replaceChildren(p.nodes);
        sec.setAttribute('aria-label', p.title);
        texts.set(sec, p.text);
      },
    });
    patchList(toc, list, {
      key: (p) => p.key,
      create: () => {
        const li = document.createElement('li');
        li.innerHTML = `<button class="docs-toc-item" type="button"></button>`;
        return li;
      },
      update: (li, p) => {
        const btn = qs(li, '.docs-toc-item');
        btn.dataset.target = p.key;
        setText(btn, p.title);
        setAttr(btn, 'title', p.title);
        subsOf.set(p.key, p.subs);
      },
    });
    setAttr(wait, 'hidden', list.length ? '' : null);
    const stored = storage.get(LAST) ?? '';
    show(keys.includes(current) ? current : keys.includes(stored) ? stored : (keys[0] ?? ''));
    if (pending && reveal(pending)) pending = '';
    return changed;
  }

  async function load(asked = false): Promise<void> {
    if (loading) return;
    loading = true;
    if (!digest) say(D.reading, 'wait');
    try {
      const m = await ctx.engine.get<Manual>('/api/manual', 10000);
      if (!m.found) {
        say(D.failed(m.problem ?? ''), 'down');
        return;
      }
      const same = m.digest === digest;
      const changed = same ? 0 : apply(m);
      const had = digest !== '';
      digest = m.digest ?? '';
      if (asked && had) say(same ? D.same : D.changed(changed), 'up');
      else say(m.modified ? D.from(D.size(m.bytes), ago(m.modified)) : D.packed(D.size(m.bytes), m.packed ?? ''), 'up');
    } catch (err) {
      say(digest ? D.failed(errorText(err)) : D.down, 'down');
    } finally {
      loading = false;
    }
  }

  qs(el, '[data-act="again"]').addEventListener('click', () => void load(true));

  toc.addEventListener('keydown', (ev) => {
    const moves: Record<string, number> = { ArrowDown: 1, ArrowUp: -1 };
    const all = Array.from(toc.querySelectorAll<HTMLElement>('.docs-toc-item'));
    const at = all.indexOf(document.activeElement as HTMLElement);
    if (at < 0 || !(ev.key in moves || ev.key === 'Home' || ev.key === 'End')) return;
    ev.preventDefault();
    const next = ev.key === 'Home' ? 0 : ev.key === 'End' ? all.length - 1 : Math.max(0, Math.min(all.length - 1, at + moves[ev.key]));
    all[next].focus();
    all[next].click();
  });

  const offOpen = ctx.onOpen('docs', (args) => {
    const want = args.doc === 'contract' ? CONTRACT : typeof args.section === 'string' ? args.section : '';
    if (!want) return;
    if (!reveal(want) && !keys.length) pending = want;
  });

  toc.addEventListener('click', (ev) => {
    const btn = (ev.target as Element).closest<HTMLElement>('.docs-toc-item');
    if (btn?.dataset.target) show(btn.dataset.target);
  });

  on.addEventListener('click', (ev) => {
    const btn = (ev.target as Element).closest<HTMLElement>('.docs-on-item');
    if (btn?.dataset.target) reveal(btn.dataset.target);
  });

  page.addEventListener('click', (ev) => {
    const a = (ev.target as Element).closest<HTMLAnchorElement>('a.md-link');
    if (!a) return;
    ev.preventDefault();
    if (a.dataset.kind === 'anchor' && a.dataset.target) reveal(a.dataset.target);
    else if (a.dataset.kind === 'outside') void openOutside(a.href);
    else if (a.dataset.kind === 'pane' && a.dataset.target) ctx.openPane(a.dataset.target);
  });

  const offEngine = ctx.engine.watch((s: EngineStatus) => {
    if (s.state === 'up' && !digest) void load();
    if (s.state === 'down' && !digest) say(D.down, 'down');
  });
  return () => {
    offOpen();
    offEngine();
  };
}

export const pane: PaneDef = { id: 'docs', title: 'Docs', icon: 'docs', order: 90, group: 'foot', mount };
