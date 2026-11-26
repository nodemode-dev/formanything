export interface KeyedSpec<T> {
  key(item: T): string;
  create(item: T): HTMLElement;
  update(el: HTMLElement, item: T): void;
}

export function patchList<T>(box: HTMLElement, items: readonly T[], spec: KeyedSpec<T>): void {
  const have = new Map<string, HTMLElement>();
  for (const child of Array.from(box.children)) {
    const el = child as HTMLElement;
    const k = el.dataset.key;
    if (k === undefined) continue;
    have.set(k, el);
  }
  const keep = new Set<string>();
  for (const item of items) keep.add(spec.key(item));
  for (const [k, el] of have) {
    if (!keep.has(k)) {
      el.remove();
      have.delete(k);
    }
  }
  let prev: Element | null = null;
  for (const item of items) {
    const k = spec.key(item);
    let el = have.get(k);
    if (!el) {
      el = spec.create(item);
      el.dataset.key = k;
      have.set(k, el);
    }
    spec.update(el, item);
    const at: Element | null = prev ? prev.nextElementSibling : box.firstElementChild;
    if (at !== el) box.insertBefore(el, at);
    prev = el;
  }
}

export function listState(list: HTMLElement, state: 'loading' | 'empty' | 'error' | 'ready', text = ''): void {
  if (list.dataset.state !== state) list.dataset.state = state;
  const label = list.querySelector('.list-state-text');
  if (label && label.textContent !== text) label.textContent = text;
  const busy = state === 'loading' ? 'true' : 'false';
  if (list.getAttribute('aria-busy') !== busy) list.setAttribute('aria-busy', busy);
}
