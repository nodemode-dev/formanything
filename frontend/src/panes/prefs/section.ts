import { esc } from '../../shell';
import type { ShellContext } from '../../shell';

export interface PrefsSection {
  id: string;
  html(): string;
  mount(box: HTMLElement, ctx: ShellContext): () => void;
}

export function seg(name: string, label: string, values: Record<string, string>, hint = ''): string {
  const buttons = Object.entries(values)
    .map(([value, text]) => `<button class="seg-btn" type="button" role="radio" aria-checked="false" tabindex="-1" data-value="${esc(value)}">${esc(text)}</button>`)
    .join('');
  return `<div class="seg" role="radiogroup" aria-label="${esc(label)}"${hint ? ` aria-describedby="${esc(hint)}"` : ''} data-seg="${esc(name)}">${buttons}</div>`;
}

export function pick(box: HTMLElement, name: string, value: string): void {
  for (const btn of box.querySelectorAll<HTMLElement>(`[data-seg="${name}"] .seg-btn`)) {
    const on = btn.dataset.value === value;
    if (btn.getAttribute('aria-checked') !== String(on)) btn.setAttribute('aria-checked', String(on));
    btn.tabIndex = on ? 0 : -1;
  }
}

export function onSeg(box: HTMLElement, name: string, cb: (value: string) => void): void {
  const group = box.querySelector<HTMLElement>(`[data-seg="${name}"]`);
  if (!group) return;
  group.addEventListener('click', (ev) => {
    const btn = (ev.target as Element).closest<HTMLButtonElement>('.seg-btn');
    if (btn?.dataset.value && !btn.disabled) cb(btn.dataset.value);
  });
  group.addEventListener('keydown', (ev) => {
    const step: Record<string, number> = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    if (!(ev.key in step)) return;
    const all = Array.from(group.querySelectorAll<HTMLButtonElement>('.seg-btn:not(:disabled)'));
    const at = all.indexOf(document.activeElement as HTMLButtonElement);
    if (at < 0) return;
    ev.preventDefault();
    const next = all[(at + (step[ev.key] ?? 0) + all.length) % all.length];
    next.focus();
    if (next.dataset.value) cb(next.dataset.value);
  });
}
