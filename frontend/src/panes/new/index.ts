import '../home/studio.css';
import './new.css';
import { chooseFolder, errorField, errorText, esc, icon, inDesktop, onAndroid, qs, setAttr, setText, S } from '../../shell';
import { paintPreview, previewHtml } from './preview';
import { ideaPickHtml, mountIdeaPick, pickName } from './ideas';
import { mountStackPick, stackPickHtml } from './stacks';
import type { NewProject, PaneDef, ShellContext } from '../../shell';
import { FIELDS, identifierFrom, idFrom, problems } from './rules';
import type { FieldName } from './rules';
import { fillKinds, kinds } from './kinds';
import { NB } from './strings';

const N = S.new;

interface FieldView {
  label: string;
  hint: string;
  wide?: boolean;
  mono?: boolean;
  placeholder?: string;
  max?: number;
  numeric?: boolean;
  licence?: boolean;
  choose?: boolean;
  fixed?: string;
}

interface LicenceRow {
  id: string;
  copyleft: boolean;
  note: string | null;
}

interface LicenceAnswer {
  default?: string;
  licences?: LicenceRow[];
  chosen?: { licence: string; well_formed: boolean; note: string | null };
}

const JUDGE_MS = 250;
const LATE_MS = 300;

function views(desktop: boolean): Record<FieldName, FieldView> {
  return {
    name: { label: N.name, hint: N.nameHint, max: 64 },
    id: { label: N.id, hint: N.idHint, mono: true, max: 32 },
    folder: onAndroid() ? { label: N.folder, hint: NB.folderHintAndroid, wide: true, fixed: NB.folderAndroid } : { label: N.folder, hint: desktop ? N.folderHintDesktop : N.folderHintBrowser, wide: true, mono: true, choose: desktop },
    identifier: { label: N.identifier, hint: N.identifierHint, mono: true, max: 128 },
    kind: { label: N.kind, hint: N.kindHint, mono: true, max: 24 },
    summary: { label: N.summary, hint: N.summaryHint, wide: true, max: 160 },
    licence: { label: N.licence, hint: N.licenceHint, wide: true, mono: true, max: 41, placeholder: N.licencePlaceholder, licence: true },
    hue: { label: N.hue, hint: N.hueHint, mono: true, max: 7, placeholder: N.huePlaceholder },
    window_port: { label: N.windowPort, hint: N.portHint, mono: true, numeric: true, placeholder: N.portPlaceholder },
    engine_port: { label: N.enginePort, hint: N.portHint, mono: true, numeric: true, placeholder: N.portPlaceholder },
  };
}

function fieldHtml(name: FieldName, v: FieldView): string {
  const id = `new-${name}`;
  const attrs = [
    `class="input${v.mono ? ' mono' : ''}"`,
    `id="${id}"`,
    `name="${name}"`,
    'autocomplete="off"',
    'spellcheck="false"',
    `aria-describedby="${id}-hint ${id}-error"`,
    v.max ? `maxlength="${v.max}"` : '',
    v.numeric ? 'inputmode="numeric"' : '',
    name === 'kind' ? 'list="new-kinds"' : '',
    v.placeholder ? `placeholder="${esc(v.placeholder)}"` : '',
    v.licence ? `readonly value="${esc(N.licenceValue)}"` : '',
    v.fixed ? `readonly value="${esc(v.fixed)}"` : '',
  ]
    .filter(Boolean)
    .join(' ');
  const input = `<input ${attrs} />`;
  const pick = `<select class="select new-licence-pick" aria-label="${esc(N.licencePick)}" aria-controls="${id}"><option value="${esc(N.licenceValue)}" selected>${esc(N.licenceValue)}</option><option value="">${esc(N.licenceOther)}</option></select>`;
  const control = v.choose
    ? `<div class="field-line">${input}<button class="btn" type="button" data-act="choose">${icon('folder-open')}<span>${esc(N.choose)}</span></button></div>`
    : v.licence
      ? `<div class="field-line">${pick}${input}</div>`
      : input;
  return `<div class="field${v.wide ? ' new-wide' : ''}" data-field="${name}">
    <label for="${id}">${esc(v.label)}</label>
    ${control}
    <div class="field-hint${v.licence ? ' new-licence-note' : ''}" id="${id}-hint"${v.licence ? ' aria-live="polite"' : ''}>${esc(v.hint)}</div>
    <div class="field-error" id="${id}-error"></div>
  </div>`;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const desktop = inDesktop();
  const v = views(desktop);
  const group = (fs: FieldName[]) => fs.map((f) => fieldHtml(f, v[f])).join('');
  el.innerHTML = `
    <div class="studio-fill new">
      <header class="studio-head">
        <span class="studio-mark">${icon('new')}</span>
        <div class="studio-title"><h1>${esc(NB.title)}</h1><p title="${esc(N.lead)}">${esc(N.lead)}</p></div>
      </header>
      <div class="studio-body new-body">
        <form class="new-form" novalidate>
          <div class="new-fields">
            <section class="studio-step"><div class="section-title"><span class="studio-num">1</span>${esc(NB.stepIdea)}</div>${ideaPickHtml()}</section>
            <section class="studio-step"><div class="section-title"><span class="studio-num">2</span>${esc(NB.stepApp)}</div><div class="new-grid">${group(['name', 'id', 'kind', 'identifier', 'summary'])}${stackPickHtml()}${group(['licence', 'hue'])}</div></section>
            <section class="studio-step"><div class="section-title"><span class="studio-num">3</span>${esc(NB.stepWhere)}</div><div class="new-grid">${group(['folder', 'window_port', 'engine_port'])}</div></section>
            <datalist id="new-kinds"></datalist>
            <div class="new-actions">
              <button class="btn primary lg new-create" type="submit">${icon('plus')}<span class="new-create-label">${esc(NB.create)}</span></button>
              <span class="new-status" role="status"></span>
            </div>
          </div>
          ${previewHtml()}
        </form>
      </div>
    </div>`;

  const form = qs<HTMLFormElement>(el, '.new-form');
  const input = (f: FieldName) => qs<HTMLInputElement>(el, `#new-${f}`);
  const create = qs<HTMLButtonElement>(el, '.new-create');
  const status = qs(el, '.new-status');
  new MutationObserver(() => setAttr(status, 'title', status.textContent || null)).observe(status, { childList: true, characterData: true, subtree: true });
  const touched = { id: false, identifier: false };
  let busy = false;
  let tried = false;

  function values(): Record<FieldName, string> {
    const out = {} as Record<FieldName, string>;
    for (const f of FIELDS) out[f] = input(f).value.trim();
    return out;
  }

  function showErrors(errs: Partial<Record<FieldName, string>>): void {
    for (const f of FIELDS) {
      const text = errs[f] ?? '';
      const line = qs(el, `#new-${f}-error`);
      setText(line, text);
      setAttr(line, 'title', text || null);
      setAttr(input(f), 'aria-invalid', text ? 'true' : null);
    }
  }

  function derive(): void {
    if (!touched.id) input('id').value = idFrom(input('name').value);
    if (!touched.identifier) input('identifier').value = identifierFrom(input('id').value.trim());
  }

  let fromIdea = '';
  let fromName = '';
  const preview = qs(el, '.new-preview');

  const stackPick = mountStackPick(el, ctx, () => refresh());

  function refresh(): void {
    const vals = values();
    stackPick.about(vals.summary, vals.kind);
    paintPreview(preview, { ...vals, stack: stackPick.id(), stackName: stackPick.name() }, fromIdea ? fromName || fromIdea : '');
  }

  function fillFrom(brief: Partial<Record<'name' | 'id' | 'kind' | 'summary', string>> & { idea: string }): void {
    fromIdea = brief.idea;
    fromName = brief.name || '';
    for (const f of ['name', 'id', 'kind', 'summary'] as const) input(f).value = typeof brief[f] === 'string' ? brief[f] : '';
    touched.id = input('id').value.trim() !== '';
    touched.identifier = false;
    derive();
    if (tried) showErrors(problems(values()));
    refresh();
  }

  const ideaPick = mountIdeaPick(el, ctx, (b) => {
    if (!b) {
      fromIdea = '';
      fromName = '';
      setText(status, '');
      refresh();
      return;
    }
    fillFrom(b);
    fromName = pickName(b);
    refresh();
    setText(status, NB.ideaPicked(fromName));
  });

  function body(vals: Record<FieldName, string>): NewProject {
    const out: NewProject & { idea?: string } = { name: vals.name, id: vals.id, folder: vals.folder, stack: stackPick.id(), licence: vals.licence };
    if (fromIdea) out.idea = fromIdea;
    if (vals.identifier) out.identifier = vals.identifier;
    if (vals.kind) out.kind = vals.kind;
    if (vals.summary) out.summary = vals.summary;
    if (vals.hue) out.hue = vals.hue.toLowerCase();
    if (vals.window_port) out.window_port = Number(vals.window_port);
    if (vals.engine_port) out.engine_port = Number(vals.engine_port);
    return out;
  }

  let late = 0;
  function setBusy(on: boolean): void {
    busy = on;
    setAttr(create, 'aria-disabled', on ? 'true' : null);
    window.clearTimeout(late);
    if (on) late = window.setTimeout(() => setText(qs(el, '.new-create-label'), N.creating), LATE_MS);
    else setText(qs(el, '.new-create-label'), NB.create);
  }

  const pick = qs<HTMLSelectElement>(el, '.new-licence-pick');
  const note = qs(el, '#new-licence-hint');
  let listed: LicenceRow[] = [];
  let judged = 0;
  let judgeTimer = 0;

  function fillLicences(rows: LicenceRow[]): void {
    const other = pick.options[pick.options.length - 1];
    const have = new Set(Array.from(pick.options, (o) => o.value));
    for (const row of rows) {
      if (have.has(row.id)) continue;
      const option = document.createElement('option');
      option.value = row.id;
      option.textContent = row.id;
      pick.insertBefore(option, other);
    }
  }

  function judge(value: string): void {
    const ticket = ++judged;
    window.clearTimeout(judgeTimer);
    judgeTimer = window.setTimeout(async () => {
      try {
        const answer = await ctx.engine.get<LicenceAnswer>(`/api/new/licences?licence=${encodeURIComponent(value)}`);
        if (ticket !== judged || pick.value !== '') return;
        setText(note, answer.chosen?.well_formed && answer.chosen.note ? answer.chosen.note : N.licenceTyping);
      } catch {
        return;
      }
    }, JUDGE_MS);
  }

  function showNote(): void {
    if (pick.value === '') {
      const typed = input('licence').value.trim();
      if (!typed) {
        judged++;
        setText(note, N.licenceTyping);
      } else {
        judge(typed);
      }
      return;
    }
    judged++;
    setText(note, listed.find((row) => row.id === pick.value)?.note ?? N.licenceHint);
  }

  function choosePick(): void {
    const field = input('licence');
    if (pick.value) {
      field.value = pick.value;
      field.readOnly = true;
    } else {
      field.readOnly = false;
      field.value = '';
      field.focus();
    }
  }

  let licenceTouched = false;
  let preferred = '';

  function startOn(licence: string): void {
    if (licenceTouched || !licence) return;
    const field = input('licence');
    const listedHere = Array.from(pick.options).some((o) => o.value === licence);
    if (listedHere) {
      pick.value = licence;
      field.readOnly = true;
    } else if (listed.length) {
      pick.value = '';
      field.readOnly = false;
    } else {
      return;
    }
    if (field.value !== licence) field.value = licence;
    showNote();
    refresh();
  }

  async function loadLicences(): Promise<void> {
    if (listed.length) return;
    try {
      const answer = await ctx.engine.get<LicenceAnswer>('/api/new/licences');
      listed = Array.isArray(answer.licences) ? answer.licences : [];
      fillLicences(listed);
      if (pick.value) showNote();
      startOn(preferred);
    } catch {
      return;
    }
  }

  form.addEventListener('input', (ev) => {
    const name = (ev.target as HTMLInputElement).name as FieldName;
    if (name === 'id') touched.id = input('id').value.trim() !== '';
    if (name === 'identifier') touched.identifier = input('identifier').value.trim() !== '';
    if (ev.target === pick || name === 'licence') licenceTouched = true;
    if (ev.target === pick) choosePick();
    if (ev.target === pick || name === 'licence') showNote();
    derive();
    if (tried) showErrors(problems(values()));
    if (status.textContent) setText(status, '');
    refresh();
  });

  if (desktop) {
    qs(el, '[data-act="choose"]').addEventListener('click', async () => {
      const choice = await chooseFolder(N.folder);
      if (choice.kind === 'chosen') {
        input('folder').value = choice.path;
        if (tried) showErrors(problems(values()));
        refresh();
      } else if (choice.kind === 'unavailable') {
        input('folder').focus();
      }
    });
  }

  form.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    if (busy) return;
    tried = true;
    const vals = values();
    const errs = problems(vals);
    showErrors(errs);
    const first = FIELDS.find((f) => errs[f]);
    if (first) {
      setText(status, N.fixFields);
      input(first).focus();
      return;
    }
    setBusy(true);
    setText(status, '');
    try {
      const made = await ctx.projects.create(body(vals));
      setText(status, N.made(made.name));
      for (const f of FIELDS) if (f !== 'licence' && f !== 'folder') input(f).value = '';
      touched.id = false;
      touched.identifier = false;
      tried = false;
      fromIdea = '';
      ideaPick.set('');
      stackPick.reset();
      refresh();
      void propose();
      ctx.openPane('project', { from: 'new', id: made.id });
    } catch (err) {
      const field = errorField(err) as FieldName;
      if (FIELDS.includes(field)) {
        showErrors({ [field]: errorText(err) });
        setText(status, N.fixFields);
        input(field).focus();
      } else {
        setText(status, errorText(err));
      }
    } finally {
      setBusy(false);
    }
  });

  let proposed = '';
  const portsNow = (): string => `${input('window_port').value.trim()} ${input('engine_port').value.trim()}`;

  async function propose(): Promise<void> {
    const mine = proposed !== '' && portsNow() === proposed;
    if (!mine && (input('window_port').value.trim() || input('engine_port').value.trim())) return;
    try {
      const block = await ctx.engine.get<{ window: number; engine: number }>('/api/new/ports');
      if (portsNow() !== (mine ? proposed : ' ')) return;
      if (input('window_port').value !== String(block.window)) input('window_port').value = String(block.window);
      if (input('engine_port').value !== String(block.engine)) input('engine_port').value = String(block.engine);
      proposed = portsNow();
      refresh();
    } catch {
      return;
    }
  }

  const offTied = ctx.live.on('idea', (event) => {
    const d = event.data as { idea?: unknown; project?: unknown; what?: unknown } | null;
    if (busy || !fromIdea || d?.idea !== fromIdea || d.what !== 'tied' || typeof d.project !== 'string') return;
    const made = input('name').value.trim() || d.project;
    fromIdea = '';
    for (const f of FIELDS) if (f !== 'licence' && f !== 'folder' && f !== 'window_port' && f !== 'engine_port') input(f).value = '';
    touched.id = false;
    touched.identifier = false;
    tried = false;
    showErrors({});
    ideaPick.set('');
    stackPick.reset();
    refresh();
    setText(status, NB.madeElsewhere(made));
  });

  const kindList = qs<HTMLDataListElement>(el, '#new-kinds');
  const offerKinds = (): void => void kinds(ctx).then((found) => fillKinds(kindList, found));
  const offProjects = ctx.projects.watch(() => {
    void propose();
    offerKinds();
  });
  const offOpen = ctx.onOpen('new', (args) => {
    const brief = args.brief as Partial<Record<'idea' | 'name' | 'id' | 'kind' | 'summary', string>> | undefined;
    if (args.from === 'idea' && brief && typeof brief.idea === 'string') {
      fillFrom(brief as Partial<Record<'name' | 'id' | 'kind' | 'summary', string>> & { idea: string });
      ideaPick.set(brief.idea);
      setText(status, (onAndroid() ? NB.ideaPicked : NB.fromBrief)(input('name').value));
      input('folder').focus();
    } else {
      input('name').focus();
    }
    void propose();
    void loadLicences();
    stackPick.load();
    offerKinds();
  });
  const offEngine = ctx.engine.watch((s) => {
    if (s.state !== 'up') return;
    void loadLicences();
    stackPick.load();
  });
  const offSettings = ctx.settings.watch((st) => {
    preferred = st.values?.licence ?? '';
    startOn(preferred);
  });
  refresh();
  return () => {
    window.clearTimeout(judgeTimer);
    offSettings();
    offEngine();
    offOpen();
    offProjects();
    offTied();
    stackPick.stop();
    ideaPick.stop();
  };
}

export const pane: PaneDef = { id: 'new', title: 'New', icon: 'new', order: 10, mount };
