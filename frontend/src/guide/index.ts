import './guide.css';
import { errorText, esc, icon, patchList, qs, setAttr, setHtml, setText } from '../shell';
import type { AgentProgram, ShellContext } from '../shell';
import { CELLS, G, PROGRAMS } from './strings';
import type { CellKey } from './strings';
import { guide, handText, setAgent, signedIn, stageText, tick, watchGuide } from './store';
import type { Item, Next, Path, PromptBody, Stage } from './store';

export { handStage, handText, stageText, guide } from './store';
export { pathLead } from './path';

const GLYPH: Record<string, string> = { done: 'check', failed: 'error', stuck: 'warn', doing: 'play', todo: 'wait', blocked: 'stopped', none: 'idle', unknown: 'idle' };
const CELL_OF: Record<string, CellKey> = { idea: 'idea', made: 'made', specification: 'specification', item: 'items', build: 'items', review: 'items', accept: 'items', round: 'items', check: 'check', run: 'run', desktop: 'desktop', papers: 'papers', submit: 'submit' };

function itemRound(i: Item): number {
  return typeof i.round === 'number' && i.round >= 1 ? i.round : 1;
}

function currentRound(data: Path | null): number {
  if (!data) return 1;
  if (typeof data.brief?.round === 'number' && data.brief.round >= 1) return data.brief.round;
  const review = data.stages.find((s) => s.key === 'review');
  const said = review ? /(\d+)/.exec(review.title) : null;
  if (said) return Number(said[1]);
  const built = data.stages.filter((s) => s.key === 'item' && typeof s.number === 'number').map((s) => data.items[(s.number ?? 1) - 1]).filter(Boolean);
  return built.length ? Math.max(...built.map(itemRound)) : 1;
}

function tickable(data: Path | null): Item[] {
  const r = currentRound(data);
  return (data?.items ?? []).filter((i) => i.state !== 'proposed' && itemRound(i) <= r);
}

function roundItems(data: Path | null): Item[] {
  const r = currentRound(data);
  return tickable(data).filter((i) => itemRound(i) === r);
}

type Panel = 'none' | 'items' | 'read' | 'fault';
const SAID_MS = 6000;

export function guideHtml(): string {
  return `
    <section class="guide" aria-label="${esc(G.label)}" data-panel="none">
      <ol class="guide-rail">${CELLS.map((c) => `<li class="guide-cell" data-cell="${c}" data-state="none"><span class="guide-cell-glyph">${icon('idle')}</span><span class="guide-cell-label">${esc(G.cells[c])}</span></li>`).join('')}</ol>
      <div class="guide-line"><p class="guide-next" aria-live="polite">${esc(G.noProject)}</p><span class="guide-said" role="status"></span></div>
      <div class="guide-acts">
        <button class="btn guide-go" type="button" disabled><span class="guide-go-label">${esc(G.nothing)}</span></button>
        <button class="btn guide-also" type="button" data-off disabled><span class="guide-also-label">${esc(G.also.continue)}</span></button>
        <span class="guide-tools">
          <button class="btn ghost guide-read" type="button" title="${esc(G.readTitle)}" aria-expanded="false" disabled>${icon('docs')}<span>${esc(G.read)}</span></button>
          <button class="btn ghost guide-items-btn" type="button" title="${esc(G.itemsTitle)}" aria-expanded="false" disabled>${icon('review')}<span class="guide-items-label">${esc(G.itemsNone)}</span></button>
          <select class="input guide-agent" aria-label="${esc(G.agentLabel)}" title="${esc(G.agentLabel)}">${PROGRAMS.map((p) => `<option value="${p}">${esc(G.programs[p])}</option>`).join('')}</select>
        </span>
      </div>
      <div class="guide-panel" hidden>
        <div class="guide-pane guide-pane-items" hidden>
          <ol class="guide-items"></ol>
          <p class="muted guide-items-none" hidden>${esc(G.noItems)}</p>
        </div>
        <div class="guide-pane guide-pane-read" hidden>
          <p class="guide-warn" role="status"></p>
          <pre class="guide-text" tabindex="0" aria-label="${esc(G.textTitle)}"></pre>
          <div class="guide-foot">
            <button class="btn primary guide-send" type="button" disabled>${icon('send')}<span class="guide-send-label"></span></button>
            <button class="btn ghost guide-copy" type="button" disabled>${icon('copy')}<span>${esc(G.copy)}</span></button>
            <button class="btn ghost guide-close" type="button">${esc(G.close)}</button>
          </div>
        </div>
        <form class="guide-pane guide-pane-fault" hidden autocomplete="off">
          <p class="muted">${esc(G.fault.lead)}</p>
          <div class="guide-fields">
            <label class="field"><span>${esc(G.fault.did)}</span><textarea class="input guide-field" name="did" placeholder="${esc(G.fault.didHint)}" spellcheck="true"></textarea></label>
            <label class="field"><span>${esc(G.fault.saw)}</span><textarea class="input guide-field" name="saw" placeholder="${esc(G.fault.sawHint)}" spellcheck="true"></textarea></label>
            <label class="field"><span>${esc(G.fault.expected)}</span><textarea class="input guide-field" name="expected" placeholder="${esc(G.fault.expectedHint)}" spellcheck="true"></textarea></label>
          </div>
          <div class="guide-foot">
            <button class="btn primary guide-fault-send" type="submit" disabled>${icon('send')}<span class="guide-fault-label"></span></button>
            <button class="btn ghost guide-fault-read" type="button" disabled>${icon('docs')}<span>${esc(G.read)}</span></button>
            <button class="btn ghost guide-close" type="button">${esc(G.close)}</button>
            <span class="muted guide-need">${esc(G.fault.need)}</span>
          </div>
        </form>
      </div>
    </section>`;
}

function cellState(cell: CellKey, data: Path): { state: string; said: string; label: string } {
  const label = G.cells[cell];
  if (cell === 'items') {
    const items = roundItems(data);
    if (!data.brief) {
      const build = data.stages.find((s) => s.key === 'build');
      return { state: 'unknown', said: build?.said ?? '', label };
    }
    const r = currentRound(data);
    const done = items.filter((i) => i.state === 'done').length;
    const state = !items.length ? 'todo' : done === items.length ? 'done' : items.some((i) => i.state === 'stuck') ? 'stuck' : items.some((i) => i.state === 'doing') || done ? 'doing' : 'todo';
    const said = items.map((i) => `${i.number}. ${i.title} (${G.itemState[i.state] ?? i.state})`).join('; ');
    return { state, said: r > 1 ? `${G.roundOf(r)}: ${said}` : said, label: r > 1 ? G.roundCell(r, done, items.length) : G.itemsCell(done, items.length) };
  }
  const row: Stage | undefined = data.stages.find((s) => s.key === cell);
  return { state: row?.state ?? 'none', said: row?.said ?? '', label };
}

export function mountGuide(root: HTMLElement, ctx: ShellContext): () => void {
  const box = qs(root, '.guide');
  const goBtn = qs<HTMLButtonElement>(box, '.guide-go');
  const alsoBtn = qs<HTMLButtonElement>(box, '.guide-also');
  const readBtn = qs<HTMLButtonElement>(box, '.guide-read');
  const itemsBtn = qs<HTMLButtonElement>(box, '.guide-items-btn');
  const agentSel = qs<HTMLSelectElement>(box, '.guide-agent');
  const said = qs(box, '.guide-said');
  const panelBox = qs(box, '.guide-panel');
  const textEl = qs(box, '.guide-text');
  const sendBtn = qs<HTMLButtonElement>(box, '.guide-send');
  const copyBtn = qs<HTMLButtonElement>(box, '.guide-copy');
  const fault = qs<HTMLFormElement>(box, '.guide-pane-fault');
  const faultSend = qs<HTMLButtonElement>(box, '.guide-fault-send');
  const faultRead = qs<HTMLButtonElement>(box, '.guide-fault-read');
  const list = qs(box, '.guide-items');
  let panel: Panel = 'none';
  let reading: { body: PromptBody; text: string | null; token: number } | null = null;
  let readToken = 0;
  let busy = false;
  let signed: boolean | null = null;
  let asking = false;

  const name = (): string => G.programs[guide.agent];
  const next = (): Next | null => guide.data?.next ?? null;
  const field = (n: string): string => (fault.elements.namedItem(n) as HTMLTextAreaElement).value;

  let sayTimer = 0;
  function say(text: string): void {
    setText(said, text);
    setAttr(said, 'title', text || null);
    window.clearTimeout(sayTimer);
    if (text) sayTimer = window.setTimeout(() => say(''), SAID_MS);
  }

  function open(which: Panel): void {
    panel = which;
    setAttr(box, 'data-panel', which);
    if (panelBox.hidden !== (which === 'none')) panelBox.hidden = which === 'none';
    for (const p of ['items', 'read', 'fault'] as const) {
      const el = qs(box, `.guide-pane-${p}`);
      if (el.hidden !== (which !== p)) el.hidden = which !== p;
    }
    setAttr(readBtn, 'aria-expanded', which === 'read' ? 'true' : 'false');
    setAttr(itemsBtn, 'aria-expanded', which === 'items' ? 'true' : 'false');
  }

  function primaryLabel(n: Next | null, data: Path | null): string {
    if (!n || !data) return G.nothing;
    if (n.action === 'fault') return G.hand.fault;
    if (n.key === 'accept') return G.pane.accept;
    if (n.key === 'round') return G.startRound(currentRound(data) + 1);
    if (n.action === 'pane' || n.action === 'done') return G.pane[n.pane ?? ''] ?? G.pane.project;
    const a = name();
    switch (n.stage) {
      case 'review': return G.hand.review(currentRound(data), a);
      case 'kit_fixes': return G.hand.kit_fixes(a);
      case 'specification': return G.hand.specification(a);
      case 'build_item': {
        const item = data.items.find((i) => i.number === n.item);
        return item ? G.hand.build_item(item.title) : G.hand.build_part(a);
      }
      case 'check_failed': return G.hand.check_failed(a);
      case 'build_step_failed': return G.hand.build_step_failed(a);
      case 'papers': return G.hand.papers(a);
      case 'submit_blocked': return G.hand.submit_blocked(a);
      case 'continue': return G.hand.continue(a);
      default: return G.nothing;
    }
  }

  function alsoKey(n: Next | null): string | null {
    if (!n) return null;
    const fixes = guide.data?.kit_fixes;
    if (n.offer_brief) return fixes && fixes.count > 0 ? 'kit_fixes' : 'brief';
    if (n.also) return n.also;
    return fixes && fixes.count > 0 ? 'kit_fixes' : null;
  }

  function primaryBody(n: Next): PromptBody | null {
    if (n.action !== 'hand' || !n.stage) return null;
    return { stage: n.stage, item: n.item, step: n.step };
  }

  function paintRail(data: Path | null): void {
    const current = data ? CELL_OF[data.next.key] : undefined;
    for (const cell of CELLS) {
      const li = qs(box, `[data-cell="${cell}"]`);
      const got = data ? cellState(cell, data) : { state: 'none', said: '', label: G.cells[cell] };
      setAttr(li, 'data-state', got.state);
      setAttr(li, 'data-current', current === cell ? '' : null);
      setAttr(li, 'aria-current', current === cell ? 'step' : null);
      setHtml(qs(li, '.guide-cell-glyph'), icon(GLYPH[got.state] ?? 'idle'));
      setText(qs(li, '.guide-cell-label'), got.label);
      setAttr(li, 'title', G.cellTitle(G.cells[cell], G.states[got.state] ?? got.state, got.said));
    }
  }

  function paintItems(data: Path | null): void {
    const items = tickable(data);
    const none = qs(box, '.guide-items-none');
    const empty = !data?.brief;
    if (none.hidden !== !empty) none.hidden = !empty;
    patchList<Item>(list, items, {
      key: (i) => String(i.number),
      create: () => {
        const li = document.createElement('li');
        li.className = 'guide-item';
        li.innerHTML = `<label class="guide-item-label"><input type="checkbox" class="guide-tick"><span class="guide-item-n"></span><span class="guide-item-title"></span></label><span class="chip guide-item-state"></span>`;
        return li;
      },
      update: (li, i) => {
        const box2 = qs<HTMLInputElement>(li, '.guide-tick');
        if (box2.checked !== (i.state === 'done')) box2.checked = i.state === 'done';
        box2.disabled = busy;
        setAttr(box2, 'aria-label', G.tick(i.number, i.title));
        setAttr(box2, 'data-item', String(i.number));
        setText(qs(li, '.guide-item-n'), `${i.number}.`);
        setText(qs(li, '.guide-item-title'), i.title);
        setAttr(qs(li, '.guide-item-title'), 'title', i.detail || i.title);
        const chip = qs(li, '.guide-item-state');
        setText(chip, G.itemState[i.state] ?? i.state);
        setAttr(chip, 'data-tone', i.state === 'done' ? 'up' : i.state === 'stuck' ? 'down' : i.state === 'doing' ? 'wait' : null);
      },
    });
    const mine = roundItems(data);
    const done = mine.filter((i) => i.state === 'done').length;
    setText(qs(box, '.guide-items-label'), data?.brief ? G.items(done, mine.length) : G.itemsNone);
  }

  function paint(): void {
    const data = guide.id ? guide.data : null;
    const n = data?.next ?? null;
    paintRail(data);
    let sentence = G.noProject;
    if (guide.id && guide.missing) sentence = G.missing;
    else if (guide.id && guide.error && !data) sentence = G.failed(guide.error);
    else if (guide.id && !data) sentence = G.loading;
    else if (n) sentence = n.sentence;
    setText(qs(box, '.guide-next'), sentence);
    setAttr(qs(box, '.guide-next'), 'title', sentence);
    const label = primaryLabel(n, data);
    setText(qs(box, '.guide-go-label'), label);
    setAttr(goBtn, 'title', label);
    goBtn.disabled = !n || busy;
    const also = alsoKey(n);
    setAttr(alsoBtn, 'data-off', also ? null : '');
    alsoBtn.disabled = !also || busy;
    const fixes = also === 'kit_fixes' ? data?.kit_fixes ?? null : null;
    setText(qs(box, '.guide-also-label'), fixes ? G.fixes(fixes.count) : also ? G.also[also] ?? also : G.also.continue);
    setAttr(alsoBtn, 'title', fixes ? G.fixesTitle(fixes.sentence, name()) : null);
    readBtn.disabled = !n || n.action === 'pane' || n.action === 'done' || busy;
    itemsBtn.disabled = !data;
    if (agentSel.value !== guide.agent) agentSel.value = guide.agent;
    setText(qs(box, '.guide-send-label'), G.send(name()));
    setText(qs(box, '.guide-fault-label'), G.send(name()));
    sendBtn.disabled = busy || !reading || reading.text === null;
    copyBtn.disabled = !reading || reading.text === null;
    setText(qs(box, '.guide-warn'), signed === false ? G.notSigned(name()) : '');
    const ready = field('did').trim() !== '' && field('saw').trim() !== '';
    faultSend.disabled = busy || !ready || !guide.id;
    faultRead.disabled = !ready || !guide.id;
    paintItems(data);
  }

  async function readSigned(): Promise<void> {
    const asked = guide.agent;
    asking = true;
    const got = await signedIn(asked).finally(() => {
      asking = false;
    });
    if (asked !== guide.agent) return;
    signed = got;
    paint();
  }

  async function read(body: PromptBody): Promise<void> {
    const id = guide.id;
    if (!id) return;
    void readSigned();
    const mine = ++readToken;
    reading = { body, text: null, token: mine };
    open('read');
    setText(textEl, G.textLoading);
    paint();
    try {
      const text = await stageText(ctx, id, body);
      if (mine !== readToken || !reading) return;
      reading.text = text;
      setText(textEl, text);
    } catch (err) {
      if (mine !== readToken) return;
      setText(textEl, G.textFailed(errorText(err)));
    }
    paint();
  }

  async function send(text: string): Promise<void> {
    const a = name();
    busy = true;
    paint();
    try {
      const ok = await handText(ctx, text, guide.agent);
      say(ok ? G.sent(a) : G.notSent(a));
    } finally {
      busy = false;
      paint();
    }
  }

  async function hand(body: PromptBody): Promise<void> {
    const id = guide.id;
    if (!id) return;
    busy = true;
    paint();
    let text = '';
    try {
      text = await stageText(ctx, id, body);
    } catch (err) {
      say(G.textFailed(errorText(err)));
      busy = false;
      paint();
      return;
    }
    busy = false;
    await send(text);
  }

  function faultBody(): PromptBody {
    const n = next();
    return { stage: 'fault', item: n?.key === 'item' ? n.item : null, did: field('did'), saw: field('saw'), expected: field('expected') };
  }

  goBtn.addEventListener('click', () => {
    const n = next();
    if (!n) return;
    if (n.action === 'fault') {
      open(panel === 'fault' ? 'none' : 'fault');
      if (panel === 'fault') (fault.elements.namedItem('did') as HTMLTextAreaElement).focus();
      paint();
      return;
    }
    const idea = guide.data?.brief?.idea;
    if ((n.key === 'accept' || n.key === 'round') && idea) {
      ctx.openPane(ctx.hasPane('brief') ? 'brief' : 'idea', { from: 'guide', idea, show: n.key === 'accept' ? 'proposed' : 'round' });
      return;
    }
    if (n.action === 'pane' || n.action === 'done') {
      if (n.pane) ctx.openPane(n.pane);
      return;
    }
    const body = primaryBody(n);
    if (body && signed === false) void read(body);
    else if (body) void hand(body);
  });

  alsoBtn.addEventListener('click', () => {
    const n = next();
    const also = alsoKey(n);
    if (!n || !also) return;
    if (also === 'brief') ctx.openPane(ctx.hasPane('brief') ? 'brief' : 'idea');
    else if (also === 'open_build') ctx.openPane('build');
    else if (also === 'open_check') ctx.openPane('check');
    else if (signed === false) void read({ stage: also, item: also === 'build_item' ? n.item : null });
    else void hand({ stage: also, item: also === 'build_item' ? n.item : null });
  });

  readBtn.addEventListener('click', () => {
    const n = next();
    if (!n) return;
    if (panel === 'read') {
      open('none');
      paint();
      return;
    }
    if (n.action === 'fault') {
      open('fault');
      paint();
      return;
    }
    const body = primaryBody(n);
    if (body) void read(body);
  });

  itemsBtn.addEventListener('click', () => {
    open(panel === 'items' ? 'none' : 'items');
    paint();
  });

  agentSel.addEventListener('change', () => {
    setAgent(agentSel.value as AgentProgram);
    void readSigned();
  });

  sendBtn.addEventListener('click', () => {
    if (reading?.text) void send(reading.text);
  });

  copyBtn.addEventListener('click', () => {
    const text = reading?.text;
    if (!text) return;
    void navigator.clipboard.writeText(text).then(
      () => say(G.copied),
      () => {
        const range = document.createRange();
        range.selectNodeContents(textEl);
        const sel = window.getSelection();
        sel?.removeAllRanges();
        sel?.addRange(range);
        say(G.copySelected);
      },
    );
  });

  for (const b of box.querySelectorAll<HTMLButtonElement>('.guide-close')) b.addEventListener('click', () => {
    open('none');
    paint();
  });

  fault.addEventListener('input', () => paint());
  fault.addEventListener('submit', (e) => {
    e.preventDefault();
    if (signed === false) void read(faultBody());
    else void hand(faultBody());
  });
  faultRead.addEventListener('click', () => void read(faultBody()));

  list.addEventListener('change', (e) => {
    const input = e.target as HTMLInputElement;
    const n = Number(input.dataset.item);
    const id = guide.id;
    if (!id || !n) return;
    const want = input.checked ? 'done' : 'todo';
    busy = true;
    paint();
    void tick(ctx, id, n, want)
      .catch((err) => {
        input.checked = !input.checked;
        say(G.tickFailed(errorText(err)));
      })
      .finally(() => {
        busy = false;
        paint();
      });
  });

  let shownId = guide.id;
  const off = watchGuide(ctx, () => {
    if (guide.id !== shownId) {
      shownId = guide.id;
      reading = null;
      fault.reset();
      say('');
      open('none');
    }
    if (signed === null && !asking) void readSigned();
    paint();
  });
  paint();
  void readSigned();
  return () => {
    off();
  };
}
