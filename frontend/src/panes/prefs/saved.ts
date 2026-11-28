import { setAttr, setText } from '../../shell';

const timers = new WeakMap<HTMLElement, number>();
const LATE_MS = 300;

export function flash(el: HTMLElement, text: string, ms = 0, bad = false): void {
  window.clearTimeout(timers.get(el));
  setText(el, text);
  setAttr(el, 'title', text || null);
  setAttr(el, 'data-tone', bad ? 'down' : null);
  if (ms) timers.set(el, window.setTimeout(() => flash(el, ''), ms));
}

export function soon(el: HTMLElement, text: string): void {
  window.clearTimeout(timers.get(el));
  timers.set(el, window.setTimeout(() => flash(el, text), LATE_MS));
}
