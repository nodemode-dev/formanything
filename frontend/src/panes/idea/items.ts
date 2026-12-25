import { errorText, esc, icon, patchList, qs, setAttr, setText } from '../../shell';
import type { KeyedSpec } from '../../shell';
import { I } from './strings';
import type { Brief, Item, Model } from './model';
import type { Saves } from './saves';

interface Row {
  at: number;
  item: Item;
  prev: number | null;
  next: number | null;
  locked: boolean;
}

interface Group {
  round: number;
  said: string;
  rows: Row[];
}

function groupInner(): string {
  return `<h4 class="idea-round-head"><span class="idea-round-name"></span><span class="chip idea-round-said"></span><span class="idea-round-count"></span></h4><ol class="idea-items"></ol>`;
}

export function groupsHtml(): string {
  return `<div class="idea-groups"><section class="idea-round" data-key="1">${groupInner()}</section></div>`;
}

export function roundOf(item: Item): number {
  return typeof item.round === 'number' && item.round >= 1 ? item.round : 1;
}

export function currentRound(b: Brief | null): number {
  return b?.rounds?.current ?? b?.round ?? 1;
}

function groupSaid(b: Brief, round: number, rows: Row[]): string {
  const current = currentRound(b);
  if (!b.project) return round === 1 ? 'first' : 'later';
  if (round < current) return 'done';
  if (round === current) return rows.length && rows.every((r) => r.item.state === 'done') ? 'done' : 'now';
  return round === current + 1 ? 'next' : 'later';
}

function groups(b: Brief | null): Group[] {
  const locked = b?.state === 'settled';
  const byRound = new Map<number, Row[]>([[1, []]]);
  if (b?.project) byRound.set(currentRound(b), byRound.get(currentRound(b)) ?? []);
  (b?.items ?? []).forEach((item, at) => {
    if (item.state === 'proposed') return;
    const r = roundOf(item);
    const rows = byRound.get(r) ?? [];
    rows.push({ at, item, prev: null, next: null, locked });
    byRound.set(r, rows);
  });
  return Array.from(byRound.keys()).sort((x, y) => x - y).map((round) => {
    const rows = byRound.get(round) ?? [];
    rows.forEach((r, n) => {
      r.prev = n ? rows[n - 1].at : null;
      r.next = n < rows.length - 1 ? rows[n + 1].at : null;
    });
    return { round, said: b ? groupSaid(b, round, rows) : 'first', rows };
  });
}

interface Shared {
  dirty: Set<string>;
  saves: Saves;
  fresh(): boolean;
  onTyped(): void;
  onSaved(error: string): void;
}

export interface Draft {
  key: string;
  text: string;
  was: string;
}

type Part = 'title' | 'detail';

export interface Items {
  paint(b: Brief | null): void;
  draft(key: string): Draft | null;
  retype(d: Draft): void;
  clear(): void;
}

export function mountItems(card: HTMLElement, m: Model, words: () => string, shared: Shared): Items {
  const list = qs(card, '.idea-groups');
  const empty = qs(card, '.idea-items-empty');
  const add = qs<HTMLButtonElement>(card, '[data-act="add"]');
  const { dirty, saves } = shared;
  let moving = false;

  function boxOf(key: string): { at: number; part: Part; node: HTMLInputElement | null; was: string } {
    const [, at, part] = key.split(':');
    return {
      at: Number(at),
      part: part as Part,
      node: list.querySelector<HTMLInputElement>(`li[data-at="${at}"] [data-part="${part}"]`),
      was: m.current()?.items[Number(at)]?.[part as Part] ?? '',
    };
  }

  async function change(run: () => Promise<Brief>): Promise<boolean> {
    try {
      await run();
      shared.onSaved('');
      return true;
    } catch (err) {
      shared.onSaved(errorText(err));
      return false;
    }
  }

  const spec: KeyedSpec<Row> = {
    key: (r) => String(r.at),
    create: () => {
      const li = document.createElement('li');
      li.className = 'idea-item';
      li.innerHTML = `
        <span class="idea-item-n" aria-hidden="true"></span>
        <input class="input idea-item-title" data-part="title" maxlength="120" autocomplete="off" spellcheck="true" placeholder="${esc(I.itemTitlePlaceholder)}" />
        <span class="chip idea-item-state"></span>
        <span class="idea-item-moves">
          <button class="btn ghost icon" type="button" data-act="up">${icon('arrow')}</button>
          <button class="btn ghost icon" type="button" data-act="down">${icon('arrow')}</button>
          <button class="btn ghost icon" type="button" data-act="remove">${icon('close')}</button>
        </span>
        <input class="input idea-item-detail" data-part="detail" maxlength="600" autocomplete="off" spellcheck="true" placeholder="${esc(I.itemDetailPlaceholder)}" />
        <span class="idea-item-foot"><span class="idea-item-evidence"><b>${esc(I.foundAt)}</b> <span class="idea-item-evidence-text"></span></span><span class="field-error idea-item-error"></span></span>`;
      return li;
    },
    update: (li, r) => {
      const n = r.at + 1;
      li.dataset.at = String(r.at);
      setText(qs(li, '.idea-item-n'), `${n}.`);
      for (const part of ['title', 'detail'] as const) {
        const node = qs<HTMLInputElement>(li, `[data-part="${part}"]`);
        if ((shared.fresh() || document.activeElement !== node) && !dirty.has(`item:${r.at}:${part}`) && node.value !== r.item[part]) node.value = r.item[part];
        setAttr(node, 'aria-label', part === 'title' ? I.itemTitle(n) : I.itemDetail(n));
        if (node.readOnly !== r.locked) node.readOnly = r.locked;
      }
      const state = qs(li, '.idea-item-state');
      setText(state, I.itemState[r.item.state] ?? '');
      setAttr(state, 'data-tone', r.item.state === 'done' ? 'up' : r.item.state === 'stuck' ? 'down' : 'wait');
      setAttr(state, 'data-empty', r.item.state === 'todo' ? '' : null);
      const up = qs<HTMLButtonElement>(li, '[data-act="up"]');
      const down = qs<HTMLButtonElement>(li, '[data-act="down"]');
      const remove = qs<HTMLButtonElement>(li, '[data-act="remove"]');
      setAttr(up, 'aria-label', I.up(n));
      setAttr(up, 'title', I.up(n));
      setAttr(down, 'aria-label', I.down(n));
      setAttr(down, 'title', I.down(n));
      setAttr(remove, 'aria-label', I.remove(n));
      setAttr(remove, 'title', I.remove(n));
      setAttr(up, 'aria-disabled', r.prev === null ? 'true' : null);
      setAttr(down, 'aria-disabled', r.next === null ? 'true' : null);
      setAttr(up, 'data-to', r.prev === null ? null : String(r.prev));
      setAttr(down, 'data-to', r.next === null ? null : String(r.next));
      setAttr(remove, 'aria-disabled', r.locked ? 'true' : null);
      const evidence = (r.item.evidence ?? '').trim();
      const found = evidence !== '' && r.item.state !== 'done';
      setAttr(li, 'data-found', evidence ? '' : null);
      setAttr(li, 'data-found-open', found ? '' : null);
      setText(qs(li, '.idea-item-evidence-text'), evidence);
      setAttr(qs(li, '.idea-item-evidence'), 'title', evidence || null);
    },
  };

  function save(at: number, part: Part, node: HTMLInputElement): void {
    if (shared.fresh()) return;
    const key = `item:${at}:${part}`;
    const idea = m.current()?.idea ?? null;
    const sent = node.value;
    dirty.add(key);
    saves.later(key, async () => {
      const here = (): boolean => idea === null || m.current()?.idea === idea;
      const line = node.closest('li')?.querySelector('.idea-item-error') ?? null;
      try {
        await m.item({ action: 'edit', index: at, [part]: sent }, words(), idea);
        if (!here()) return;
        if (node.value === sent) dirty.delete(key);
        setText(line, '');
        shared.onSaved('');
      } catch (err) {
        if (!here()) return;
        setText(line, errorText(err));
        shared.onSaved(errorText(err));
      }
    });
    shared.onTyped();
  }

  list.addEventListener('input', (ev) => {
    const node = ev.target as HTMLInputElement;
    const li = node.closest<HTMLElement>('.idea-item');
    const part = node.dataset.part as Part | undefined;
    if (!li || !part || node.readOnly) return;
    ev.stopPropagation();
    save(Number(li.dataset.at), part, node);
  });

  list.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('button[data-act]');
    const li = btn?.closest<HTMLElement>('.idea-item');
    if (!btn || !li || moving || btn.getAttribute('aria-disabled') === 'true') return;
    const at = Number(li.dataset.at);
    const act = btn.dataset.act;
    const to = act === 'remove' ? Math.max(0, at - 1) : Number(btn.dataset.to);
    const own = act === 'remove' ? [`item:${at}:title`, `item:${at}:detail`] : [];
    moving = true;
    void saves.flush().then(async () => {
      const unsaved = Array.from(dirty).find((key) => key.startsWith('item:') && !own.includes(key));
      if (unsaved) {
        boxOf(unsaved).node?.focus();
        return;
      }
      const refused = own.filter((key) => dirty.delete(key));
      const done = await change(act === 'remove' ? () => m.item({ action: 'remove', index: at }, words()) : async () => (await m.person('order', { index: at, to })).brief);
      if (!done) for (const key of refused) dirty.add(key);
      const target = list.querySelector<HTMLElement>(`li[data-at="${to}"] [data-act="${act === 'remove' ? 'remove' : act}"]`);
      if (target && target.getAttribute('aria-disabled') !== 'true') target.focus();
      else (list.querySelector<HTMLElement>(`li[data-at="${to}"] .idea-item-title`) ?? add).focus();
    }).finally(() => {
      moving = false;
    });
  });

  add.addEventListener('click', async () => {
    if (add.getAttribute('aria-disabled') === 'true') return;
    try {
      const b = await m.item({ action: 'add', title: '' }, words());
      shared.onSaved('');
      list.querySelector<HTMLInputElement>(`li[data-at="${b.items.length - 1}"] .idea-item-title`)?.focus();
    } catch (err) {
      shared.onSaved(errorText(err));
    }
  });

  return {
    draft(key) {
      const box = boxOf(key);
      return box.node ? { key, text: box.node.value, was: box.was } : null;
    },
    retype(d) {
      const box = boxOf(d.key);
      if (!box.node || box.node.readOnly || box.was !== d.was) return;
      box.node.value = d.text;
      save(box.at, box.part, box.node);
    },
    clear() {
      for (const line of list.querySelectorAll('.idea-item-error')) setText(line, '');
    },
    paint(b) {
      const locked = b?.state === 'settled';
      const all = groups(b);
      patchList<Group>(list, all, {
        key: (g) => String(g.round),
        create: () => {
          const s = document.createElement('section');
          s.className = 'idea-round';
          s.innerHTML = groupInner();
          return s;
        },
        update: (s, g) => {
          setText(qs(s, '.idea-round-name'), I.roundTitle(g.round));
          const said = qs(s, '.idea-round-said');
          setText(said, I.roundSaid[g.said] ?? '');
          setAttr(said, 'data-tone', g.said === 'done' ? 'up' : g.said === 'now' ? 'accent' : null);
          const done = g.rows.filter((r) => r.item.state === 'done').length;
          setText(qs(s, '.idea-round-count'), g.rows.length ? `${done} / ${g.rows.length}` : '');
          setAttr(s, 'data-said', g.said);
          const ol = qs(s, '.idea-items');
          setAttr(ol, 'aria-label', I.roundTitle(g.round));
          patchList(ol, g.rows, spec);
        },
      });
      const rows = all.flatMap((g) => g.rows);
      setAttr(empty, 'hidden', rows.length ? '' : null);
      setAttr(add, 'aria-disabled', locked || (b?.items.length ?? 0) >= 40 ? 'true' : null);
    },
  };
}
