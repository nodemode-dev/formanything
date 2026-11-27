import { setAttr, setText } from '../../shell';

const timers = new WeakMap<HTMLElement, number>();

export function flash(el: HTMLElement, text: string, ms = 0, bad = false): void {
  window.clearTimeout(timers.get(el));
  setText(el, text);
  setAttr(el, 'title', text || null);
  setAttr(el, 'data-tone', bad ? 'down' : null);
  if (ms) timers.set(el, window.setTimeout(() => flash(el, ''), ms));
}
