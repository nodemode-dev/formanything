import { onAndroid } from './android';
import { keyParts, run } from './commands';
import { qs, setAttr, setText } from './dom';
import { entryState, M, MENUS, SEP, SYSTEM_ITEMS } from './menus';
import type { MenuDef, SubDef } from './menus';
import { heightOnly } from './typing';

const MENU_SHARE = 0.75;
const MENU_PAD = 4;
const MORE = '<div class="fa-menu-more" aria-hidden="true"><svg viewBox="0 0 12 8"><path d="M1.5 1.5 6 6l4.5-4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>';
const CHEVRON ='<svg viewBox="0 0 8 12" aria-hidden="true"><path d="M2 1.5 6.5 6 2 10.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';

interface Row {
  el: HTMLButtonElement;
  id: string;
  sub?: SubDef;
}

interface List {
  el: HTMLElement;
  rows: Row[];
  seps: HTMLElement[];
}

let bar: HTMLElement;
let pop: HTMLElement;
let subPop: HTMLElement;
const lists = new Map<string, List>();
const subLists = new Map<string, List>();
let openKey = '';
let openSub = '';
let byKeys = false;
let back: Element | null = null;

const cap = (top: number): number => Math.max(0, Math.min(Math.floor(window.innerHeight * MENU_SHARE), Math.floor(window.innerHeight - top - MENU_PAD)));

function makeRow(id: string, sub?: SubDef): Row {
  const el = document.createElement('button');
  el.type = 'button';
  el.className = sub ? 'menu-item has-sub fa-menu-row' : 'menu-item fa-menu-row';
  el.tabIndex = -1;
  el.setAttribute('role', 'menuitem');
  el.dataset.id = id;
  el.innerHTML = `<span class="menu-label"></span>${sub ? `<span class="menu-chev">${CHEVRON}</span>` : '<span class="menu-keys keycaps"></span>'}`;
  if (sub) {
    el.setAttribute('aria-haspopup', 'menu');
    el.setAttribute('aria-expanded', 'false');
    setText(qs(el, '.menu-label'), sub.label);
  }
  return { el, id, sub };
}

function makeList(items: Array<string | SubDef>, host: HTMLElement, label: string): List {
  const el = document.createElement('div');
  el.className = 'fa-menu-list';
  el.setAttribute('role', 'none');
  el.hidden = true;
  el.dataset.menu = label;
  const rows: Row[] = [];
  const seps: HTMLElement[] = [];
  let pendingSep = false;
  for (const item of items) {
    if (item === SEP) {
      pendingSep = rows.length > 0;
      continue;
    }
    if (typeof item === 'string' && !entryState(item)) continue;
    if (pendingSep) {
      const sep = document.createElement('div');
      sep.className = 'menu-sep';
      sep.setAttribute('role', 'separator');
      el.append(sep);
      seps.push(sep);
      pendingSep = false;
    }
    const row = typeof item === 'string' ? makeRow(item) : makeRow(`sub:${item.sub}`, item);
    rows.push(row);
    el.append(row.el);
  }
  host.append(el);
  return { el, rows, seps };
}

function paintKeys(box: HTMLElement, parts: string[]): void {
  while (box.children.length > parts.length) box.lastElementChild?.remove();
  while (box.children.length < parts.length) box.append(document.createElement('kbd'));
  parts.forEach((p, i) => setText(box.children[i], p));
}

function paintRow(row: Row): void {
  if (row.sub) {
    const any = row.sub.items.some((id) => !entryState(id)?.hidden);
    setAttr(row.el, 'aria-disabled', null);
    setAttr(row.el, 'data-empty', any ? null : '');
    return;
  }
  const st = entryState(row.id);
  if (!st) return;
  setText(qs(row.el, '.menu-label'), st.label);
  paintKeys(qs(row.el, '.menu-keys'), st.keys ? keyParts(st.keys) : []);
  setAttr(row.el, 'aria-disabled', st.why ? 'true' : null);
  setAttr(row.el, 'title', st.why || null);
  if (row.el.hidden !== st.hidden) row.el.hidden = st.hidden;
}

function paintSubList(list: List, sub: SubDef): void {
  list.rows.forEach(paintRow);
  let empty = list.el.querySelector<HTMLElement>('.fa-menu-empty');
  if (!empty) {
    empty = document.createElement('div');
    empty.className = 'menu-item fa-menu-empty';
    empty.setAttribute('aria-disabled', 'true');
    empty.setAttribute('role', 'none');
    setText(empty, sub.empty);
    list.el.append(empty);
  }
  const none = list.rows.every((r) => r.el.hidden);
  if (empty.hidden !== !none) empty.hidden = !none;
}

function listFor(def: MenuDef): List {
  let list = lists.get(def.key);
  if (!list) {
    list = makeList(def.items, pop, def.label);
    lists.set(def.key, list);
  }
  return list;
}

function subFor(sub: SubDef): List {
  let list = subLists.get(sub.sub);
  if (!list) {
    list = makeList(sub.items, subPop, sub.label);
    subLists.set(sub.sub, list);
  }
  return list;
}

function barButtons(): HTMLButtonElement[] {
  return Array.from(bar.querySelectorAll<HTMLButtonElement>('button[data-menu]'));
}

function place(el: HTMLElement, left: number, top: number): void {
  el.style.left = `${Math.round(left)}px`;
  el.style.top = `${Math.round(top)}px`;
  el.style.maxHeight = `${cap(top)}px`;
}

function usable(list: List): HTMLButtonElement[] {
  return list.rows.map((r) => r.el).filter((el) => !el.hidden && el.getAttribute('aria-disabled') !== 'true');
}

function closeSub(): void {
  if (!openSub) return;
  subPop.hidden = true;
  subLists.get(openSub)!.el.hidden = true;
  const parent = pop.querySelector<HTMLElement>(`[data-id="sub:${CSS.escape(openSub)}"]`);
  setAttr(parent, 'aria-expanded', 'false');
  openSub = '';
}

export function closeMenus(restore = false): void {
  if (!openKey) return;
  closeSub();
  const btn = bar.querySelector<HTMLElement>(`[data-menu="${openKey}"]`);
  setAttr(btn, 'aria-expanded', 'false');
  lists.get(openKey)!.el.hidden = true;
  pop.hidden = true;
  openKey = '';
  if (restore && byKeys && btn) btn.focus({ preventScroll: true });
  if (!restore) byKeys = false;
}

export function menusOpen(): boolean {
  return openKey !== '';
}

function openMenu(key: string, keyboard: boolean, focusLast = false): void {
  const def = MENUS.find((m) => m.key === key);
  const btn = bar.querySelector<HTMLElement>(`[data-menu="${key}"]`);
  if (!def || !btn) return;
  if (!openKey) back = document.activeElement;
  if (openKey !== key) closeMenus();
  byKeys = keyboard;
  const list = listFor(def);
  list.rows.forEach(paintRow);
  const r = btn.getBoundingClientRect();
  const top = bar.getBoundingClientRect().bottom + 1;
  place(pop, r.left, top);
  list.el.hidden = false;
  pop.hidden = false;
  pop.setAttribute('aria-label', def.label);
  setAttr(btn, 'aria-expanded', 'true');
  openKey = key;
  list.el.scrollTop = 0;
  showMore(pop, true);
  if (keyboard) {
    const all = usable(list);
    (focusLast ? all[all.length - 1] : all[0])?.focus({ preventScroll: true });
  }
}

function showSub(row: Row, keyboard: boolean): void {
  if (!row.sub) return;
  if (openSub === row.sub.sub) {
    if (keyboard) usable(subLists.get(openSub)!)[0]?.focus({ preventScroll: true });
    return;
  }
  closeSub();
  const list = subFor(row.sub);
  paintSubList(list, row.sub);
  const r = row.el.getBoundingClientRect();
  subPop.style.visibility = 'hidden';
  subPop.hidden = false;
  list.el.hidden = false;
  const w = subPop.offsetWidth;
  const left = r.right + w + MENU_PAD > window.innerWidth ? r.left - w : r.right;
  place(subPop, left, r.top - MENU_PAD - 3);
  subPop.style.visibility = '';
  subPop.setAttribute('aria-label', row.sub.label);
  setAttr(row.el, 'aria-expanded', 'true');
  openSub = row.sub.sub;
  list.el.scrollTop = 0;
  showMore(subPop, true);
  if (keyboard) usable(list)[0]?.focus({ preventScroll: true });
}

function activate(el: HTMLElement): void {
  const id = el.dataset.id ?? '';
  if (!id || el.getAttribute('aria-disabled') === 'true') return;
  if (id.startsWith('sub:')) {
    const row = lists.get(openKey)?.rows.find((r) => r.id === id);
    if (row) showSub(row, true);
    return;
  }
  const keyboard = byKeys;
  const from = back;
  closeMenus();
  if (keyboard && from instanceof HTMLElement && from.isConnected && !bar.contains(from)) from.focus({ preventScroll: true });
  const sys = SYSTEM_ITEMS[id];
  if (sys) document.execCommand(sys.exec);
  else run(id);
}

function rowsOf(el: Element): HTMLButtonElement[] {
  const list = el.closest('.fa-menu-list');
  if (!list) return [];
  return Array.from(list.querySelectorAll<HTMLButtonElement>('.fa-menu-row')).filter((b) => !b.hidden && b.getAttribute('aria-disabled') !== 'true');
}

function step(by: number): void {
  const btns = barButtons();
  const at = btns.findIndex((b) => b.dataset.menu === openKey || b === document.activeElement);
  const next = btns[(Math.max(0, at) + by + btns.length) % btns.length];
  if (!next) return;
  if (openKey) openMenu(next.dataset.menu!, true);
  else next.focus({ preventScroll: true });
}

function typeAhead(rows: HTMLButtonElement[], from: Element | null, ch: string): void {
  const at = rows.indexOf(from as HTMLButtonElement);
  for (let i = 1; i <= rows.length; i++) {
    const row = rows[(at + i) % rows.length];
    if (row.textContent?.trim().toLowerCase().startsWith(ch)) {
      row.focus({ preventScroll: true });
      return;
    }
  }
}

function onMenuKey(ev: KeyboardEvent): void {
  const at = document.activeElement;
  const inSub = !!at && subPop.contains(at);
  const rows = at instanceof Element ? rowsOf(at) : [];
  const i = rows.indexOf(at as HTMLButtonElement);
  const go = (n: number) => rows[(n + rows.length) % rows.length]?.focus({ preventScroll: true });
  const row = lists.get(openKey)?.rows.find((r) => r.el === at);
  const moves: Record<string, () => void> = {
    ArrowDown: () => go(i + 1),
    ArrowUp: () => go(i < 0 ? -1 : i - 1),
    Home: () => go(0),
    End: () => go(-1),
    Enter: () => at instanceof HTMLElement && activate(at),
    ' ': () => at instanceof HTMLElement && activate(at),
    Escape: () => {
      if (inSub) {
        const parent = pop.querySelector<HTMLElement>(`[data-id="sub:${CSS.escape(openSub)}"]`);
        closeSub();
        parent?.focus({ preventScroll: true });
      } else closeMenus(true);
    },
    ArrowRight: () => (row?.sub ? showSub(row, true) : step(1)),
    ArrowLeft: () => {
      if (!inSub) return step(-1);
      const parent = pop.querySelector<HTMLElement>(`[data-id="sub:${CSS.escape(openSub)}"]`);
      closeSub();
      parent?.focus({ preventScroll: true });
    },
    Tab: () => closeMenus(),
  };
  const act = moves[ev.key];
  if (act) {
    if (ev.key !== 'Tab') ev.preventDefault();
    ev.stopPropagation();
    act();
    return;
  }
  if (ev.key.length === 1 && !ev.ctrlKey && !ev.metaKey && !ev.altKey && /\S/.test(ev.key)) {
    ev.preventDefault();
    ev.stopPropagation();
    typeAhead(rows, at, ev.key.toLowerCase());
  }
}

function onBarKey(ev: KeyboardEvent): void {
  const btn = (ev.target as Element).closest<HTMLButtonElement>('button[data-menu]');
  if (!btn) return;
  const key = btn.dataset.menu!;
  const moves: Record<string, () => void> = {
    ArrowDown: () => openMenu(key, true),
    ArrowUp: () => openMenu(key, true, true),
    Enter: () => openMenu(key, true),
    ' ': () => openMenu(key, true),
    ArrowRight: () => step(1),
    ArrowLeft: () => step(-1),
    Escape: () => closeMenus(true),
  };
  const act = moves[ev.key];
  if (!act) return;
  ev.preventDefault();
  ev.stopPropagation();
  act();
}

export function focusMenubar(): void {
  const first = barButtons()[0];
  if (first?.dataset.menu) openMenu(first.dataset.menu, true);
}

function showMore(panel: HTMLElement, instant = false): void {
  const list = panel.querySelector<HTMLElement>('.fa-menu-list:not([hidden])');
  const more = !panel.hidden && !!list && list.scrollHeight - list.clientHeight - list.scrollTop > 1;
  if (instant) panel.classList.add('no-fade');
  panel.classList.toggle('has-more', more);
  if (instant) {
    void getComputedStyle(qs(panel, '.fa-menu-more')).opacity;
    panel.classList.remove('no-fade');
  }
}

function makePop(cls: string): HTMLElement {
  const el = document.createElement('div');
  el.className = cls;
  el.setAttribute('role', 'menu');
  el.hidden = true;
  el.innerHTML = MORE;
  el.addEventListener('scroll', () => showMore(el), { capture: true, passive: true });
  document.body.append(el);
  return el;
}

export function mountMenubar(): void {
  bar = qs(document, '.fa-menubar');
  setAttr(bar, 'aria-label', M.bar);
  pop = makePop('menu fa-menu');
  subPop = makePop('menu fa-menu fa-menu-sub');
  bar.addEventListener('mousedown', (ev) => {
    if ((ev.target as Element).closest('button[data-menu]')) ev.preventDefault();
  });
  bar.addEventListener('click', (ev) => {
    const btn = (ev.target as Element).closest<HTMLElement>('button[data-menu]');
    if (!btn) return;
    const keyboard = ev.detail === 0;
    if (openKey === btn.dataset.menu) closeMenus(keyboard);
    else openMenu(btn.dataset.menu!, keyboard);
  });
  bar.addEventListener('pointerover', (ev) => {
    if (ev.pointerType === 'touch') return;
    const btn = (ev.target as Element).closest<HTMLElement>('button[data-menu]');
    if (btn && openKey && openKey !== btn.dataset.menu) openMenu(btn.dataset.menu!, byKeys);
  });
  bar.addEventListener('keydown', onBarKey);
  for (const el of [pop, subPop]) {
    el.addEventListener('mousedown', (ev) => ev.preventDefault());
    el.addEventListener('keydown', onMenuKey);
    el.addEventListener('click', (ev) => {
      const row = (ev.target as Element).closest<HTMLElement>('.fa-menu-row');
      if (row) activate(row);
    });
    el.addEventListener('pointerover', (ev) => {
      const target = (ev.target as Element).closest<HTMLButtonElement>('.fa-menu-row');
      if (!target) return;
      const main = el === pop;
      const row = main ? lists.get(openKey)?.rows.find((r) => r.el === target) : undefined;
      if (main && row?.sub) showSub(row, false);
      else if (main && openSub) closeSub();
      if (byKeys && target.getAttribute('aria-disabled') !== 'true') target.focus({ preventScroll: true });
    });
  }
  document.addEventListener(
    'keydown',
    (ev) => {
      const at = document.activeElement;
      if (!openKey || (at && (pop.contains(at) || subPop.contains(at) || bar.contains(at)))) return;
      if (ev.key !== 'Escape' && ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
      ev.preventDefault();
      ev.stopPropagation();
      if (ev.key === 'Escape') return closeMenus();
      byKeys = true;
      const all = usable(lists.get(openKey)!);
      (ev.key === 'ArrowUp' ? all[all.length - 1] : all[0])?.focus({ preventScroll: true });
    },
    true,
  );
  document.addEventListener('pointerdown', (ev) => {
    if (!openKey) return;
    const t = ev.target as Node;
    if (!pop.contains(t) && !subPop.contains(t) && !bar.contains(t)) closeMenus();
  });
  window.addEventListener('blur', () => closeMenus());
  const same = heightOnly();
  window.addEventListener('resize', () => {
    if (!same() || !onAndroid()) return closeMenus();
    const btn = openKey ? bar.querySelector<HTMLElement>(`[data-menu="${openKey}"]`) : null;
    if (!btn) return;
    closeSub();
    place(pop, btn.getBoundingClientRect().left, bar.getBoundingClientRect().bottom + 1);
    showMore(pop, true);
  });
}
