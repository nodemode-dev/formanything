import { esc, icon } from '../../shell';

const ART = import.meta.glob<string>('../../assets/icons/*.webp', { eager: true, query: '?url', import: 'default' });

function pair(key: string): [string, string] | null {
  const dark = ART[`../../assets/icons/${key}.webp`];
  const light = ART[`../../assets/icons/${key}-light.webp`];
  return dark && light ? [dark, light] : null;
}

export function artHtml(id: string, name = ''): string {
  const found = pair(id) ?? pair(name.toLowerCase().replace(/[^a-z0-9]/g, ''));
  if (!found) return `<span class="fam-glyph">${icon('family')}</span>`;
  return `<img class="art art-dark" src="${esc(found[0])}" alt="" width="64" height="64" draggable="false" decoding="async"><img class="art art-light" src="${esc(found[1])}" alt="" width="64" height="64" draggable="false" decoding="async">`;
}

export function paintArt(slot: HTMLElement, id: string, name = ''): void {
  const key = `${id}|${name}`;
  if (slot.dataset.art === key) return;
  slot.dataset.art = key;
  slot.innerHTML = artHtml(id, name);
}
