import { icon } from '../icons';
import { S } from '../strings';
import { qs, setAttr, setHtml, setText } from '../shell/dom';
import { all, keyParts, keyText, run } from '../shell/commands';
import type { Command } from '../shell/commands';
import { menuPath } from '../shell/menus';

const P = S.palette;

interface Shown {
  cmd: Command;
  why: string;
}

let root: HTMLElement;
let input: HTMLInputElement;
let list: HTMLElement;
let count: HTMLElement;
let slots: HTMLElement[] = [];
let shown: Shown[] = [];
let selected = 0;
let back: Element | null = null;
let mounted = false;

function score(cmd: Command, q: string): number {
  if (!q) return 1;
  const title = cmd.title().toLowerCase();
  const hay = `${title} ${menuPath(cmd.id)} ${cmd.detail?.() ?? ''} ${S.commands.groups[cmd.group] ?? ''}`.toLowerCase();
  if (title.startsWith(q)) return 4;
  if (title.includes(q)) return 3;
  if (hay.includes(q)) return 2;
  let at = 0;
  for (const ch of q.replace(/\s+/g, '')) {
    at = hay.indexOf(ch, at);
    if (at < 0) return 0;
    at++;
  }
  return 1;
}

function slot(): HTMLElement {
  const li = document.createElement('li');
  li.className = 'fa-palette-row';
  li.setAttribute('role', 'option');
  li.id = `fa-palette-opt-${slots.length}`;
  li.dataset.index = String(slots.length);
  li.innerHTML = '<span class="glyph"></span><span class="text"><span class="title"></span><span class="detail"></span></span><span class="keys"><kbd hidden></kbd></span>';
  list.append(li);
  slots.push(li);
  return li;
}

function paintKeys(box: HTMLElement, cmd: Command): void {
  const parts = cmd.keys ? keyParts(cmd.keys) : [];
  while (box.children.length > Math.max(1, parts.length)) box.lastElementChild?.remove();
  while (box.children.length < parts.length) box.append(document.createElement('kbd'));
  const first = qs(box, 'kbd');
  setAttr(first, 'hidden', parts.length ? null : '');
  parts.forEach((p, i) => setText(box.children[i], p));
  setAttr(box, 'aria-label', cmd.keys ? keyText(cmd.keys) : null);
}

function paint(): void {
  const q = input.value.trim().toLowerCase();
  shown = all()
    .filter((c) => c.palette !== false && !c.hidden?.())
    .map((cmd, i) => ({ cmd, s: score(cmd, q), i }))
    .filter((r) => r.s > 0)
    .sort((a, b) => b.s - a.s || a.i - b.i)
    .map((r) => ({ cmd: r.cmd, why: r.cmd.blocked?.() ?? '' }));
  while (slots.length < shown.length) slot();
  slots.forEach((li, i) => {
    const item = shown[i];
    setAttr(li, 'hidden', item ? null : '');
    if (!item) return;
    const { cmd, why } = item;
    li.dataset.id = cmd.id;
    const glyph = cmd.icon.startsWith('<svg') ? cmd.icon : icon(cmd.icon);
    setHtml(qs(li, '.glyph'), glyph);
    setText(qs(li, '.title'), cmd.title());
    setText(qs(li, '.detail'), why || menuPath(cmd.id) || cmd.detail?.() || S.commands.groups[cmd.group] || '');
    setAttr(li, 'title', why ? null : cmd.detail?.() || null);
    setAttr(li, 'aria-disabled', why ? 'true' : null);
    paintKeys(qs(li, '.keys'), cmd);
  });
  if (selected >= shown.length) selected = Math.max(0, shown.length - 1);
  setAttr(list, 'data-empty', shown.length ? null : '');
  setText(count, shown.length ? P.count(shown.length) : P.empty);
  mark();
}

function mark(): void {
  slots.forEach((li, i) => setAttr(li, 'aria-selected', i === selected && shown[i] ? 'true' : 'false'));
  const at = shown[selected] ? slots[selected] : null;
  setAttr(input, 'aria-activedescendant', at ? at.id : null);
  at?.scrollIntoView({ block: 'nearest' });
}

function move(by: number): void {
  if (!shown.length) return;
  selected = (selected + by + shown.length) % shown.length;
  mark();
}

function choose(index: number): void {
  const item = shown[index];
  if (!item || item.why) return;
  const from = back;
  close(false);
  run(item.cmd.id);
  const now = document.activeElement;
  if (now && now !== document.body && !root.contains(now)) return;
  const to = from instanceof HTMLElement && from.isConnected && from.getClientRects().length ? from : document.querySelector<HTMLElement>('.fa-pane[data-active]');
  to?.focus({ preventScroll: true });
}

export function isOpen(): boolean {
  return mounted && !root.hidden;
}

export function close(restore = true): void {
  if (!isOpen()) return;
  root.hidden = true;
  input.value = '';
  if (restore && back instanceof HTMLElement && back.isConnected) back.focus({ preventScroll: true });
  back = null;
}

export function open(): void {
  if (!mounted) return;
  if (isOpen()) {
    close();
    return;
  }
  back = document.activeElement;
  selected = 0;
  input.value = '';
  paint();
  root.hidden = false;
  input.focus({ preventScroll: true });
}

export function mountPalette(): void {
  root = qs(document, '.fa-palette-root');
  input = qs<HTMLInputElement>(root, '.fa-palette-input input');
  list = qs(root, '.fa-palette-list');
  count = qs(root, '.fa-palette-count');
  setHtml(qs(root, '.fa-palette-input .glyph'), icon('search'));
  input.placeholder = P.placeholder;
  setAttr(input, 'aria-label', P.label);
  setAttr(qs(root, '.fa-palette'), 'aria-label', P.label);
  setText(qs(root, '.fa-palette-hint'), P.hint);
  input.addEventListener('input', () => {
    selected = 0;
    paint();
  });
  input.addEventListener('keydown', (ev) => {
    const page = Math.max(1, Math.floor(list.clientHeight / (slots[0]?.offsetHeight || 1)) - 1);
    const moves: Record<string, () => void> = {
      ArrowDown: () => move(1),
      ArrowUp: () => move(-1),
      PageDown: () => move(Math.min(page, shown.length - 1 - selected) || 0),
      PageUp: () => move(-Math.min(page, selected) || 0),
      Enter: () => choose(selected),
      Escape: () => close(),
      Tab: () => undefined,
    };
    const act = moves[ev.key];
    if (!act || ev.isComposing) return;
    ev.preventDefault();
    ev.stopPropagation();
    act();
  });
  list.addEventListener('pointermove', (ev) => {
    const li = (ev.target as Element).closest<HTMLElement>('.fa-palette-row');
    const i = Number(li?.dataset.index ?? -1);
    if (i >= 0 && i !== selected && shown[i]) {
      selected = i;
      mark();
    }
  });
  list.addEventListener('mousedown', (ev) => ev.preventDefault());
  list.addEventListener('click', (ev) => {
    const li = (ev.target as Element).closest<HTMLElement>('.fa-palette-row');
    if (li) choose(Number(li.dataset.index));
  });
  qs(root, '.fa-palette-veil').addEventListener('mousedown', (ev) => {
    ev.preventDefault();
    close();
  });
  mounted = true;
  paint();
}

export const palette = { mount: mountPalette, open, close, isOpen };
