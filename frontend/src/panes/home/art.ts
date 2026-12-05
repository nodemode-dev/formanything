import { esc, icon } from '../../shell';
import type { Project, ShellContext } from '../../shell';

export interface FamilyApp {
  id: string;
  name: string;
  blurb: string;
}

export const FAMILY: FamilyApp[] = [
  { id: 'formvis', name: 'FormVis', blurb: 'Layered image editor' },
  { id: 'formcut', name: 'FormCut', blurb: 'Video editor' },
  { id: 'formwav', name: 'FormWav', blurb: 'Audio editor' },
  { id: 'formpdf', name: 'FormPDF', blurb: 'PDF editor' },
  { id: 'formdeck', name: 'FormDeck', blurb: 'Slide decks' },
  { id: 'formlit', name: 'FormLit', blurb: 'Writing studio' },
  { id: 'formmd', name: 'Form.md', blurb: 'Markdown editor' },
  { id: 'formencoder', name: 'FormEncoder', blurb: 'Media encoder' },
  { id: 'formvfx', name: 'FormVFX', blurb: 'Visual effects' },
  { id: 'formmcp', name: 'FormMCP', blurb: 'MCP server manager' },
  { id: 'formtray', name: 'FormTray', blurb: 'Menu bar tray' },
  { id: 'formskills', name: 'FormSkills', blurb: 'Agent skills' },
  { id: 'formext', name: 'form.ext', blurb: 'Extension studio' },
  { id: 'formportal', name: 'FormPortal', blurb: 'The Form hub' },
];

const ART = import.meta.glob<string>('../../assets/icons/*.webp', { eager: true, query: '?url', import: 'default' });

export function familyArt(id: string): string {
  const dark = ART[`../../assets/icons/${id}.webp`];
  const light = ART[`../../assets/icons/${id}-light.webp`];
  if (!dark || !light) return `<span class="app-glyph">${icon('family')}</span>`;
  return `<img class="art art-dark" src="${esc(dark)}" alt="" width="128" height="128" draggable="false" decoding="async" /><img class="art art-light" src="${esc(light)}" alt="" width="128" height="128" draggable="false" decoding="async" />`;
}

const HUES = ['formlit', 'formvfx', 'formmcp', 'formskills', 'formpdf', 'formcut', 'formvis', 'formwav', 'formsculpt', 'formweb'];

export function kindHue(kind: string | null): string {
  if (!kind) return 'formtray';
  let h = 0;
  for (const ch of kind) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return HUES[h % HUES.length] ?? 'formtray';
}

interface IconAnswer {
  set?: boolean;
  stand_in?: boolean;
  small?: string;
}

const icons = new Map<string, Promise<string>>();

export function ownIcon(ctx: ShellContext, p: Project): Promise<string> {
  if (!p.exists) return Promise.resolve('');
  const key = `${p.id}\u0000${p.path}`;
  let got = icons.get(key);
  if (!got) {
    got = ctx.engine
      .get<IconAnswer>(`/api/projects/${encodeURIComponent(p.id)}/icon`)
      .then((a) => (a.set && !a.stand_in && typeof a.small === 'string' && a.small.startsWith('data:image/') ? a.small : ''))
      .catch(() => {
        icons.delete(key);
        return '';
      });
    icons.set(key, got);
  }
  return got;
}

export function forgetIcons(): void {
  icons.clear();
}

function show(slot: HTMLElement, src: string): void {
  if (!src) {
    if (slot.dataset.art === 'glyph') return;
    slot.dataset.art = 'glyph';
    slot.innerHTML = icon('project');
    return;
  }
  const img = slot.querySelector('img');
  if (img && img.getAttribute('src') === src) return;
  const next = document.createElement('img');
  next.alt = '';
  next.width = 64;
  next.height = 64;
  next.decoding = 'async';
  next.src = src;
  slot.dataset.art = 'own';
  slot.replaceChildren(next);
}

export function paintIcon(slot: HTMLElement, ctx: ShellContext, p: Project, again = false): void {
  const want = `${p.id}\u0000${p.path}\u0000${p.exists ? 1 : 0}`;
  if (slot.dataset.for === want && !again) return;
  const fresh = slot.dataset.for !== want;
  slot.dataset.for = want;
  if (fresh && !slot.dataset.art) show(slot, '');
  void ownIcon(ctx, p).then((src) => {
    if (slot.dataset.for === want) show(slot, src);
  });
}
