import './new.css';
import { chooseFolder, errorField, errorText, esc, icon, inDesktop, qs, setAttr, setText, S } from '../../shell';
import type { NewProject, PaneDef, ShellContext } from '../../shell';
import { FIELDS, identifierFrom, idFrom, problems } from './rules';
import type { FieldName } from './rules';

const N = S.new;

interface FieldView {
  label: string;
  hint: string;
  wide?: boolean;
  mono?: boolean;
  placeholder?: string;
  max?: number;
  numeric?: boolean;
  readonly?: string;
  choose?: boolean;
}

function views(desktop: boolean): Record<FieldName, FieldView> {
  return {
    name: { label: N.name, hint: N.nameHint, max: 64 },
    id: { label: N.id, hint: N.idHint, mono: true, max: 32 },
    folder: { label: N.folder, hint: desktop ? N.folderHintDesktop : N.folderHintBrowser, wide: true, mono: true, choose: desktop },
    identifier: { label: N.identifier, hint: N.identifierHint, mono: true, max: 128 },
    kind: { label: N.kind, hint: N.kindHint, mono: true, max: 24 },
    summary: { label: N.summary, hint: N.summaryHint, wide: true, max: 160 },
    licence: { label: N.licence, hint: N.licenceHint, wide: true, readonly: N.licenceValue },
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
    v.placeholder ? `placeholder="${esc(v.placeholder)}"` : '',
    v.readonly ? `readonly value="${esc(v.readonly)}"` : '',
  ]
    .filter(Boolean)
    .join(' ');
  const input = `<input ${attrs} />`;
  const control = v.choose ? `<div class="field-line">${input}<button class="btn" type="button" data-act="choose">${icon('folder-open')}<span>${esc(N.choose)}</span></button></div>` : input;
  return `<div class="field${v.wide ? ' new-wide' : ''}" data-field="${name}">
    <label for="${id}">${esc(v.label)}</label>
    ${control}
    <div class="field-hint" id="${id}-hint">${esc(v.hint)}</div>
    <div class="field-error" id="${id}-error"></div>
  </div>`;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const desktop = inDesktop();
  const v = views(desktop);
  el.innerHTML = `
    <div class="pane-page new">
      <header class="pane-head">
        <span class="pane-head-icon">${icon('new')}</span>
        <div class="pane-head-text"><h1>${esc(N.title)}</h1><p class="muted">${esc(N.lead)}</p></div>
      </header>
      <form class="card new-form" novalidate>
        <div class="new-grid">${FIELDS.map((f) => fieldHtml(f, v[f])).join('')}</div>
        <div class="new-actions">
          <button class="btn primary lg new-create" type="submit">${icon('plus')}<span class="new-create-label">${esc(N.create)}</span></button>
          <span class="new-status" role="status"></span>
        </div>
      </form>
    </div>`;

  const form = qs<HTMLFormElement>(el, '.new-form');
  const input = (f: FieldName) => qs<HTMLInputElement>(el, `#new-${f}`);
  const create = qs<HTMLButtonElement>(el, '.new-create');
  const status = qs(el, '.new-status');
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
      setText(qs(el, `#new-${f}-error`), text);
      setAttr(input(f), 'aria-invalid', text ? 'true' : null);
    }
  }

  function derive(): void {
    if (!touched.id) input('id').value = idFrom(input('name').value);
    if (!touched.identifier) input('identifier').value = identifierFrom(input('id').value.trim());
  }

  function body(vals: Record<FieldName, string>): NewProject {
    const out: NewProject = { name: vals.name, id: vals.id, folder: vals.folder, licence: N.licenceValue };
    if (vals.identifier) out.identifier = vals.identifier;
    if (vals.kind) out.kind = vals.kind;
    if (vals.summary) out.summary = vals.summary;
    if (vals.window_port) out.window_port = Number(vals.window_port);
    if (vals.engine_port) out.engine_port = Number(vals.engine_port);
    return out;
  }

  function setBusy(on: boolean): void {
    busy = on;
    create.disabled = on;
    setText(qs(el, '.new-create-label'), on ? N.creating : N.create);
  }

  form.addEventListener('input', (ev) => {
    const name = (ev.target as HTMLInputElement).name as FieldName;
    if (name === 'id') touched.id = input('id').value.trim() !== '';
    if (name === 'identifier') touched.identifier = input('identifier').value.trim() !== '';
    derive();
    if (tried) showErrors(problems(values()));
    if (status.textContent) setText(status, '');
  });

  if (desktop) {
    qs(el, '[data-act="choose"]').addEventListener('click', async () => {
      const choice = await chooseFolder(N.folder);
      if (choice.kind === 'chosen') {
        input('folder').value = choice.path;
        if (tried) showErrors(problems(values()));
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

  async function propose(): Promise<void> {
    if (input('window_port').value.trim() || input('engine_port').value.trim()) return;
    try {
      const block = await ctx.engine.get<{ window: number; engine: number }>('/api/new/ports');
      if (input('window_port').value.trim() || input('engine_port').value.trim()) return;
      input('window_port').value = String(block.window);
      input('engine_port').value = String(block.engine);
    } catch {
      return;
    }
  }

  const offProjects = ctx.projects.watch(() => void propose());
  const offOpen = ctx.onOpen('new', () => {
    input('name').focus();
    void propose();
  });
  return () => {
    offOpen();
    offProjects();
  };
}

export const pane: PaneDef = { id: 'new', title: 'New', icon: 'new', order: 10, mount };
