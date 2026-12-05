import { esc, patchList, qs, setAttr, setText } from '../../shell';
import type { ShellContext } from '../../shell';
import { guide, handStage, watchGuide } from '../../guide/store';
import type { Item } from '../../guide/store';
import { G } from '../../guide/strings';

export const O = {
  files: 'Files',
  brief: 'Brief',
  project: 'Project',
  check: 'Check',
  refresh: 'Refresh the files',
  briefNone: 'This app has no brief yet. A brief lists what the app should do, item by item, and the guide hands each item to your agent.',
  briefNoProject: 'Open a project to see its brief.',
  briefIdea: (idea: string, state: string) => `Idea ${idea} · ${state}`,
  round: (n: number) => `Round ${n}`,
  proposed: 'Proposed',
  openBrief: 'Open Brief',
  fixesTitle: "The starter's fixes",
  fixesNone: 'This app has everything the starter brings, as far as the guide can see.',
  fixesNoProject: 'Open a project to see what the starter would add.',
  fixesHand: (a: string) => `Hand Them to ${a}`,
  handed: (a: string) => `Handed to ${a}.`,
  notHanded: (a: string) => `${a} did not take the text. Open the dock and try again.`,
};

interface Row {
  key: string;
  head?: string;
  item?: Item;
}

function rowsOf(items: Item[]): Row[] {
  const out: Row[] = [];
  const rounds = [...new Set(items.filter((i) => i.state !== 'proposed').map((i) => (typeof i.round === 'number' && i.round >= 1 ? i.round : 1)))].sort((a, b) => a - b);
  for (const r of rounds) {
    out.push({ key: `r${r}`, head: O.round(r) });
    for (const i of items) if (i.state !== 'proposed' && (typeof i.round === 'number' && i.round >= 1 ? i.round : 1) === r) out.push({ key: `i${i.number}`, item: i });
  }
  const proposed = items.filter((i) => i.state === 'proposed');
  if (proposed.length) {
    out.push({ key: 'proposed', head: O.proposed });
    for (const i of proposed) out.push({ key: `i${i.number}`, item: i });
  }
  return out;
}

export function briefHtml(): string {
  return `<div class="ov-brief">
    <div class="ov-brief-head"><span class="ov-brief-said"></span><button type="button" class="btn sm ov-brief-open">${esc(O.openBrief)}</button></div>
    <ul class="ws-rows ov-brief-rows" role="list"></ul>
    <p class="ws-empty ov-brief-none"></p>
  </div>`;
}

export function fixesHtml(): string {
  return `<section class="ov-fixes" aria-label="${esc(O.fixesTitle)}">
    <div class="ws-group">${esc(O.fixesTitle)}<em class="ov-fixes-count"></em></div>
    <p class="ov-fixes-said"></p>
    <div class="ov-fixes-acts"><button type="button" class="btn sm ov-fixes-hand" disabled></button><span class="ov-fixes-note" role="status"></span></div>
  </section>`;
}

export function mountOverviewParts(el: HTMLElement, ctx: ShellContext): () => void {
  const rows = qs(el, '.ov-brief-rows');
  const none = qs(el, '.ov-brief-none');
  const said = qs(el, '.ov-brief-said');
  const openBtn = qs<HTMLButtonElement>(el, '.ov-brief-open');
  const hand = qs<HTMLButtonElement>(el, '.ov-fixes-hand');
  const note = qs(el, '.ov-fixes-note');
  let busy = false;

  function paint(): void {
    const data = guide.id ? guide.data : null;
    const items = data?.items ?? [];
    patchList<Row>(rows, data?.brief ? rowsOf(items) : [], {
      key: (r) => r.key,
      create: (r) => {
        const li = document.createElement('li');
        li.className = r.head ? 'ws-group ov-brief-group' : 'ov-brief-item';
        li.innerHTML = r.head ? '' : '<span class="ov-brief-n"></span><span class="ov-brief-title"></span><span class="chip ov-brief-state"></span>';
        return li;
      },
      update: (li, r) => {
        if (r.head) {
          setText(li, r.head);
          return;
        }
        const i = r.item as Item;
        setText(qs(li, '.ov-brief-n'), `${i.number}.`);
        setText(qs(li, '.ov-brief-title'), i.title);
        setAttr(li, 'title', i.detail || i.title);
        const chip = qs(li, '.ov-brief-state');
        setText(chip, G.itemState[i.state] ?? i.state);
        setAttr(chip, 'data-tone', i.state === 'done' ? 'up' : i.state === 'stuck' ? 'down' : i.state === 'doing' ? 'wait' : null);
      },
    });
    const empty = !guide.id ? O.briefNoProject : !data?.brief ? O.briefNone : '';
    setText(none, empty);
    if (none.hidden !== !empty) none.hidden = !empty;
    setText(said, data?.brief ? O.briefIdea(data.brief.idea, data.brief.state) : '');
    openBtn.disabled = !guide.id;

    const fixes = data?.kit_fixes ?? null;
    const a = G.programs[guide.agent];
    setText(qs(el, '.ov-fixes-count'), fixes && fixes.count > 0 ? String(fixes.count) : '');
    setText(qs(el, '.ov-fixes-said'), !guide.id ? O.fixesNoProject : fixes && fixes.count > 0 ? fixes.sentence : O.fixesNone);
    setText(hand, O.fixesHand(a));
    hand.disabled = busy || !fixes || fixes.count <= 0 || !guide.id;
  }

  openBtn.addEventListener('click', () => ctx.openPane(ctx.hasPane('brief') ? 'brief' : 'idea'));
  hand.addEventListener('click', () => {
    const id = guide.id;
    const fixes = guide.data?.kit_fixes;
    if (!id || !fixes) return;
    const a = G.programs[guide.agent];
    busy = true;
    paint();
    void handStage(ctx, id, { stage: 'kit_fixes' })
      .then((ok) => setText(note, ok ? O.handed(a) : O.notHanded(a)))
      .catch(() => setText(note, O.notHanded(a)))
      .finally(() => {
        busy = false;
        paint();
      });
  });

  const off = watchGuide(ctx, paint);
  paint();
  return off;
}
