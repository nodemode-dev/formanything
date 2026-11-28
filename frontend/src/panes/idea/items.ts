import { errorText, esc, icon, patchList, qs, setAttr, setText } from '../../shell';
import type { KeyedSpec } from '../../shell';
import { I } from './strings';
import type { Brief, Item, Model } from './model';

const SAVE_MS = 450;

interface Row {
  at: number;
  item: Item;
  last: boolean;
  locked: boolean;
}

interface Shared {
  dirty: Set<string>;
  timers: Map<string, number>;
  onSaved(error: string): void;
}

export function mountItems(card: HTMLElement, m: Model, words: () => string, shared: Shared): { paint(b: Brief | null): void } {
  const list = qs<HTMLOListElement>(card, '.idea-items');
  const empty = qs(card, '.idea-items-empty');
  const add = qs<HTMLButtonElement>(card, '[data-act="add"]');
  const { dirty, timers } = shared;

  async function change(run: () => Promise<Brief>): Promise<void> {
    try {
      await run();
      shared.onSaved('');
    } catch (err) {
      shared.onSaved(errorText(err));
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
        <span class="field-error idea-item-error"></span>`;
      return li;
    },
    update: (li, r) => {
      const n = r.at + 1;
      li.dataset.at = String(r.at);
      setText(qs(li, '.idea-item-n'), `${n}.`);
      for (const part of ['title', 'detail'] as const) {
        const node = qs<HTMLInputElement>(li, `[data-part="${part}"]`);
        if (document.activeElement !== node && !dirty.has(`item:${r.at}:${part}`) && node.value !== r.item[part]) node.value = r.item[part];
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
      setAttr(up, 'aria-disabled', r.locked || r.at === 0 ? 'true' : null);
      setAttr(down, 'aria-disabled', r.locked || r.last ? 'true' : null);
      setAttr(remove, 'aria-disabled', r.locked ? 'true' : null);
    },
  };

  function save(at: number, part: 'title' | 'detail', node: HTMLInputElement): void {
    const key = `item:${at}:${part}`;
    dirty.add(key);
    window.clearTimeout(timers.get(key));
    timers.set(key, window.setTimeout(async () => {
      timers.delete(key);
      const sent = node.value;
      const line = node.closest('li')?.querySelector('.idea-item-error') ?? null;
      try {
        await m.item({ action: 'edit', index: at, [part]: sent }, words());
        if (node.value === sent) dirty.delete(key);
        setText(line, '');
        shared.onSaved('');
      } catch (err) {
        setText(line, errorText(err));
        shared.onSaved(errorText(err));
      }
    }, SAVE_MS));
  }

  list.addEventListener('input', (ev) => {
    const node = ev.target as HTMLInputElement;
    const li = node.closest<HTMLElement>('.idea-item');
    const part = node.dataset.part as 'title' | 'detail' | undefined;
    if (!li || !part || node.readOnly) return;
    ev.stopPropagation();
    save(Number(li.dataset.at), part, node);
  });

  list.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('button[data-act]');
    const li = btn?.closest<HTMLElement>('.idea-item');
    if (!btn || !li || btn.getAttribute('aria-disabled') === 'true') return;
    const at = Number(li.dataset.at);
    const act = btn.dataset.act;
    const to = act === 'remove' ? Math.max(0, at - 1) : act === 'up' ? at - 1 : at + 1;
    const run = act === 'remove' ? () => m.item({ action: 'remove', index: at }, words()) : () => m.item({ action: 'move', index: at, to }, words());
    void change(run).then(() => {
      const target = list.querySelector<HTMLElement>(`li[data-at="${to}"] [data-act="${act === 'remove' ? 'remove' : act}"]`);
      if (target && target.getAttribute('aria-disabled') !== 'true') target.focus();
      else (list.querySelector<HTMLElement>(`li[data-at="${to}"] .idea-item-title`) ?? add).focus();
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
    paint(b) {
      const locked = b?.state === 'settled';
      const rows = (b?.items ?? []).map((item, at, arr) => ({ at, item, last: at === arr.length - 1, locked }));
      patchList(list, rows, spec);
      setAttr(empty, 'hidden', rows.length ? '' : null);
      setAttr(add, 'aria-disabled', locked || rows.length >= 40 ? 'true' : null);
    },
  };
}
