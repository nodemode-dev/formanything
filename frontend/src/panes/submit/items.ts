import { esc, icon, qs, S, setAttr, setHtml, setText } from '../../shell';
import { ITEM_KEYS } from './types';
import type { StatusItem } from './types';

const T = () => S.submit;
const GLYPH: Record<string, string> = { ready: 'check', missing: 'error', warn: 'warn', unknown: 'review', wait: 'wait', idle: 'idle' };
const TONE: Record<string, string | null> = { ready: 'up', missing: 'down', warn: 'wait', unknown: null, wait: null, idle: null };

export function itemsHtml(): string {
  return ITEM_KEYS.map(
    (key) => `<li class="sub-item" data-key="${key}" data-state="wait">
      <button class="sub-item-main" type="button" aria-pressed="false">
        <span class="sub-item-glyph">${icon('wait')}</span>
        <span class="sub-item-text"><span class="sub-item-title">${esc(T().items[key])}</span><span class="sub-item-detail">${esc(T().reading)}</span></span>
        <span class="sub-item-value"></span>
        <span class="chip sub-item-state">${esc(T().states.wait)}</span>
      </button>
    </li>`,
  ).join('');
}

export function paintItem(li: HTMLElement, it: StatusItem | null, waiting: boolean): void {
  const st = it?.state ?? (waiting ? 'wait' : 'idle');
  if (li.dataset.state !== st) {
    li.dataset.state = st;
    setHtml(qs(li, '.sub-item-glyph'), icon(GLYPH[st] ?? 'review'));
  }
  const chip = qs(li, '.sub-item-state');
  setText(chip, T().states[st as keyof ReturnType<typeof T>['states']] ?? st);
  setAttr(chip, 'data-tone', TONE[st] ?? null);
  const detail = qs(li, '.sub-item-detail');
  setText(detail, it ? it.detail : waiting ? T().reading : T().noProjectRow);
  setAttr(detail, 'title', it ? it.detail : null);
  const value = qs(li, '.sub-item-value');
  setText(value, it?.value ?? '');
  setAttr(value, 'title', it?.value || null);
}

export function pickGlyph(state: string): string {
  return GLYPH[state] ?? 'review';
}

export function pickTone(state: string): string | null {
  return TONE[state] ?? null;
}

export function fixLabel(it: StatusItem | null): string {
  if (!it) return T().fixNone;
  const { pane, file } = it.fix;
  if (file && (pane === 'project' || !pane)) return T().fixFile(file);
  if (pane) return T().fixPane(T().panes[pane] ?? pane);
  return T().fixNone;
}
