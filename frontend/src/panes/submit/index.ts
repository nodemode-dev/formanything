import './submit.css';
import { ago, errorField, errorText, esc, icon, qs, S, setAttr, setHtml, setText } from '../../shell';
import type { Columns, PaneDef, Project, ShellContext } from '../../shell';
import { fixLabel, itemsHtml, paintItem, pickGlyph, pickTone } from './items';
import { U } from './strings';
import { checksHtml, outcome, paintCheck, sentences } from './checks';
import type { Sentence } from './checks';
import { commandsHtml, copyText, paintCommand } from './commands';
import { AFTER_TABS, CHECK_NUMBERS, FILE_NAMES, FILE_TABS, ITEM_KEYS } from './types';
import type { CheckResult, StatusItem, SubmitCommands, SubmitFiles, SubmitStatus } from './types';
import { guide, handStage } from '../../guide';
import { watchGuide } from '../../guide/store';
import { G } from '../../guide/strings';

const PAPERS = new Set(['version', 'entry', 'products_row', 'notice', 'instead_of', 'clean_room', 'provenance', 'licence', 'names', 'readme', 'screenshot', 'changelog']);
const PERSONS = new Set(['repository', 'pushed', 'credit', 'registry']);

const T = () => S.submit;
const READ_WAIT_MS = 120000;
const CHECK_WAIT_MS = 960000;
const COPIED_MS = 1600;
const CREDIT = ['author', 'contact', 'login'] as const;
const PLACES = ['repository', 'origin'] as const;

function render(el: HTMLElement, ctx: ShellContext): Columns {
  const t = T();
  el.classList.add('sb');
  const cols = ctx.workspace.columns(el, {
    key: 'submit',
    left: { tabs: [{ id: 'items', title: U.itemsTab, count: true }] },
    centre: { tabs: [{ id: 'item', title: U.itemTab }, { id: 'where', title: U.whereTab }, { id: 'checks', title: U.checksTab }, { id: 'after', title: U.afterTab }] },
    right: { tabs: [{ id: 'files', title: U.filesTab }, { id: 'commands', title: U.commandsTab }] },
  });
  cols.left!.acts.innerHTML = `<button class="btn sm ghost sub-reread" type="button" title="${esc(t.reread)}" disabled>${icon('review')}<span>${esc(t.reread)}</span></button>`;
  cols.left!.body('items').innerHTML = `
    <section class="sub-needs" aria-labelledby="sub-needs">
      <div class="ws-group"><span id="sub-needs">${esc(t.needs)}</span><span class="chip sub-ready">${esc(t.states.wait)}</span></div>
      <ol class="sub-items">${itemsHtml()}</ol>
    </section>`;
  cols.centre.acts.innerHTML = `
    <button class="btn sm sub-prepare" type="button" title="${esc(t.prepare)}" disabled>${icon('file')}<span class="sub-prepare-label">${esc(t.prepare)}</span></button>
    <button class="btn sm primary sub-check-run" type="button" title="${esc(t.check)}" disabled>${icon('shield')}<span class="sub-check-label">${esc(t.check)}</span></button>`;
  cols.centre.body('item').innerHTML = `
    <div class="sub-centre">
      <p class="sr-only sub-lead">${esc(t.noProject)}</p>
      <p class="note sub-note" data-tone="wait"><span class="note-glyph">${icon('wait')}</span><span class="note-text">${esc(t.idleNote)}</span></p>
      <div class="sub-pick" data-state="idle">
        <div class="sub-pick-head"><span class="sub-pick-glyph">${icon('idle')}</span><h2 class="sub-pick-title">${esc(U.pickNone)}</h2><span class="chip sub-pick-state">&nbsp;</span></div>
        <dl class="ws-kv sub-pick-kv"><dt>${esc(U.value)}</dt><dd class="sub-pick-value mono">&nbsp;</dd><dt>${esc(U.detail)}</dt><dd class="sub-pick-detail">&nbsp;</dd></dl>
      </div>
      <div class="sub-focus">
        <p class="sub-focus-text">${esc(t.focusIdle)}</p>
        <div class="sub-focus-acts">
          <button class="btn sub-fix" type="button" disabled>${icon('arrow')}<span class="sub-fix-label">${esc(t.fixNone)}</span></button>
          <button class="btn ghost sub-hand" type="button" disabled>${icon('send')}<span class="sub-hand-label">${esc(G.hand.submit_blocked(G.programs[guide.agent]))}</span></button>
        </div>
      </div>
    </div>`;
  cols.centre.body('where').innerHTML = `
    <div class="sub-centre">
      <section class="sub-where" aria-labelledby="sub-where">
        <div class="sub-sec-head"><h2 id="sub-where">${esc(t.registryTitle)}</h2><span class="chip sub-where-chip">${esc(t.noClone)}</span></div>
        <p class="sub-where-text">${esc(t.registryText)}</p>
        <div class="field">
          <label for="sub-registry">${esc(t.registryLabel)}</label>
          <div class="field-line">
            <input id="sub-registry" class="input mono sub-registry" type="text" spellcheck="false" autocomplete="off" placeholder="${esc(t.registryPlaceholder)}">
            <button class="btn sub-use" type="button" disabled>${esc(t.use)}</button>
            <button class="btn ghost sub-clear" type="button" disabled>${esc(t.clear)}</button>
          </div>
          <div class="field-error sub-registry-error" aria-live="polite"></div>
        </div>
        <div class="sub-credit">
          ${CREDIT.map((k) => `<div class="field"><label for="sub-${k}">${esc(t.credit[k])}</label><input id="sub-${k}" class="input sub-credit-input" data-credit="${k}" type="text" spellcheck="false" autocomplete="off"><div class="field-hint sub-credit-source" data-source="${k}"></div></div>`).join('')}
        </div>
        <div class="sub-credit">
          ${PLACES.map((k) => `<div class="field"><label for="sub-${k}">${esc(t.credit[k])}</label><input id="sub-${k}" class="input mono sub-credit-input" data-place="${k}" type="text" spellcheck="false" autocomplete="off" placeholder="${esc(t.repositoryPlaceholder)}"><div class="field-hint sub-credit-source" data-source="${k}"></div></div>`).join('')}
          <div class="field"><label for="sub-fork">${esc(t.credit.fork)}</label><input id="sub-fork" class="input mono sub-fork" type="text" readonly><div class="field-hint sub-credit-source" data-source="fork"></div></div>
        </div>
        <div class="btn-row"><button class="btn sub-save" type="button" disabled>${esc(t.saveCredit)}</button></div>
        <dl class="ws-kv sub-kv">
          <dt>${esc(t.rows.target)}</dt><dd data-row="target" data-empty>${esc(S.common.none)}</dd>
          <dt>${esc(t.rows.prepared)}</dt><dd data-row="prepared" data-empty>${esc(S.common.none)}</dd>
          <dt>${esc(t.rows.missing)}</dt><dd data-row="missing" data-empty>${esc(S.common.none)}</dd>
          <dt>${esc(t.rows.checker)}</dt><dd data-row="checker" data-empty>${esc(S.common.none)}</dd>
        </dl>
      </section>
    </div>`;
  cols.centre.body('checks').innerHTML = `
    <div class="sub-centre">
      <section class="sub-checks" aria-labelledby="sub-checks">
        <div class="sub-sec-head"><h2 id="sub-checks">${esc(t.checksTitle)}</h2><span class="chip sub-checks-chip">${esc(t.checkStatus.idle)}</span></div>
        <ol class="sub-check-rows">${checksHtml()}</ol>
        <ul class="sub-sentences" aria-label="${esc(t.sentencesLabel)}"></ul>
      </section>
    </div>`;
  cols.centre.body('after').innerHTML = `
    <div class="sub-centre sub-fill">
      <section class="sub-after" aria-labelledby="sub-after">
        <div class="sub-sec-head"><h2 id="sub-after">${esc(t.afterTitle)}</h2><span class="chip sub-after-chip">${esc(t.afterChip.idle)}</span></div>
        <p class="sub-after-said">${esc(t.afterLead)}</p>
        <div class="sub-tab-row sub-after-tabs" role="tablist">${AFTER_TABS.map((n, i) => `<button class="sub-tab" type="button" role="tab" data-after="${n}" aria-selected="${i === 0}">${esc(t.afterTabs[n])}</button>`).join('')}</div>
        <pre class="sub-preview" tabindex="0"><code class="sub-after-code">${esc(t.afterNone)}</code></pre>
      </section>
    </div>`;
  cols.right!.body('files').innerHTML = `
    <section class="sub-files" aria-labelledby="sub-files">
      <div class="ws-group"><span id="sub-files">${esc(t.filesTitle)}</span></div>
      <p class="sub-files-where mono"></p>
      <div class="sub-tab-row sub-tabs" role="tablist">${FILE_TABS.map((n, i) => `<button class="sub-tab" type="button" role="tab" data-file="${n}" aria-selected="${i === 0}">${esc(n === 'body' ? t.bodyTab : n)}</button>`).join('')}</div>
      <pre class="sub-preview" tabindex="0"><code class="sub-preview-code">${esc(t.notPrepared)}</code></pre>
    </section>`;
  cols.right!.body('commands').innerHTML = `
    <section class="sub-pr" aria-labelledby="sub-pr">
      <div class="ws-group"><span id="sub-pr">${esc(t.prTitle)}</span><span class="chip sub-gh">${esc(t.ghAbsent)}</span></div>
      <p class="note sub-never" data-tone="wait"><span class="note-glyph">${icon('warn')}</span><span class="note-text">${esc(t.never)}</span></p>
      <ol class="sub-cmds">${commandsHtml()}</ol>
    </section>`;
  return cols;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const cols = render(el, ctx);
  const t = T();
  const $ = <E extends HTMLElement = HTMLElement>(sel: string) => qs<E>(el, sel);
  const prepareBtn = $<HTMLButtonElement>('.sub-prepare');
  const checkBtn = $<HTMLButtonElement>('.sub-check-run');
  const rereadBtn = $<HTMLButtonElement>('.sub-reread');
  const useBtn = $<HTMLButtonElement>('.sub-use');
  const clearBtn = $<HTMLButtonElement>('.sub-clear');
  const saveBtn = $<HTMLButtonElement>('.sub-save');
  const fixBtn = $<HTMLButtonElement>('.sub-fix');
  const handBtn = $<HTMLButtonElement>('.sub-hand');
  let handing = false;
  const registryInput = $<HTMLInputElement>('.sub-registry');
  const creditInputs = new Map(CREDIT.map((k) => [k, $<HTMLInputElement>(`[data-credit="${k}"]`)]));
  const placeInputs = new Map(PLACES.map((k) => [k, $<HTMLInputElement>(`[data-place="${k}"]`)]));
  const forkInput = $<HTMLInputElement>('.sub-fork');
  const itemRows = new Map(ITEM_KEYS.map((k) => [k as string, $(`.sub-item[data-key="${k}"]`)]));
  const checkRows = new Map(CHECK_NUMBERS.map((n) => [n as number, $(`.sub-check[data-number="${n}"]`)]));
  const cmdRows = Array.from(el.querySelectorAll<HTMLElement>('.sub-cmd'));
  const sentencesBox = $('.sub-sentences');
  const previewCode = $('.sub-preview-code');

  let shown: Project | null = null;
  let status: SubmitStatus | null = null;
  let files: SubmitFiles | null = null;
  let busy: '' | 'reading' | 'preparing' | 'checking' | 'saving' = '';
  let focusKey = '';
  let focusCheck = 0;
  let fileTab: string = FILE_NAMES[0];
  let afterTab: string = AFTER_TABS[0];
  let generation = 0;
  let typedRegistry = false;
  const typedCredit = new Set<string>();
  let failedField = '';
  let first = true;

  function note(tone: string, glyph: string, text: string): void {
    const box = $('.sub-note');
    setAttr(box, 'data-tone', tone);
    const g = qs(box, '.note-glyph');
    if (g.dataset.glyph !== glyph) {
      g.dataset.glyph = glyph;
      g.innerHTML = icon(glyph);
    }
    setText(qs(box, '.note-text'), text);
  }

  function row(key: string, value: string): void {
    const dd = $(`[data-row="${key}"]`);
    setText(dd, value || S.common.none);
    setAttr(dd, 'title', value || null);
    setAttr(dd, 'data-empty', value ? null : '');
  }

  function buttons(): void {
    const has = !!shown && shown.exists;
    paintHand();
    rereadBtn.disabled = !has || busy !== '';
    prepareBtn.disabled = !has || busy !== '' || !status;
    checkBtn.disabled = !has || busy !== '' || !status?.prepared;
    useBtn.disabled = !has || busy !== '' || !registryInput.value.trim();
    clearBtn.disabled = !has || busy !== '' || !status?.registry;
    saveBtn.disabled = !has || busy !== '' || !status;
    setText($('.sub-prepare-label'), busy === 'preparing' ? t.preparing : t.prepare);
    setText($('.sub-check-label'), busy === 'checking' ? t.checking : t.check);
  }

  function itemOf(key: string): StatusItem | null {
    return status?.items.find((i) => i.key === key) ?? null;
  }

  function paintFocus(): void {
    for (const [key, li] of itemRows) setAttr(qs(li, '.sub-item-main'), 'aria-pressed', key === focusKey ? 'true' : 'false');
    const it = focusKey ? itemOf(focusKey) : null;
    const said = it ? `${t.items[focusKey as keyof typeof t.items]}: ${it.detail}` : status ? t.focusPick : t.focusIdle;
    setText($('.sub-focus-text'), said);
    setAttr($('.sub-focus-text'), 'title', it ? said : null);
    setText($('.sub-fix-label'), fixLabel(it));
    fixBtn.disabled = !it || (!it.fix.pane && !it.fix.file);
    for (const [key, li] of itemRows) setAttr(li, 'aria-selected', key === focusKey ? 'true' : 'false');
    const pick = $('.sub-pick');
    const st = it?.state ?? (focusKey && shown ? 'wait' : 'idle');
    if (pick.dataset.state !== st) {
      pick.dataset.state = st;
      setHtml($('.sub-pick-glyph'), icon(pickGlyph(st)));
    }
    setText($('.sub-pick-title'), focusKey ? t.items[focusKey as keyof typeof t.items] : status ? U.pickOne : U.pickNone);
    const chip = $('.sub-pick-state');
    setText(chip, it ? (t.states[it.state as keyof typeof t.states] ?? it.state) : ' ');
    setAttr(chip, 'data-tone', it ? pickTone(it.state) : null);
    setText($('.sub-pick-value'), it?.value || ' ');
    setAttr($('.sub-pick-value'), 'title', it?.value || null);
    setText($('.sub-pick-detail'), it?.detail || ' ');
    cols.left?.count('items', status ? status.blocking.length : null);
    paintHand();
  }

  function handWhich(): 'papers' | 'submit_blocked' | null {
    const missing = (status?.items ?? []).filter((i) => i.state === 'missing').map((i) => i.key);
    if (missing.some((k) => PAPERS.has(k))) return 'papers';
    if (missing.some((k) => !PERSONS.has(k))) return 'submit_blocked';
    return null;
  }

  function paintHand(): void {
    const which = handWhich();
    const a = G.programs[guide.agent];
    const label = which === 'papers' ? G.hand.papers(a) : G.hand.submit_blocked(a);
    setText($('.sub-hand-label'), label);
    setAttr(handBtn, 'title', label);
    handBtn.disabled = !shown || !which || handing || busy !== '';
  }

  function paintStatus(): void {
    for (const key of ITEM_KEYS) paintItem(itemRows.get(key)!, itemOf(key), !!shown);
    const chip = $('.sub-ready');
    if (!status) {
      setText(chip, t.states.wait);
      setAttr(chip, 'data-tone', null);
    } else {
      setText(chip, status.ready ? t.allReady : t.notReady(status.blocking.length));
      setAttr(chip, 'data-tone', status.ready ? 'up' : 'down');
    }
    if (status && (!focusKey || !itemOf(focusKey))) focusKey = status.items.find((i) => i.state === 'missing')?.key ?? status.items.find((i) => i.state !== 'ready')?.key ?? '';
    paintFocus();
    const reg = status?.registry ?? null;
    const whereChip = $('.sub-where-chip');
    setText(whereChip, reg ? (reg.ok ? t.cloneChosen : t.cloneBroken) : t.noClone);
    setAttr(whereChip, 'data-tone', reg ? (reg.ok ? 'up' : 'down') : 'wait');
    if (!typedRegistry) registryInput.value = reg?.path ?? status?.registry_found ?? '';
    for (const k of CREDIT) {
      const c = status?.credit[k];
      if (!typedCredit.has(k)) creditInputs.get(k)!.value = c?.value ?? '';
      setText($(`[data-source="${k}"]`), c?.value ? (c.given ? t.given : t.from(c.source ?? '')) : t.creditNone);
    }
    for (const k of PLACES) {
      const c = status?.credit[k];
      if (!typedCredit.has(k)) placeInputs.get(k)!.value = c?.value ?? '';
      setText($(`[data-source="${k}"]`), c?.value ? (c.given ? t.given : t.from(c.source ?? '')) : t.creditNone);
    }
    const fork = status?.credit.fork;
    const forkSaid = fork?.value && fork.source ? fork.source[0].toUpperCase() + fork.source.slice(1) : t.forkNone;
    forkInput.value = fork?.value ?? '';
    setText($('[data-source="fork"]'), forkSaid);
    setAttr($('[data-source="fork"]'), 'title', forkSaid);
    row('target', status?.target ?? '');
    const p = status?.prepared ?? null;
    const stale = status?.stale?.prepared ?` · ${t.stalePrepared}` : '';
    row('prepared', p ? t.preparedAt(p.written.length, ago(p.at), (p.commit ?? '').slice(0, 7)) + stale : '');
    row('missing', p ? (p.missing.length ? p.missing.map((m) => m.what).join('; ') : p.extra.length ? t.extra(p.extra.join(', ')) : t.nothingMissing) : '');
    const family = reg?.ok ? Object.entries(reg.family).filter(([, v]) => v).map(([k]) => k) : [];
    row('checker', status ? (reg?.ok ? t.checkerRegistry(family.join(', ')) : t.checkerOwn) : '');
    paintChecks(status?.check ?? null);
    buttons();
  }

  function paintChecks(result: CheckResult | null): void {
    for (const n of CHECK_NUMBERS) paintCheck(checkRows.get(n)!, outcome(result, n));
    const chip = $('.sub-checks-chip');
    if (!result) {
      setText(chip, busy === 'checking' ? t.checking : t.checkStatus.idle);
      setAttr(chip, 'data-tone', null);
    } else {
      setText(chip, result.passed ? t.checksPassed : t.checksFailed(result.counts.FAIL, result.counts['NOT RUN']));
      setAttr(chip, 'data-tone', result.passed ? 'up' : 'down');
    }
    if (result && (!focusCheck || !outcome(result, focusCheck))) focusCheck = (result.checks.find((c) => c.status === 'FAIL') ?? result.checks.find((c) => c.status === 'NOT RUN') ?? result.checks[0])?.number ?? 0;
    paintSentences(result);
    paintAfter(result);
  }

  function paintAfter(result: CheckResult | null): void {
    const h = result?.handoff ?? null;
    const chip = $('.sub-after-chip');
    const state = !result ? 'idle' : !h ? 'none' : h.ok ? 'shown' : 'not';
    setText(chip, t.afterChip[state]);
    setAttr(chip, 'data-tone', state === 'shown' ? 'up' : state === 'not' ? 'down' : null);
    const accepted = h?.said.find((line) => line.startsWith("formcompiler's")) ?? '';
    const said = !result ? t.afterLead : !h ? t.afterOwn : h.problem ? t.afterProblem(h.problem) : t.afterShown(h.entry ?? '', accepted);
    setText($('.sub-after-said'), said);
    setAttr($('.sub-after-said'), 'title', said);
    for (const tab of Array.from(el.querySelectorAll<HTMLElement>('.sub-after-tabs .sub-tab'))) {
      setAttr(tab, 'aria-selected', tab.dataset.after === afterTab ? 'true' : 'false');
      tab.tabIndex = tab.dataset.after === afterTab ? 0 : -1;
    }
    setText($('.sub-after-code'), h?.files[afterTab] ?? (h ? t.afterNoFile : t.afterNone));
  }

  function paintSentences(result: CheckResult | null): void {
    for (const [n, li] of checkRows) setAttr(qs(li, '.sub-check-main'), 'aria-pressed', n === focusCheck && result ? 'true' : 'false');
    const lines = result ? sentences(outcome(result, focusCheck)) : [];
    const when = result ? `${t.checkedBy(result.by === 'registry' ? result.checker : t.ownChecks)} · ${ago(result.checked_at)} · ${(result.commit ?? '').slice(0, 7)}` : '';
    const dirty = status?.items.find((i) => i.key === 'clean' && i.state === 'missing');
    const before = dirty && (!result || outcome(result, 2)?.status !== 'FAIL') ? [t.checkDirty(dirty.detail)] : [];
    const head = result ? [...before, status?.stale?.check ?`${when} · ${t.staleCheck}` : when, ...result.notes] : before.length ? before : [t.checkIdle];
    const all: Sentence[] = [...head.map((text): Sentence => ({ text, kind: 'head', file: '', line: 0 })), ...lines];
    const have = Array.from(sentencesBox.children) as HTMLElement[];
    for (let i = 0; i < Math.max(all.length, have.length); i++) {
      const item = all[i];
      let li = have[i];
      if (!item) {
        li?.remove();
        continue;
      }
      if (!li) {
        li = document.createElement('li');
        li.className = 'sub-sentence';
        li.innerHTML = '<button class="sub-sentence-open" type="button" tabindex="-1"></button>';
        sentencesBox.append(li);
      }
      if (li.dataset.kind !== item.kind) li.dataset.kind = item.kind;
      const btn = qs<HTMLButtonElement>(li, '.sub-sentence-open');
      setText(btn, item.text);
      setAttr(btn, 'data-file', item.file || null);
      setAttr(btn, 'data-line', item.file ? String(item.line) : null);
      setAttr(btn, 'title', item.file ? t.openAt(item.file, item.line) : null);
      btn.tabIndex = item.file ? 0 : -1;
    }
  }

  function paintFiles(): void {
    for (const tab of Array.from(el.querySelectorAll<HTMLElement>('.sub-tab[data-file]'))) {
      setAttr(tab, 'aria-selected', tab.dataset.file === fileTab ? 'true' : 'false');
      tab.tabIndex = tab.dataset.file === fileTab ? 0 : -1;
    }
    const body = fileTab === 'body';
    const text = body ? files?.body : files?.files[fileTab];
    setText(previewCode, text ?? (files?.prepared ? (body ? t.bodyNone : t.fileMissing(fileTab)) : t.notPrepared));
    const where = body ? files?.body_file ?? '' : files?.prepared?.folder ?? '';
    setText($('.sub-files-where'), where);
    setAttr($('.sub-files-where'), 'title', where || null);
  }

  function paintCommands(cmds: SubmitCommands | null): void {
    cmdRows.forEach((li, i) => paintCommand(li, cmds?.commands[i]));
    const chip = $('.sub-gh');
    setText(chip, cmds ? (cmds.gh ? t.ghPresent : t.ghAbsent) : t.ghAbsent);
    setAttr(chip, 'data-tone', cmds?.gh ? 'accent' : null);
  }

  const base = () => `/api/projects/${encodeURIComponent(shown!.id)}/submit`;

  async function readAll(): Promise<void> {
    if (!shown || !shown.exists) return;
    const mine = ++generation;
    busy = busy || 'reading';
    buttons();
    note('wait', 'wait', t.reading);
    try {
      const [s, f, c] = await Promise.all([
        ctx.engine.get<SubmitStatus>(base(), READ_WAIT_MS),
        ctx.engine.get<SubmitFiles>(`${base()}/files`, READ_WAIT_MS),
        ctx.engine.get<SubmitCommands>(`${base()}/commands`, READ_WAIT_MS),
      ]);
      if (mine !== generation) return;
      status = s;
      files = f;
      paintStatus();
      paintFiles();
      paintCommands(c);
      note(s.ready ? 'up' : 'down', s.ready ? 'check' : 'error', s.ready ? t.readyNote : t.blockedNote(s.blocking.map((k) => t.items[k as keyof typeof t.items] ?? k)));
    } catch (err) {
      if (mine === generation) note('down', 'error', errorText(err));
    } finally {
      if (mine === generation && busy === 'reading') busy = '';
      buttons();
    }
  }

  async function act(kind: 'preparing' | 'checking' | 'saving', run: () => Promise<unknown>, done: (out: unknown) => [string, boolean]): Promise<string> {
    if (!shown || busy) return '';
    busy = kind;
    buttons();
    if (kind === 'checking') paintChecks(null);
    note('wait', 'wait', kind === 'preparing' ? t.preparingNote : kind === 'checking' ? t.checkingNote : t.saving);
    let said = '';
    let good = true;
    let failed = false;
    failedField = '';
    try {
      [said, good] = done(await run());
    } catch (err) {
      failed = true;
      good = false;
      said = errorText(err);
      failedField = errorField(err);
    }
    busy = '';
    await readAll();
    note(good ? 'up' : 'down', good ? 'check' : 'error', said);
    return failed ? said : '';
  }

  function show(p: Project | null): void {
    const changed = first || (p?.id ?? '') !== (shown?.id ?? '');
    first = false;
    shown = p;
    setText($('.sub-lead'), p ? t.lead(p.name) : t.noProject);
    if (!changed) return buttons();
    status = null;
    files = null;
    focusKey = '';
    focusCheck = 0;
    typedRegistry = false;
    typedCredit.clear();
    generation++;
    busy = '';
    paintStatus();
    paintFiles();
    paintCommands(null);
    note('wait', 'wait', p ? t.reading : t.idleNote);
    if (p) void readAll();
  }

  prepareBtn.addEventListener('click', () =>
    void act('preparing', () => ctx.engine.post(`${base()}/prepare`, {}, READ_WAIT_MS), (out) => {
      const r = out as { written: string[]; missing: unknown[]; folder: string };
      return r.missing.length ? [t.preparedGaps(r.written.length, r.missing.length, r.folder), false] : [t.preparedAll(r.written.length, r.folder), true];
    }),
  );
  checkBtn.addEventListener('click', () =>
    void act('checking', () => ctx.engine.post(`${base()}/check`, {}, CHECK_WAIT_MS), (out) => {
      const r = out as CheckResult;
      return r.passed ? [t.checksPassedNote, true] : [t.checksFailedNote(r.counts.FAIL, r.counts['NOT RUN']), false];
    }),
  );
  rereadBtn.addEventListener('click', () => void readAll());
  const choose = (body: Record<string, string>) =>
    act('saving', () => ctx.engine.post(`${base()}/choose`, body, READ_WAIT_MS), () => [t.saved, true]);
  useBtn.addEventListener('click', () => {
    typedRegistry = false;
    setText($('.sub-registry-error'), '');
    void choose({ registry: registryInput.value.trim() }).then((problem) => setText($('.sub-registry-error'), problem));
  });
  clearBtn.addEventListener('click', () => {
    typedRegistry = false;
    void choose({ registry: '' });
  });
  saveBtn.addEventListener('click', () => {
    const body: Record<string, string> = {};
    for (const [k, input] of creditInputs) if (typedCredit.has(k) || (status?.credit[k]?.confirm && input.value.trim())) body[k] = input.value.trim();
    for (const [k, input] of placeInputs) {
      if (!typedCredit.has(k)) continue;
      const was = status?.credit[k];
      const typed = input.value.trim();
      body[k] = typed && (was?.given || typed !== (was?.value ?? '')) ? typed : '';
    }
    void choose(body).then((problem) => {
      if (!problem) {
        typedCredit.clear();
        paintStatus();
      }
      for (const [k, input] of [...creditInputs, ...placeInputs] as [string, HTMLInputElement][]) {
        const bad = !!problem && k === failedField;
        setAttr(input, 'aria-invalid', bad ? 'true' : null);
        setAttr($(`[data-source="${k}"]`), 'title', bad ? problem : null);
        if (bad) setText($(`[data-source="${k}"]`), problem);
      }
    });
  });
  registryInput.addEventListener('input', () => {
    typedRegistry = true;
    buttons();
  });
  registryInput.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter' && !useBtn.disabled) useBtn.click();
  });
  for (const [k, input] of [...creditInputs, ...placeInputs] as [string, HTMLInputElement][]) {
    input.addEventListener('input', () => {
      typedCredit.add(k);
      setAttr(input, 'aria-invalid', null);
    });
  }

  $('.sub-items').addEventListener('click', (ev) => {
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.sub-item');
    if (!li?.dataset.key) return;
    focusKey = li.dataset.key;
    if (cols.centre.selected() !== 'item') cols.centre.select('item');
    paintFocus();
  });
  $('.sub-items').addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
    const at = (ITEM_KEYS as readonly string[]).indexOf(focusKey);
    const next = ITEM_KEYS[Math.min(ITEM_KEYS.length - 1, Math.max(0, at + (ev.key === 'ArrowDown' ? 1 : -1)))];
    const btn = itemRows.get(next)?.querySelector<HTMLButtonElement>('.sub-item-main');
    if (!btn) return;
    ev.preventDefault();
    btn.focus();
    btn.click();
  });
  fixBtn.addEventListener('click', () => {
    const it = itemOf(focusKey);
    if (!it) return;
    const { pane, file, line } = it.fix;
    if (file && (pane === 'project' || !pane)) ctx.openPane('project', { path: file, line: line ?? 0 });
    else if (pane) ctx.openPane(pane, file ? { path: file, line: line ?? 0 } : undefined);
  });
  $('.sub-check-rows').addEventListener('click', (ev) => {
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.sub-check');
    if (!li) return;
    focusCheck = Number(li.dataset.number) || 0;
    paintSentences(status?.check ?? null);
  });
  $('.sub-tabs').addEventListener('keydown', (ev) => {
    const step = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
    if (!step) return;
    ev.preventDefault();
    const at = FILE_TABS.indexOf(fileTab as (typeof FILE_TABS)[number]);
    fileTab = FILE_TABS[(at + step + FILE_TABS.length) % FILE_TABS.length];
    paintFiles();
    el.querySelector<HTMLElement>(`.sub-tab[data-file="${fileTab}"]`)?.focus();
  });
  sentencesBox.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLElement>('.sub-sentence-open');
    const file = btn?.dataset.file;
    if (file) ctx.openPane('project', { path: file, line: Number(btn.dataset.line) || 0 });
  });
  $('.sub-after-tabs').addEventListener('click', (ev) => {
    const tab = (ev.target as HTMLElement).closest<HTMLElement>('.sub-tab');
    if (!tab?.dataset.after) return;
    afterTab = tab.dataset.after;
    paintAfter(status?.check ?? null);
  });
  $('.sub-after-tabs').addEventListener('keydown', (ev) => {
    const step = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
    if (!step) return;
    ev.preventDefault();
    const at = AFTER_TABS.indexOf(afterTab as (typeof AFTER_TABS)[number]);
    afterTab = AFTER_TABS[(at + step + AFTER_TABS.length) % AFTER_TABS.length];
    paintAfter(status?.check ?? null);
    el.querySelector<HTMLElement>(`.sub-after-tabs .sub-tab[data-after="${afterTab}"]`)?.focus();
  });
  $('.sub-tabs').addEventListener('click', (ev) => {
    const tab = (ev.target as HTMLElement).closest<HTMLElement>('.sub-tab');
    if (!tab?.dataset.file) return;
    fileTab = tab.dataset.file;
    paintFiles();
  });
  $('.sub-cmds').addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('.sub-copy');
    const li = btn?.closest<HTMLElement>('.sub-cmd');
    if (!btn || !li || btn.disabled) return;
    const text = btn.dataset.what === 'gh' ? li.dataset.gh : li.dataset.command;
    if (!text) return;
    const label = qs(btn, '.sub-copy-label');
    void copyText(text).then((ok) => {
      setText(label, ok ? t.copied : t.copyFailed);
      window.setTimeout(() => setText(label, btn.dataset.what === 'gh' ? t.copyGh : t.copy), COPIED_MS);
    });
  });

  const offProjects = ctx.projects.watch((s) => show(s.list.find((p) => p.id === s.currentId) ?? null));
  const offLive = ctx.live.on('submit', (event) => {
    const data = event.data as { id?: string } | null;
    if (shown && data?.id === shown.id && !busy) void readAll();
  });
  const offChecked = ctx.live.on('project.checked', (event) => {
    const data = event.data as { id?: string } | null;
    if (shown && data?.id === shown.id && !busy) void readAll();
  });
  const offOpened = ctx.live.on(ctx.live.opened, () => {
    if (shown && !busy) void readAll();
  });
  const offOpen = ctx.onOpen('submit', () => {
    if (shown && !busy) void readAll();
  });

  handBtn.addEventListener('click', () => {
    const which = handWhich();
    if (!shown || !which) return;
    handing = true;
    paintHand();
    void handStage(ctx, shown.id, { stage: which })
      .catch((err) => note('down', 'error', errorText(err)))
      .finally(() => {
        handing = false;
        paintHand();
      });
  });
  const offAgent = watchGuide(ctx, paintHand);
  return () => {
    offProjects();
    offLive();
    offChecked();
    offOpened();
    offOpen();
    offAgent();
  };
}

export const pane: PaneDef = { id: 'submit', title: 'Submit', icon: 'send', order: 60, group: 'steps', place: 'step', mount };
