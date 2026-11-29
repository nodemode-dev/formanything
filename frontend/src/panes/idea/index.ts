import './idea.css';
import { errorText, esc, icon, qs, setAttr, setText } from '../../shell';
import type { PaneDef, ShellContext } from '../../shell';
import { fillKinds, kinds } from '../new/kinds';
import { I } from './strings';
import { model } from './model';
import type { Brief, TextField } from './model';
import { groupsHtml, mountItems } from './items';
import { mountRounds, proposedHtml, roundsHtml } from './rounds';
import type { Show } from './rounds';
import { mountIdeas } from './ideas';
import { openAgent, PROGRAMS } from './agent';

const SAVE_MS = 450;
const LINES: TextField[] = ['name', 'id', 'kind', 'summary', 'instead_of'];
const BLOCKS: TextField[] = ['who_for', 'rules'];
const MAX: Record<TextField, number> = { words: 2000, name: 40, id: 32, kind: 24, summary: 200, instead_of: 120, who_for: 300, rules: 2000 };

function field(key: TextField, wide: boolean): string {
  const f = I.fields[key];
  const id = `idea-${key}`;
  const attrs = `id="${id}" name="${key}" maxlength="${MAX[key]}" autocomplete="off" spellcheck="${key === 'who_for' || key === 'rules' || key === 'summary' ? 'true' : 'false'}" aria-describedby="${id}-hint ${id}-error"`;
  const control = BLOCKS.includes(key)
    ? `<textarea class="input idea-area" rows="2" ${attrs}></textarea>`
    : `<input class="input${key === 'id' || key === 'kind' ? ' mono' : ''}" ${attrs}${key === 'kind' ? ' list="idea-kinds"' : ''} />`;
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

function render(el: HTMLElement): void {
  const programs = PROGRAMS.map((p) => `<option value="${p}">${esc(I.programs[p])}</option>`).join('');
  el.innerHTML = `
    <div class="pane-page idea">
      <header class="pane-head">
        <span class="pane-head-icon">${icon('idea')}</span>
        <div class="pane-head-text"><h1>${esc(I.title)}</h1><p class="muted" title="${esc(I.lead)}">${esc(I.lead)}</p></div>
      </header>
      <section class="card idea-start">
        <div class="field">
          <label class="idea-words-label" for="idea-words">${esc(I.wordsLabel)}</label>
          <textarea class="input idea-words" id="idea-words" name="words" rows="4" maxlength="${MAX.words}" spellcheck="true" placeholder="${esc(I.wordsPlaceholder)}" aria-describedby="idea-words-hint idea-words-error"></textarea>
          <div class="field-hint idea-words-hint" id="idea-words-hint">${esc(I.wordsHint)}</div>
          <div class="field-error" id="idea-words-error"></div>
        </div>
        <div class="idea-agent">
          <button class="btn primary lg idea-agent-go" type="button" data-act="agent">${icon('terminal')}<span>${esc(I.agentTitle)}</span></button>
          <select class="input idea-program" id="idea-program" aria-label="${esc(I.program)}">${programs}</select>
          <p class="idea-agent-note" role="status">${esc(I.agentHint)}</p>
        </div>
      </section>
      <section class="card idea-ideas" aria-labelledby="idea-ideas-title"></section>
      <section class="card idea-brief" aria-labelledby="idea-brief-title">
        <div class="card-head">${icon('spec')}<h2 id="idea-brief-title">${esc(I.briefTitle)}</h2>
          <span class="chip idea-saved">${esc(I.saved.idle)}</span>
          <span class="chip idea-state">${esc(I.state.none)}</span>
        </div>
        <p class="idea-brief-lead">${esc(I.briefLead)}</p>
        <fieldset class="idea-sort">
          <legend>${esc(I.sort)}</legend>
          <label class="idea-sort-pick"><input type="radio" name="idea-sort" value="like" checked /><span>${esc(I.sortLike)}</span></label>
          <label class="idea-sort-pick"><input type="radio" name="idea-sort" value="original" /><span>${esc(I.sortOriginal)}</span></label>
        </fieldset>
        <div class="idea-grid">
          ${field('name', false)}${field('id', false)}${field('kind', false)}
          ${field('summary', true)}${field('instead_of', true)}${field('who_for', true)}${field('rules', true)}
        </div>
        <datalist id="idea-kinds"></datalist>
        <div class="idea-settle">
          <button class="btn primary lg idea-settle-go" type="button" data-act="settle" aria-describedby="idea-need">${icon('check')}<span class="idea-settle-label">${esc(I.settle)}</span></button>
          <button class="btn lg idea-reopen" type="button" data-act="reopen" aria-disabled="true">${esc(I.reopen)}</button>
          <p class="idea-need" id="idea-need" role="status">${esc(I.empty)}</p>
        </div>
        <div class="idea-items-head">
          <h3>${esc(I.itemsTitle)}</h3>
          <button class="btn idea-add" type="button" data-act="add">${icon('plus')}<span>${esc(I.addOne)}</span></button>
        </div>
        <p class="field-hint idea-items-hint">${esc(I.itemsHint)}</p>
        ${roundsHtml()}
        ${groupsHtml()}
        <p class="idea-items-empty">${esc(I.itemsEmpty)}</p>
        ${proposedHtml()}
      </section>
    </div>`;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  render(el);
  const m = model(ctx);
  const words = qs<HTMLTextAreaElement>(el, '#idea-words');
  const input = (key: TextField) => qs<HTMLInputElement | HTMLTextAreaElement>(el, `#idea-${key}`);
  const all: TextField[] = ['words', ...LINES, ...BLOCKS];
  const dirty = new Set<string>();
  const timers = new Map<string, number>();
  const saved = qs(el, '.idea-saved');
  const stateChip = qs(el, '.idea-state');
  const need = qs(el, '.idea-need');
  const settleBtn = qs<HTMLButtonElement>(el, '.idea-settle-go');
  const reopenBtn = qs<HTMLButtonElement>(el, '.idea-reopen');
  const slot = qs(el, '.idea-slot');
  let failed = false;
  let busy = false;

  function showSaved(): void {
    const word = failed ? 'failed' : dirty.size || busy ? 'saving' : m.current() ? 'saved' : 'idle';
    setText(saved, I.saved[word]);
    setAttr(saved, 'data-tone', word === 'failed' ? 'down' : word === 'saved' ? 'up' : word === 'saving' ? 'wait' : null);
  }

  function fail(key: string, text: string): void {
    const line = el.querySelector(`#idea-${key}-error`);
    setText(line, text);
    setAttr(line, 'title', text || null);
    setAttr(el.querySelector(`#idea-${key}`), 'aria-invalid', text ? 'true' : null);
  }

  function sort(): 'like' | 'original' {
    return qs<HTMLInputElement>(el, 'input[name="idea-sort"][value="original"]').checked ? 'original' : 'like';
  }

  function showSort(): void {
    setAttr(slot, 'data-original', sort() === 'original' ? '' : null);
    const field = input('instead_of');
    field.tabIndex = sort() === 'original' ? -1 : 0;
    setAttr(field, 'aria-hidden', sort() === 'original' ? 'true' : null);
  }

  async function save(key: TextField): Promise<void> {
    timers.delete(key);
    const sent = input(key).value;
    busy = true;
    try {
      if (key === 'words' && !m.current()) await m.ensure(sent);
      else await m.write({ [key]: sent }, words.value);
      if (input(key).value === sent) dirty.delete(key);
      failed = false;
      fail(key, '');
    } catch (err) {
      failed = true;
      fail(key, errorText(err));
    } finally {
      busy = false;
      paint(m.current());
    }
  }

  function schedule(key: TextField): void {
    dirty.add(key);
    window.clearTimeout(timers.get(key));
    timers.set(key, window.setTimeout(() => void save(key), SAVE_MS));
    showSaved();
  }

  function flush(): Promise<unknown> {
    const waiting = Array.from(timers.keys()) as TextField[];
    for (const key of waiting) window.clearTimeout(timers.get(key));
    return Promise.all(waiting.map((key) => save(key)));
  }

  const items = mountItems(qs(el, '.idea-brief'), m, () => words.value, { dirty, timers, onSaved: (text) => { failed = !!text; showSaved(); } });
  const rounds = mountRounds(qs(el, '.idea-brief'), m, (text) => { failed = !!text; showSaved(); });

  function paint(b: Brief | null): void {
    const locked = b?.state === 'settled';
    for (const key of all) {
      const node = input(key);
      const want = b ? b[key] : '';
      if (document.activeElement !== node && !dirty.has(key) && node.value !== want) node.value = want;
      const lock = key !== 'words' && (locked || (key === 'id' && !!b?.project));
      if (node.readOnly !== lock) node.readOnly = lock;
    }
    if (b?.instead_of) qs<HTMLInputElement>(el, 'input[name="idea-sort"][value="like"]').checked = true;
    for (const radio of el.querySelectorAll<HTMLInputElement>('input[name="idea-sort"]')) if (radio.disabled !== locked) radio.disabled = locked;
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
    if (target instanceof HTMLInputElement && target.name === 'idea-sort') return;
    const key = (target as HTMLInputElement).name as TextField;
    if (!all.includes(key) || (target as HTMLInputElement).readOnly) return;
    schedule(key);
  });

  el.addEventListener('change', (ev) => {
    const target = ev.target as HTMLInputElement;
    if (target.name !== 'idea-sort') return;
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
    await flush();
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
  const program = qs<HTMLSelectElement>(el, '#idea-program');
  qs(el, '[data-act="agent"]').addEventListener('click', async () => {
    await flush();
    setText(agentNote, I.agentStarting);
    try {
      const id = await m.ensure(words.value);
      const opened = await openAgent(ctx, id, program.value);
      setText(agentNote, opened ? I.agentOpened(I.programs[program.value] ?? program.value) : I.agentRefused);
    } catch (err) {
      setText(agentNote, errorText(err));
    }
  });

  const ideas = mountIdeas(qs(el, '.idea-ideas'), ctx, m, async (project) => {
    await flush();
    const b = await m.startFor(project.id);
    const fields: Partial<Record<TextField, string>> = {};
    if (!b.name && /^[A-Za-z][A-Za-z0-9]{1,39}$/.test(project.name)) fields.name = project.name;
    if (!b.id && /^[a-z][a-z0-9]{1,31}$/.test(project.id)) fields.id = project.id;
    if (!b.kind && project.kind && /^[a-z][a-z-]{1,23}$/.test(project.kind)) fields.kind = project.kind;
    if (Object.keys(fields).length) await m.write(fields, '');
    words.focus();
  }, async () => {
    await flush();
    dirty.clear();
    await m.select(null);
    for (const key of all) fail(key, '');
    words.focus();
  });

  const kindList = qs<HTMLDataListElement>(el, '#idea-kinds');
  const offModel = m.watch(paint);
  const offLive = ctx.live.on('idea', (event) => {
    const d = event.data as { idea?: unknown } | null;
    if (d && d.idea === m.current()?.idea) void m.reload();
    ideas.refresh();
  });
  const offOpen = ctx.onOpen('idea', (args) => {
    const ready = typeof args.idea === 'string' && args.idea !== m.current()?.idea ? m.select(args.idea) : Promise.resolve();
    const show = ['proposed', 'round', 'found', 'reviews'].includes(String(args.show)) ? (args.show as Show) : null;
    if (show) void ready.then(() => window.requestAnimationFrame(() => rounds.show(show)));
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
    for (const t of timers.values()) window.clearTimeout(t);
    offProjects();
    offEngine();
    offOpen();
    offLive();
    offModel();
    ideas.stop();
  };
}

export const pane: PaneDef = { id: 'idea', title: I.title, icon: 'idea', order: -10, group: 'studio', mount };
