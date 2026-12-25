import './spec.css';
import { errorField, errorText, esc, icon, listState, patchList, qs, S, setAttr, setHtml, setText } from '../../shell';
import type { Columns, PaneDef, Project, ShellContext } from '../../shell';
import { onMac } from '../../shell/platform';
import { pathLead } from '../../guide';
import { Q } from './strings';
import { citedRow, takenRow } from './lists';
import { G } from '../../guide/strings';
import { markdown } from './markdown';
import { PLAIN } from './plain';
import { ALT_MAX, CHECK_KEYS, SECTION_KEYS } from './types';
import type { CheckItem, Section, SectionKey, SpecRead, WriteAnswer } from './types';

const P = S.spec;
const READ_WAIT_MS = 10000;
const WRITE_WAIT_MS = 15000;
const LATE_MS = 300;
const GLYPH: Record<string, string> = { done: 'check', todo: 'wait', warn: 'warn', fail: 'error', none: 'wait' };

interface Slot {
  key: SectionKey;
  card: HTMLElement;
  field: HTMLTextAreaElement | HTMLInputElement;
  preview: HTMLElement;
  chip: HTMLElement;
  save: HTMLButtonElement;
  revert: HTMLButtonElement;
  error: HTMLElement;
  saved: string;
  base: string;
  known: boolean;
  present: boolean;
  placeholder: boolean;
  saving: boolean;
  slow: boolean;
  elsewhere: boolean;
}

interface Draft { text: string; saved: string; base: string }

function sectionHtml(key: SectionKey): string {
  const line = key === 'instead_of';
  const about = `aria-describedby="spec-hint-${key}${line ? ` spec-count-${key}` : ''} spec-error-${key}"`;
  const shows = `role="group" aria-label="${esc(`${P.preview}: ${P.titles[key]}`)}"`;
  const editor = line
    ? `<div class="spec-line"><input class="input spec-field" type="text" maxlength="${ALT_MAX}" aria-labelledby="spec-h-${key}" ${about} spellcheck="true" disabled><span class="spec-count" id="spec-count-${key}">0 / ${ALT_MAX}</span></div>
       <div class="spec-preview spec-preview-line" ${shows}></div>`
    : `<div class="spec-edit" data-size="${key === 'features' || key === 'sources' ? 'tall' : 'short'}">
         <textarea class="spec-field" aria-labelledby="spec-h-${key}" ${about} spellcheck="true" disabled></textarea>
         <div class="spec-preview" ${shows} tabindex="0"></div>
       </div>`;
  return `
    <section class="spec-section" data-section="${key}" aria-labelledby="spec-h-${key}"${key === SECTION_KEYS[0] ? '' : ' hidden'}>
      <div class="spec-sec-head">
        <h2 id="spec-h-${key}">${esc(P.titles[key])}</h2>
        <span class="chip spec-state">${esc(P.state.none)}</span>
        <button class="btn sm ghost spec-revert" type="button" disabled>${esc(P.revert)}</button>
        <button class="btn sm spec-save" type="button" disabled>${icon('save')}<span>${esc(P.save)}</span></button>
      </div>
      <p class="spec-sec-path mono">${esc(P.paths[key])}</p>
      <p class="muted spec-hint" id="spec-hint-${key}" title="${esc(P.hints[key])}">${esc(P.hints[key])}</p>
      ${editor}
      <div class="field-error spec-error" id="spec-error-${key}" role="status"></div>
    </section>`;
}

function navHtml(key: SectionKey): string {
  return `<li class="spec-nav" data-nav="${key}" aria-selected="${key === SECTION_KEYS[0]}">
    <button class="spec-nav-main" type="button" aria-controls="spec-h-${key}"><span class="spec-nav-title">${esc(P.titles[key])}</span><span class="spec-nav-state">${esc(P.state.none)}</span></button>
  </li>`;
}

function citeHtml(): string {
  return `
    <form class="spec-add spec-cite" autocomplete="off">
      <h3>${esc(P.cite.title)}</h3>
      <div class="spec-add-grid">
        <input class="input" name="address" placeholder="${esc(P.cite.address)}" aria-label="${esc(P.cite.address)}" disabled>
        <input class="input" name="kind" placeholder="${esc(P.cite.kind)}" aria-label="${esc(P.cite.kind)}" disabled>
        <input class="input" name="title" placeholder="${esc(P.cite.titleField)}" aria-label="${esc(P.cite.titleField)}" disabled>
        <input class="input" name="established" placeholder="${esc(P.cite.established)}" aria-label="${esc(P.cite.established)}" disabled>
        <button class="btn" type="submit" disabled>${icon('plus')}<span>${esc(P.cite.add)}</span></button>
      </div>
      <div class="field-error spec-add-error" role="status"></div>
    </form>`;
}

function borrowHtml(): string {
  return `
    <form class="spec-add spec-borrow" autocomplete="off">
      <h3>${esc(P.borrow.title)}</h3>
      <div class="spec-add-grid">
        <select class="input" name="app" aria-label="${esc(P.borrow.app)}" disabled><option value="">${esc(P.borrow.noSource)}</option></select>
        <input class="input mono" name="path" placeholder="${esc(P.borrow.path)}" aria-label="${esc(P.borrow.path)}" disabled>
        <input class="input" name="used_for" placeholder="${esc(P.borrow.usedFor)}" aria-label="${esc(P.borrow.usedFor)}" disabled>
        <button class="btn" type="submit" disabled>${icon('plus')}<span>${esc(P.borrow.add)}</span></button>
      </div>
      <div class="field-error spec-add-error" role="status"></div>
    </form>`;
}

function render(el: HTMLElement, ctx: ShellContext): Columns {
  el.classList.add('sp');
  const cols = ctx.workspace.columns(el, {
    key: 'spec',
    left: { tabs: [{ id: 'sections', title: Q.sections }, { id: 'checklist', title: Q.checklist }] },
    centre: { title: Q.centre },
    right: { tabs: [{ id: 'sources', title: Q.sources, count: true }, { id: 'borrowed', title: Q.borrowed, count: true }] },
  });
  cols.left!.body('sections').innerHTML = `<ol class="spec-navs" aria-label="${esc(Q.sections)}">${SECTION_KEYS.map(navHtml).join('')}</ol>`;
  cols.centre.acts.innerHTML = `
    <button class="btn sm spec-undo" type="button" disabled>${icon('undo')}<span class="spec-undo-label">${esc(P.undo(0))}</span></button>
    <button class="btn sm spec-init" type="button" aria-label="${esc(P.init)}" disabled>${icon('plus')}<span>${esc(P.init)}</span></button>`;
  cols.centre.body().innerHTML = `
    <div class="spec-centre">
      <p class="spec-lead">${esc(P.noProject)}</p>
      <p class="note spec-note" data-tone="wait"><span class="note-glyph">${icon('wait')}</span><span class="note-text">${esc(P.noProjectNote)}</span></p>
      ${SECTION_KEYS.map(sectionHtml).join('')}
    </div>`;
  cols.right!.body('sources').innerHTML = `
    <div class="ws-group"><span>${esc(Q.cited)}</span></div>
    <div class="list spec-list spec-cited-list" data-state="empty"><ul class="spec-cited"></ul><div class="list-state"><span class="list-state-text">${esc(Q.citedNone)}</span></div></div>
    ${citeHtml()}`;
  cols.right!.body('borrowed').innerHTML = `
    <div class="ws-group"><span>${esc(Q.taken)}</span></div>
    <div class="list spec-list spec-taken-list" data-state="empty"><ul class="spec-taken"></ul><div class="list-state"><span class="list-state-text">${esc(Q.takenNone)}</span></div></div>
    ${borrowHtml()}`;
  cols.left!.body('checklist').innerHTML = `
      <section class="spec-check" aria-labelledby="spec-check">
        <div class="ws-group"><span id="spec-check">${esc(P.checkTitle)}</span><span class="chip spec-check-count">${esc(P.checkNone)}</span></div>
        <p class="spec-check-lead">${esc(P.checkLead)}</p>
        <ol class="spec-items">${CHECK_KEYS.map(
          (k) => `<li class="spec-item" data-item="${k}" data-state="none">
            <span class="spec-item-glyph">${icon('wait')}</span>
            <span class="spec-item-label" id="spec-item-${k}" title="${esc(`${P.items[k]}: ${PLAIN[k]}`)}"><span class="spec-item-term">${esc(P.items[k])}</span><span class="spec-item-plain">${esc(PLAIN[k])}</span></span>
            <span class="spec-item-detail">${esc(P.itemNone)}</span>
            <span class="chip spec-item-tag"${['instead_of', 'statement', 'borrowed', 'sources'].includes(k) ? '' : ' data-off'}>${esc(P.registry)}</span>
            <button class="btn ghost spec-item-go" type="button" id="spec-go-${k}" aria-labelledby="spec-go-${k} spec-item-${k}" data-go="${k}" disabled>${esc(P.open)}</button>
          </li>`,
        ).join('')}</ol>
      </section>`;
  return cols;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const cols = render(el, ctx);
  let picked: SectionKey = SECTION_KEYS[0];
  function pick(key: SectionKey, focus = false): void {
    cols.centre.body().scrollTop = 0;
    if (key !== picked) {
      picked = key;
      for (const k of SECTION_KEYS) {
        const card = slots.get(k)?.card;
        if (card && card.hidden !== (k !== key)) card.hidden = k !== key;
        setAttr(qs(el, `[data-nav="${k}"]`), 'aria-selected', k === key ? 'true' : 'false');
      }
    }
    const slot = slots.get(key);
    if (focus && slot && !slot.field.disabled) slot.field.focus({ preventScroll: true });
  }
  const titled = new MutationObserver((changes) => {
    for (const c of changes) {
      const line = (c.target instanceof Element ? c.target : c.target.parentElement)?.closest('.field-error');
      if (line) setAttr(line as HTMLElement, 'title', line.textContent || null);
    }
  });
  for (const line of el.querySelectorAll('.field-error')) titled.observe(line, { childList: true, characterData: true, subtree: true });
  const initBtn = qs<HTMLButtonElement>(el, '.spec-init');
  const undoBtn = qs<HTMLButtonElement>(el, '.spec-undo');
  const cite = qs<HTMLFormElement>(el, '.spec-cite');
  const borrow = qs<HTMLFormElement>(el, '.spec-borrow');
  const slots = new Map<SectionKey, Slot>();
  for (const key of SECTION_KEYS) {
    const card = qs(el, `[data-section="${key}"]`);
    slots.set(key, {
      key,
      card,
      field: qs<HTMLTextAreaElement | HTMLInputElement>(card, '.spec-field'),
      preview: qs(card, '.spec-preview'),
      chip: qs(card, '.spec-state'),
      save: qs<HTMLButtonElement>(card, '.spec-save'),
      revert: qs<HTMLButtonElement>(card, '.spec-revert'),
      error: qs(card, '.spec-error'),
      saved: '',
      base: '',
      known: false,
      present: false,
      placeholder: false,
      saving: false,
      slow: false,
      elsewhere: false,
    });
  }

  let project: Project | null = null;
  let data: SpecRead | null = null;
  let loadToken = 0;
  let busy = false;
  let state: 'none' | 'loading' | 'ready' | 'missing' | 'error' = 'none';
  let problem = '';
  let undoCount = 0;
  let pendingBorrow: { app: string; path: string } | null = null;
  const previewFrames = new Map<SectionKey, number>();
  const drafts = new Map<string, Map<SectionKey, Draft>>();

  function edited(slot: Slot): boolean {
    return slot.known && slot.field.value !== slot.saved;
  }

  function shows(id: string): boolean {
    return project?.id === id && data?.id === id;
  }

  function keepDrafts(): void {
    if (!data) return;
    const kept = new Map<SectionKey, Draft>();
    for (const slot of slots.values()) {
      if (edited(slot)) kept.set(slot.key, { text: slot.field.value, saved: slot.saved, base: slot.base });
      setText(slot.error, '');
    }
    if (kept.size) drafts.set(data.id, kept);
  }

  function dropDraft(id: string, key: SectionKey, text: string): void {
    const kept = drafts.get(id);
    if (kept?.get(key)?.text !== text) return;
    kept.delete(key);
    if (!kept.size) drafts.delete(id);
  }

  function putBack(slot: Slot, draft: Draft): void {
    slot.saved = draft.saved;
    slot.base = draft.base;
    slot.known = true;
    slot.field.value = draft.text;
    paintPreview(slot);
  }

  function note(tone: string, glyph: string, text: string): void {
    const box = qs(el, '.spec-note');
    setAttr(box, 'data-tone', tone);
    setHtml(qs(box, '.note-glyph'), icon(glyph));
    setText(qs(box, '.note-text'), text);
  }

  function unsaved(): number {
    let n = 0;
    for (const slot of slots.values()) if (slot.known && slot.field.value !== slot.saved) n += 1;
    return n;
  }

  function papers(): boolean {
    return !!data && data.spec.exists && data.provenance.exists;
  }

  function paintPreview(slot: Slot): void {
    const value = slot.field.value;
    if (slot.key === 'instead_of') setHtml(slot.preview, value.trim() ? `<span>${esc(P.insteadOf(value.trim()))}</span>` : `<span class="faint">${esc(P.insteadNone)}</span>`);
    else setHtml(slot.preview, value.trim() ? markdown(value) : `<p class="faint">${esc(P.previewEmpty)}</p>`);
    if (slot.key === 'instead_of') setText(qs(slot.card, '.spec-count'), `${value.length} / ${ALT_MAX}`);
  }

  function schedulePreview(slot: Slot): void {
    if (previewFrames.has(slot.key)) return;
    previewFrames.set(
      slot.key,
      requestAnimationFrame(() => {
        previewFrames.delete(slot.key);
        paintPreview(slot);
      }),
    );
  }

  function paintSlot(slot: Slot): void {
    const open = state === 'ready' && (slot.key === 'instead_of' ? true : papers());
    const editable = open && !slot.saving;
    const fileOk = slot.key !== 'instead_of' || (data?.sections.find((s) => s.key === 'instead_of')?.file_exists ?? false);
    slot.field.disabled = !open || !fileOk;
    slot.field.readOnly = slot.saving;
    const dirty = slot.known && slot.field.value !== slot.saved;
    let label = P.state.none;
    let tone: string | null = null;
    if (state === 'ready' && slot.known) {
      if (slot.saving && slot.slow) [label, tone] = [P.state.saving, 'wait'];
      else if (slot.elsewhere && dirty) [label, tone] = [P.state.elsewhere, 'down'];
      else if (dirty) [label, tone] = [P.state.edited, 'wait'];
      else if (!slot.present) [label, tone] = [slot.key === 'instead_of' ? P.state.unset : P.state.missing, null];
      else if (slot.placeholder) [label, tone] = [P.state.hint, null];
      else [label, tone] = [P.state.saved, 'up'];
    }
    setText(slot.chip, label);
    setAttr(slot.chip, 'data-tone', tone);
    const nav = qs(el, `[data-nav="${slot.key}"]`);
    setText(qs(nav, '.spec-nav-state'), label);
    setAttr(nav, 'data-tone', tone);
    slot.save.disabled = !editable || !fileOk || !dirty;
    slot.revert.disabled = !editable || !dirty;
    setAttr(slot.card, 'data-dirty', dirty ? '' : null);
  }

  function paintChecklist(): void {
    const items = new Map<string, CheckItem>((data?.checklist ?? []).map((i) => [i.key, i]));
    let done = 0;
    for (const key of CHECK_KEYS) {
      const li = qs(el, `[data-item="${key}"]`);
      const item = state === 'ready' ? items.get(key) : undefined;
      const st = item?.state ?? 'none';
      if (st === 'done') done += 1;
      setAttr(li, 'data-state', st);
      setHtml(qs(li, '.spec-item-glyph'), icon(GLYPH[st]));
      const detail = qs(li, '.spec-item-detail');
      setText(detail, item ? item.detail : state === 'loading' ? P.itemLoading : P.itemNone);
      setAttr(detail, 'title', item?.detail ?? null);
      setAttr(qs(li, '.spec-item-glyph'), 'aria-label', P.itemState[st]);
      qs<HTMLButtonElement>(li, '.spec-item-go').disabled = !item?.section;
    }
    setText(qs(el, '.spec-check-count'), state === 'ready' ? P.checkCount(done, CHECK_KEYS.length) : P.checkNone);
  }

  function paintHead(): void {
    const lead = qs(el, '.spec-lead');
    setText(lead, project ? P.lead(project.name, data?.folder ?? '') : P.noProject);
    setAttr(lead, 'title', lead.textContent || null);
    initBtn.disabled = busy || state !== 'ready' || papers();
    initBtn.classList.toggle('primary', state === 'ready' && !papers());
    setAttr(initBtn, 'title', state === 'ready' && papers() ? G.specStarted : null);
    undoBtn.disabled = busy || state !== 'ready' || undoCount === 0;
    setText(qs(el, '.spec-undo-label'), P.undo(undoCount));
    setAttr(undoBtn, 'title', undoCount && data?.undo.section ? P.undoTitle(P.titles[data.undo.section]) : P.undoNone);
    if (state === 'none') note('wait', 'wait', P.noProjectNote);
    else if (state === 'loading') note('wait', 'wait', P.loading);
    else if (state === 'error') note('down', 'error', problem);
    else if (!papers()) note('wait', 'review', P.notStarted);
    else if (problem) note('down', 'error', problem);
    else if (unsaved()) note('wait', 'save', P.unsaved(unsaved()));
    else note('up', 'check', P.readyNote);
    const adding = state === 'ready' && papers() && !busy;
    for (const form of [cite, borrow]) {
      for (const input of Array.from(form.querySelectorAll<HTMLInputElement | HTMLSelectElement | HTMLButtonElement>('input, select, button'))) input.disabled = !adding;
    }
  }

  function paintRefs(): void {
    const ready = state === 'ready' && !!data;
    const cited = ready ? data!.sources : [];
    const taken = ready ? data!.borrowed : [];
    patchList(qs(el, '.spec-cited'), cited, citedRow);
    patchList(qs(el, '.spec-taken'), taken, takenRow);
    listState(qs(el, '.spec-cited-list'), cited.length ? 'ready' : 'empty', Q.citedNone);
    listState(qs(el, '.spec-taken-list'), taken.length ? 'ready' : 'empty', Q.takenNone);
    cols.right?.count('sources', ready ? cited.length : null);
    cols.right?.count('borrowed', ready ? taken.length : null);
  }

  function paintAll(): void {
    paintHead();
    paintChecklist();
    paintRefs();
    for (const slot of slots.values()) paintSlot(slot);
  }

  function take(section: Section, force: boolean): void {
    const slot = slots.get(section.key);
    if (!slot) return;
    const dirty = edited(slot) && slot.field.value !== section.text;
    if (dirty && !force) {
      slot.elsewhere = section.base !== slot.base;
      slot.present = section.present;
      slot.placeholder = section.placeholder;
      return;
    }
    slot.saved = section.text;
    slot.base = section.base;
    slot.present = section.present;
    slot.placeholder = section.placeholder;
    slot.known = true;
    slot.elsewhere = false;
    if (slot.field.value !== section.text) slot.field.value = section.text;
    paintPreview(slot);
  }

  async function loadSources(): Promise<void> {
    const select = qs<HTMLSelectElement>(borrow, 'select');
    try {
      const got = await ctx.engine.get<{ sources: { app: string; name: string | null; tag: string | null; present: boolean }[] }>('/api/sources', READ_WAIT_MS);
      const present = got.sources.filter((s) => s.present);
      const want = select.value;
      setHtml(select, present.length ? present.map((s) => `<option value="${esc(s.app)}">${esc(`${s.name || s.app} ${s.tag ?? ''}`.trim())}</option>`).join('') : `<option value="">${esc(P.borrow.noSource)}</option>`);
      if (present.some((s) => s.app === want)) select.value = want;
      applyBorrow();
    } catch {
      return;
    }
  }

  function applyBorrow(): void {
    if (!pendingBorrow) return;
    const select = qs<HTMLSelectElement>(borrow, 'select');
    if (!Array.from(select.options).some((o) => o.value === pendingBorrow?.app)) return;
    select.value = pendingBorrow.app;
    qs<HTMLInputElement>(borrow, '[name="path"]').value = pendingBorrow.path;
    pendingBorrow = null;
    cols.right?.select('borrowed');
    borrow.scrollIntoView({ block: 'nearest' });
    const used = qs<HTMLInputElement>(borrow, '[name="used_for"]');
    if (!used.disabled) used.focus({ preventScroll: true });
  }

  async function load(force = false): Promise<void> {
    const token = ++loadToken;
    if (!project || !project.exists) {
      data = null;
      state = 'none';
      for (const slot of slots.values()) {
        slot.known = false;
        slot.field.value = '';
        slot.saved = '';
        paintPreview(slot);
      }
      paintAll();
      return;
    }
    if (!data || data.id !== project.id) state = 'loading';
    paintAll();
    try {
      const got = await ctx.engine.get<SpecRead>(`/api/projects/${encodeURIComponent(project.id)}/spec`, READ_WAIT_MS);
      if (token !== loadToken) return;
      const fresh = !data || data.id !== got.id;
      data = got;
      state = 'ready';
      problem = '';
      undoCount = got.undo.count;
      const kept = drafts.get(got.id);
      drafts.delete(got.id);
      for (const section of got.sections) {
        const draft = kept?.get(section.key);
        const slot = slots.get(section.key);
        if (draft && slot) putBack(slot, draft);
        take(section, !draft && (force || fresh));
      }
    } catch (err) {
      if (token !== loadToken) return;
      state = 'error';
      problem = errorText(err);
    }
    void loadSources();
    paintAll();
  }

  async function save(slot: Slot): Promise<void> {
    if (!project || slot.saving || slot.field.disabled) return;
    const at = project.id;
    const text = slot.field.value;
    slot.saving = true;
    slot.slow = false;
    const late = window.setTimeout(() => {
      slot.slow = true;
      paintSlot(slot);
    }, LATE_MS);
    setText(slot.error, '');
    paintSlot(slot);
    try {
      const got = await ctx.engine.post<WriteAnswer>(`/api/projects/${encodeURIComponent(at)}/spec/section`, { section: slot.key, text, base: slot.base }, WRITE_WAIT_MS);
      if (shows(at)) {
        slot.saved = got.text;
        slot.base = got.base;
        slot.elsewhere = false;
        if (slot.field.value === text && got.text !== text) slot.field.value = got.text;
        undoCount = got.undo;
      } else dropDraft(at, slot.key, text);
    } catch (err) {
      if (shows(at)) {
        setText(slot.error, errorField(err) === 'base' ? P.changedElsewhere : errorText(err));
        if (errorField(err) === 'base') slot.elsewhere = true;
      }
    }
    window.clearTimeout(late);
    slot.saving = false;
    slot.slow = false;
    paintPreview(slot);
    await load();
    const now = document.activeElement;
    if ((!now || now === document.body || now === slot.save) && !slot.field.disabled) slot.field.focus({ preventScroll: true });
  }

  async function undo(): Promise<void> {
    if (!project || busy) return;
    const at = project.id;
    const last = data?.undo.section;
    const held = last ? slots.get(last) : undefined;
    if (last && held && edited(held)) {
      problem = P.undoUnsaved(P.titles[last]);
      paintHead();
      return;
    }
    busy = true;
    paintHead();
    let refused = '';
    try {
      const got = await ctx.engine.post<WriteAnswer>(`/api/projects/${encodeURIComponent(at)}/spec/undo`, {}, WRITE_WAIT_MS);
      const slot = slots.get(got.section);
      if (shows(at)) undoCount = got.undo;
      if (shows(at) && slot && !edited(slot)) {
        slot.field.value = got.text;
        slot.saved = got.text;
        slot.base = got.base;
        slot.elsewhere = false;
        paintPreview(slot);
      }
    } catch (err) {
      refused = errorText(err);
    }
    busy = false;
    await load();
    if (refused && shows(at) && state === 'ready') {
      problem = refused;
      paintHead();
    }
    if (!document.activeElement || document.activeElement === document.body) (undoBtn.disabled ? el : undoBtn).focus({ preventScroll: true });
  }

  async function add(form: HTMLFormElement, path: string, body: Record<string, string>): Promise<void> {
    if (!project || busy) return;
    const error = qs(form, '.spec-add-error');
    busy = true;
    setText(error, '');
    paintHead();
    try {
      const got = await ctx.engine.post<{ source?: string; part?: string; verdict?: string; reason?: string }>(`/api/projects/${encodeURIComponent(project.id)}/spec/${path}`, body, WRITE_WAIT_MS);
      for (const input of Array.from(form.querySelectorAll<HTMLInputElement>('input'))) input.value = '';
      setText(error, got.source ? P.cite.added(got.source) : got.part ? P.borrow.added(got.part, got.verdict ?? '', got.reason ?? '') : '');
      setAttr(error, 'data-tone', got.verdict === 'read' ? 'down' : 'up');
    } catch (err) {
      setText(error, errorText(err));
      setAttr(error, 'data-tone', 'down');
    }
    busy = false;
    await load();
    const first = form.querySelector<HTMLElement>('input:not(:disabled), select:not(:disabled)');
    if ((!document.activeElement || document.activeElement === document.body) && first) first.focus({ preventScroll: true });
  }

  initBtn.addEventListener('click', async () => {
    if (!project || busy) return;
    busy = true;
    paintHead();
    try {
      await ctx.engine.post<unknown>(`/api/projects/${encodeURIComponent(project.id)}/spec`, undefined, WRITE_WAIT_MS);
      problem = '';
    } catch (err) {
      problem = errorText(err);
    }
    busy = false;
    await load();
    const goal = slots.get('goal');
    if (document.activeElement === document.body || document.activeElement === initBtn) (initBtn.disabled && goal && !goal.field.disabled ? goal.field : el).focus({ preventScroll: true });
  });

  undoBtn.addEventListener('click', () => void undo());

  for (const slot of slots.values()) {
    slot.field.addEventListener('input', () => {
      schedulePreview(slot);
      paintSlot(slot);
      paintHead();
    });
    slot.field.addEventListener('keydown', (ev) => {
      const e = ev as KeyboardEvent;
      const primary = onMac() ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey;
      if (primary && !e.altKey && !e.shiftKey && e.code === 'KeyS') {
        e.preventDefault();
        void save(slot);
      } else if (e.key === 'Enter' && slot.key === 'instead_of') {
        e.preventDefault();
        void save(slot);
      }
    });
    slot.save.addEventListener('click', () => void save(slot));
    slot.revert.addEventListener('click', () => {
      slot.field.value = slot.saved;
      slot.elsewhere = false;
      setText(slot.error, '');
      paintPreview(slot);
      paintSlot(slot);
      void load();
    });
  }

  cite.addEventListener('submit', (ev) => {
    ev.preventDefault();
    const f = new FormData(cite);
    void add(cite, 'sources', { address: String(f.get('address') ?? ''), kind: String(f.get('kind') ?? ''), title: String(f.get('title') ?? ''), established: String(f.get('established') ?? '') });
  });

  borrow.addEventListener('submit', (ev) => {
    ev.preventDefault();
    const f = new FormData(borrow);
    void add(borrow, 'borrowed', { app: String(f.get('app') ?? ''), path: String(f.get('path') ?? ''), used_for: String(f.get('used_for') ?? '') });
  });

  qs(el, '.spec-items').addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('.spec-item-go');
    const key = btn?.dataset.go;
    const item = data?.checklist.find((i) => i.key === key);
    const slot = item?.section ? slots.get(item.section) : undefined;
    if (!slot) return;
    pick(slot.key, true);
  });

  qs(el, '.spec-navs').addEventListener('click', (ev) => {
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.spec-nav');
    if (li?.dataset.nav) pick(li.dataset.nav as SectionKey);
  });
  qs(el, '.spec-navs').addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
    ev.preventDefault();
    const at = SECTION_KEYS.indexOf(picked);
    const next = SECTION_KEYS[Math.min(SECTION_KEYS.length - 1, Math.max(0, at + (ev.key === 'ArrowDown' ? 1 : -1)))];
    pick(next);
    qs<HTMLButtonElement>(el, `[data-nav="${next}"] .spec-nav-main`).focus();
  });

  const offProjects = ctx.projects.watch((s) => {
    const next = s.list.find((p) => p.id === s.currentId) ?? null;
    const changed = (next?.id ?? '') !== (project?.id ?? '') || next?.exists !== project?.exists;
    if (changed) keepDrafts();
    project = next;
    if (changed) void load(true);
    else paintHead();
  });
  const offLive = [
    ctx.live.on('spec', (ev) => {
      const id = (ev.data as { id?: string } | null)?.id;
      if (project && id === project.id) void load();
    }),
    ctx.live.on('source', () => void loadSources()),
    ctx.live.on(ctx.live.opened, () => void load()),
  ];
  const offOpen = ctx.onOpen('spec', (args) => {
    const wanted = args.borrow as { app?: unknown; path?: unknown } | undefined;
    if (wanted && typeof wanted.app === 'string' && typeof wanted.path === 'string') {
      pendingBorrow = { app: wanted.app, path: wanted.path };
      applyBorrow();
      void loadSources();
      return;
    }
    const slot = typeof args.section === 'string' ? slots.get(args.section as SectionKey) : undefined;
    if (slot) pick(slot.key);
  });

  const guard = (ev: BeforeUnloadEvent) => {
    if (unsaved() || drafts.size) ev.preventDefault();
  };
  window.addEventListener('beforeunload', guard);

  for (const slot of slots.values()) paintPreview(slot);
  paintAll();
  const offPath = pathLead(qs(el, '.spec-lead'));
  return () => {
    offPath();
    window.removeEventListener('beforeunload', guard);
    offProjects();
    for (const off of offLive) off();
    offOpen();
  };
}

export const pane: PaneDef = { id: 'spec', title: 'Spec', icon: 'spec', order: 35, group: 'steps', place: 'step', mount };
