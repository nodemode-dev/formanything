import '../home/studio.css';
import './idea.css';
import { errorText, esc, icon, qs, setAttr, setText } from '../../shell';
import type { PaneDef, Project, ShellContext } from '../../shell';
import { fillKinds, kinds } from '../new/kinds';
import { I } from './strings';
import { model } from './model';
import type { Brief, TextField } from './model';
import { groupsHtml, mountItems } from './items';
import type { Draft } from './items';
import { saves } from './saves';
import { mountRounds, proposedHtml, roundsHtml } from './rounds';
import type { Show } from './rounds';
import { mountIdeas } from './ideas';
import { mountProjectBrief } from './project';
import { openAgent, PROGRAMS } from './agent';

const SAVE_MS = 450;
const LINES: TextField[] = ['name', 'id', 'kind', 'summary', 'instead_of'];
const BLOCKS: TextField[] = ['who_for', 'rules'];
const MAX: Record<TextField, number> = { words: 2000, name: 40, id: 32, kind: 24, summary: 160, instead_of: 120, who_for: 300, rules: 2000 };

function field(key: TextField, wide: boolean, p: string): string {
  const f = I.fields[key];
  const id = `${p}-${key}`;
  const attrs = `id="${id}" name="${key}" maxlength="${MAX[key]}" autocomplete="off" spellcheck="${key === 'who_for' || key === 'rules' || key === 'summary' ? 'true' : 'false'}" aria-describedby="${id}-hint ${id}-error"`;
  const control = BLOCKS.includes(key)
    ? `<textarea class="input idea-area" rows="2" ${attrs}></textarea>`
    : `<input class="input${key === 'id' || key === 'kind' ? ' mono' : ''}" ${attrs}${key === 'kind' ? ` list="${p}-kinds"` : ''} />`;
  const body = key === 'instead_of'
    ? `<div class="idea-slot"><div class="idea-slot-field">${control}</div><p class="idea-slot-none">${esc(I.original)}</p></div>`
    : control;
  return `<div class="field${wide ? ' idea-wide' : ''}" data-field="${key}">
    <label for="${id}">${esc(f.label)}</label>
    ${body}
    <div class="field-hint" id="${id}-hint">${esc(f.hint)}</div>
    <div class="field-error" id="${id}-error"></div>
  </div>`;
}

export type IdeaMode = 'studio' | 'project';

function startHtml(p: string): string {
  const programs = PROGRAMS.map((x) => `<option value="${x}">${esc(I.programs[x])}</option>`).join('');
  return `
      <section class="idea-sec idea-start" aria-label="${esc(I.ideaTitle)}">
        <div class="field">
          <label class="idea-words-label" for="${p}-words">${esc(I.wordsLabel)}</label>
          <textarea class="input idea-words" id="${p}-words" name="words" rows="4" maxlength="${MAX.words}" spellcheck="true" placeholder="${esc(I.wordsPlaceholder)}" aria-describedby="${p}-words-hint ${p}-words-error"></textarea>
          <div class="field-hint idea-words-hint" id="${p}-words-hint">${esc(I.wordsHint)}</div>
          <div class="field-error" id="${p}-words-error"></div>
        </div>
        <div class="idea-agent">
          <button class="btn primary lg idea-agent-go" type="button" data-act="agent">${icon('terminal')}<span>${esc(I.agentTitle)}</span></button>
          <select class="select idea-program" id="${p}-program" aria-label="${esc(I.program)}">${programs}</select>
          <p class="idea-agent-note" role="status">${esc(I.agentHint)}</p>
        </div>
      </section>`;
}

function briefHtml(p: string): string {
  return `
      <section class="idea-sec idea-brief" aria-labelledby="${p}-brief-title">
        <div class="idea-sec-head"><h2 id="${p}-brief-title">${esc(I.briefTitle)}</h2>
          <span class="chip idea-saved">${esc(I.saved.idle)}</span>
          <span class="chip idea-state">${esc(I.state.none)}</span>
        </div>
        <p class="idea-brief-lead">${esc(I.briefLead)}</p>
        <fieldset class="idea-sort">
          <legend>${esc(I.sort)}</legend>
          <label class="idea-sort-pick check"><input type="radio" name="${p}-sort" data-sort value="like" checked /><span>${esc(I.sortLike)}</span></label>
          <label class="idea-sort-pick check"><input type="radio" name="${p}-sort" data-sort value="original" /><span>${esc(I.sortOriginal)}</span></label>
        </fieldset>
        <div class="idea-grid">
          ${field('name', false, p)}${field('id', false, p)}${field('kind', false, p)}
          ${field('summary', true, p)}${field('instead_of', true, p)}${field('who_for', true, p)}${field('rules', true, p)}
        </div>
        <datalist id="${p}-kinds"></datalist>
        <div class="idea-settle">
          <button class="btn primary lg idea-settle-go" type="button" data-act="settle" aria-describedby="${p}-need">${icon('check')}<span class="idea-settle-label">${esc(I.settle)}</span></button>
          <button class="btn lg idea-reopen" type="button" data-act="reopen" aria-disabled="true">${esc(I.reopen)}</button>
          <p class="idea-need" id="${p}-need" role="status">${esc(I.empty)}</p>
        </div>
      </section>`;
}

function workHtml(p: string): string {
  return `
      <section class="idea-sec idea-work" aria-labelledby="${p}-items-title">
        <div class="idea-items-head">
          <h3 id="${p}-items-title">${esc(I.itemsTitle)}</h3>
          <button class="btn idea-add" type="button" data-act="add">${icon('plus')}<span>${esc(I.addOne)}</span></button>
        </div>
        <p class="field-hint idea-items-hint">${esc(I.itemsHint)}</p>
        ${roundsHtml(p)}
        ${groupsHtml()}
        <p class="idea-items-empty">${esc(I.itemsEmpty)}</p>
        ${proposedHtml(p)}
      </section>`;
}

function render(el: HTMLElement, ctx: ShellContext, mode: IdeaMode): void {
  if (mode === 'studio') {
    el.innerHTML = `
    <div class="studio-fill idea" data-mode="studio">
      <header class="studio-head">
        <span class="studio-mark">${icon('idea')}</span>
        <div class="studio-title"><h1>${esc(I.paneTitle)}</h1><p title="${esc(I.paneLead)}">${esc(I.paneLead)}</p></div>
      </header>
      <div class="idea-split">
        <aside class="panel idea-ideas" aria-labelledby="idea-ideas-title"></aside>
        <div class="idea-detail">${startHtml('idea')}${briefHtml('idea')}${workHtml('idea')}</div>
      </div>
    </div>`;
    return;
  }
  const cols = ctx.workspace.columns(el, {
    key: 'brief',
    left: { tabs: [{ id: 'brief', title: I.colBrief }] },
    centre: { title: I.colItems },
    right: { tabs: [{ id: 'agent', title: I.colAgent }] },
  });
  cols.left?.el.classList.add('idea', 'idea-col-brief');
  cols.centre.el.classList.add('idea', 'idea-col-items');
  cols.right?.el.classList.add('idea', 'idea-col-agent');
  const none = `<div class="idea-none" role="status"><p class="idea-none-text">${esc(I.briefNoProject)}</p><button class="btn primary idea-none-go" type="button" data-act="write" hidden>${icon('plus')}<span>${esc(I.briefWrite)}</span></button></div>`;
  cols.left?.body('brief').insertAdjacentHTML('beforeend', briefHtml('brief'));
  cols.centre.body().insertAdjacentHTML('beforeend', `<div class="idea-centre">${none}${workHtml('brief')}</div>`);
  cols.right?.body('agent').insertAdjacentHTML('beforeend', startHtml('brief'));
  el.classList.add('idea-project');
}

export function mountIdea(el: HTMLElement, ctx: ShellContext, mode: IdeaMode): () => void {
  render(el, ctx, mode);
  const P = mode === 'studio' ? 'idea' : 'brief';
  const m = model(ctx, mode === 'studio');
  const words = qs<HTMLTextAreaElement>(el, `#${P}-words`);
  const input = (key: TextField) => qs<HTMLInputElement | HTMLTextAreaElement>(el, `#${P}-${key}`);
  const all: TextField[] = ['words', ...LINES, ...BLOCKS];
  const dirty = new Set<string>();
  const pending = saves(SAVE_MS);
  const drafts = new Map<string, Draft[]>();
  const saved = qs(el, '.idea-saved');
  const stateChip = qs(el, '.idea-state');
  const need = qs(el, '.idea-need');
  const settleBtn = qs<HTMLButtonElement>(el, '.idea-settle-go');
  const reopenBtn = qs<HTMLButtonElement>(el, '.idea-reopen');
  const slot = qs(el, '.idea-slot');
  let failed = false;
  let busy = false;
  let fresh = 0;

  function showSaved(): void {
    const word = failed ? 'failed' : dirty.size || busy ? 'saving' : m.current() ? 'saved' : 'idle';
    setText(saved, I.saved[word]);
    setAttr(saved, 'data-tone', word === 'failed' ? 'down' : word === 'saved' ? 'up' : word === 'saving' ? 'wait' : null);
  }

  function fail(key: string, text: string): void {
    const line = el.querySelector(`#${P}-${key}-error`);
    setText(line, text);
    setAttr(line, 'title', text || null);
    setAttr(el.querySelector(`#${P}-${key}`), 'aria-invalid', text ? 'true' : null);
  }

  function sort(): 'like' | 'original' {
    return qs<HTMLInputElement>(el, 'input[data-sort][value="original"]').checked ? 'original' : 'like';
  }

  function showSort(): void {
    setAttr(slot, 'data-original', sort() === 'original' ? '' : null);
    const field = input('instead_of');
    field.tabIndex = sort() === 'original' ? -1 : 0;
    setAttr(field, 'aria-hidden', sort() === 'original' ? 'true' : null);
  }

  async function save(key: TextField, idea: string | null, sent: string): Promise<void> {
    const here = (): boolean => idea === null || m.current()?.idea === idea;
    busy = true;
    try {
      if (idea === null && key === 'words' && !m.current()) await m.ensure(sent);
      else await m.write({ [key]: sent }, words.value, idea);
      if (!here()) return;
      if (input(key).value === sent) dirty.delete(key);
      failed = false;
      fail(key, '');
    } catch (err) {
      if (!here()) return;
      failed = true;
      fail(key, errorText(err));
    } finally {
      busy = false;
      paint(m.current());
    }
  }

  function schedule(key: TextField): void {
    if (fresh) return;
    const idea = m.current()?.idea ?? null;
    const sent = input(key).value;
    dirty.add(key);
    pending.later(key, () => save(key, idea, sent));
    showSaved();
  }

  const items = mountItems(qs(el, '.idea-work'), m, () => words.value, { dirty, saves: pending, fresh: () => fresh > 0, onTyped: showSaved, onSaved: (text) => { failed = !!text; showSaved(); } });
  const rounds = mountRounds(qs(el, '.idea-work'), m, (text) => { failed = !!text; showSaved(); }, pending);

  function putAway(): void {
    const idea = m.current()?.idea ?? '';
    const left = Array.from(dirty)
      .map((key) => (key.startsWith('item:') ? items.draft(key) : { key, text: input(key as TextField).value, was: '' }))
      .filter((d): d is Draft => d !== null);
    if (left.length) drafts.set(idea, left);
    else drafts.delete(idea);
    dirty.clear();
    items.clear();
    for (const key of all) fail(key, '');
    failed = false;
  }

  function takeUp(): void {
    const b = m.current();
    const left = drafts.get(b?.idea ?? '');
    if (!left || b?.state === 'settled') return;
    drafts.delete(b?.idea ?? '');
    for (const d of left) {
      if (d.key.startsWith('item:')) {
        items.retype(d);
        continue;
      }
      input(d.key as TextField).value = d.text;
      schedule(d.key as TextField);
    }
  }

  async function leave<T>(go: () => Promise<T>, still: () => boolean = () => true): Promise<T | null> {
    await pending.flush();
    if (!still()) return null;
    if (!fresh) putAway();
    fresh += 1;
    try {
      return await go();
    } finally {
      fresh -= 1;
      if (!fresh) takeUp();
    }
  }

  function paint(b: Brief | null): void {
    const locked = b?.state === 'settled';
    for (const key of all) {
      const node = input(key);
      const want = b ? b[key] : '';
      if ((fresh || document.activeElement !== node) && !dirty.has(key) && node.value !== want) node.value = want;
      const lock = key !== 'words' && (locked || (key === 'id' && !!b?.project));
      if (node.readOnly !== lock) node.readOnly = lock;
    }
    if (b?.instead_of) qs<HTMLInputElement>(el, 'input[data-sort][value="like"]').checked = true;
    for (const radio of el.querySelectorAll<HTMLInputElement>('input[data-sort]')) if (radio.disabled !== locked) radio.disabled = locked;
    showSort();
    const tone = !b ? null : b.state === 'settled' ? 'up' : 'accent';
    setAttr(stateChip, 'data-tone', tone);
    setText(stateChip, !b ? I.state.none : b.state === 'settled' && b.project ? I.state.tied : I.state[b.state]);
    const name = b?.project ? ctx.projects.state().list.find((p) => p.id === b.project)?.name ?? b.project : '';
    const text = !b ? I.empty : b.state === 'settled' ? (b.project ? I.tiedTo(name) : I.settled) : b.missing.length ? I.needs(b.missing) : b.project ? I.readyProject : I.ready;
    setText(need, text);
    setAttr(need, 'title', text);
    const canSettle = !!b && (b.state === 'settled' || (!b.missing.length && !dirty.size));
    setAttr(settleBtn, 'aria-disabled', canSettle ? null : 'true');
    setText(qs(el, '.idea-settle-label'), b?.state === 'settled' ? (b.project ? I.toProject : I.toNew) : I.settle);
    setAttr(reopenBtn, 'aria-disabled', locked ? null : 'true');
    items.paint(b);
    rounds.paint(b);
    showSaved();
  }

  el.addEventListener('input', (ev) => {
    const target = ev.target as HTMLElement;
    if (target instanceof HTMLInputElement && target.hasAttribute('data-sort')) return;
    const key = (target as HTMLInputElement).name as TextField;
    if (!all.includes(key) || (target as HTMLInputElement).readOnly) return;
    schedule(key);
  });

  el.addEventListener('change', (ev) => {
    const target = ev.target as HTMLInputElement;
    if (!target.hasAttribute('data-sort')) return;
    showSort();
    if (sort() === 'original' && input('instead_of').value) {
      input('instead_of').value = '';
      schedule('instead_of');
    }
    if (sort() === 'like') input('instead_of').focus();
  });

  settleBtn.addEventListener('click', async () => {
    const b = m.current();
    if (!b || settleBtn.getAttribute('aria-disabled') === 'true') return;
    if (b.state === 'settled') {
      if (!b.project) {
        ctx.openPane('new', { from: 'idea', brief: b });
        return;
      }
      const p = ctx.projects.state().list.find((x) => x.id === b.project);
      if (p) {
        try {
          await ctx.projects.open(p.path);
          ctx.openPane('project', { from: 'idea', id: p.id });
        } catch (err) {
          setText(need, errorText(err));
        }
      }
      return;
    }
    await pending.flush();
    if (dirty.size) return;
    try {
      const done = await m.settle();
      if (!done.project) ctx.openPane('new', { from: 'idea', brief: done });
    } catch (err) {
      setText(need, errorText(err));
    }
  });

  reopenBtn.addEventListener('click', async () => {
    if (reopenBtn.getAttribute('aria-disabled') === 'true') return;
    try {
      await m.reopen();
      input('name').focus();
    } catch (err) {
      setText(need, errorText(err));
    }
  });

  const agentNote = qs(el, '.idea-agent-note');
  const program = qs<HTMLSelectElement>(el, `#${P}-program`);
  qs(el, '[data-act="agent"]').addEventListener('click', async () => {
    await pending.flush();
    setText(agentNote, I.agentStarting);
    try {
      const id = await m.ensure(words.value);
      const opened = await openAgent(ctx, id, program.value);
      setText(agentNote, opened ? I.agentOpened(I.programs[program.value] ?? program.value) : I.agentRefused);
    } catch (err) {
      setText(agentNote, errorText(err));
    }
  });

  async function writeFor(project: Project): Promise<void> {
    const b = await leave(() => m.startFor(project.id));
    if (!b) return;
    const fields: Partial<Record<TextField, string>> = {};
    if (!b.name && /^[A-Za-z][A-Za-z0-9]{1,39}$/.test(project.name)) fields.name = project.name;
    if (!b.id && /^[a-z][a-z0-9]{1,31}$/.test(project.id)) fields.id = project.id;
    if (!b.kind && project.kind && /^[a-z][a-z-]{1,23}$/.test(project.kind)) fields.kind = project.kind;
    if (Object.keys(fields).length) await m.write(fields, '', b.idea);
    words.focus();
  }

  const ideas = mode === 'studio'
    ? mountIdeas(qs(el, '.idea-ideas'), ctx, m, writeFor, (id) => leave(() => m.select(id)), async () => {
      await leave(() => m.select(null));
      words.focus();
    })
    : mountProjectBrief(el, ctx, m, writeFor, (id, still) => leave(() => m.select(id), still));

  const kindList = qs<HTMLDataListElement>(el, `#${P}-kinds`);
  const offModel = m.watch(paint);
  const offLive = ctx.live.on('idea', (event) => {
    const d = event.data as { idea?: unknown } | null;
    if (d && d.idea === m.current()?.idea) void m.reload();
    ideas.refresh();
  });
  const offOpened = ctx.live.on(ctx.live.opened, () => {
    if (m.current()) void m.reload();
    ideas.refresh();
  });
  const offOpen = ctx.onOpen(mode === 'studio' ? 'idea' : 'brief', (args) => {
    const asked = typeof args.idea === 'string' && args.idea !== m.current()?.idea ? args.idea : null;
    const ready = asked ? leave(() => m.select(asked)) : Promise.resolve();
    const show = ['proposed', 'round', 'found', 'reviews'].includes(String(args.show)) ? (args.show as Show) : null;
    if (show) void ready.then(() => window.requestAnimationFrame(() => rounds.show(show)));
    if (typeof args.words === 'string' && args.words.trim() && mode === 'studio') {
      const shared = args.words.trim().slice(0, MAX.words);
      void ready.then(() => {
        if (words.value.trim()) return;
        words.value = shared;
        words.dispatchEvent(new Event('input', { bubbles: true }));
        words.focus();
      });
    }
  });
  const offEngine = ctx.engine.watch((s) => {
    if (s.state !== 'up') return;
    void m.reload();
    void kinds(ctx).then((found) => fillKinds(kindList, found));
  });
  const offProjects = ctx.projects.watch(() => {
    paint(m.current());
    void kinds(ctx).then((found) => fillKinds(kindList, found));
  });
  return () => {
    void pending.flush();
    offProjects();
    offEngine();
    offOpen();
    offLive();
    offOpened();
    offModel();
    ideas.stop();
  };
}

export const pane: PaneDef = { id: 'idea', title: I.paneTitle, icon: 'idea', order: 1, group: 'studio', mount: (el, ctx) => mountIdea(el, ctx, 'studio') };
