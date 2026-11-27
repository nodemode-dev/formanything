import { ago, esc, qs, S, setAttr, setText } from '../../shell';
import type { KeyedSpec } from '../../shell';
import type { FamilyApp, Offers, RightRow, Source } from './types';

const F = S.family;

export interface AppItem {
  app: FamilyApp;
  right: RightRow | null;
  selected: boolean;
}

export function shortCommit(commit: string | null | undefined): string {
  return commit ? commit.slice(0, 12) : '';
}

export function size(bytes: number | null | undefined): string {
  if (!bytes) return '';
  if (bytes < 1024 * 1024) return F.kb(Math.max(1, Math.round(bytes / 1024)));
  return F.mb(Math.round(bytes / (1024 * 1024)));
}

function offer(el: HTMLElement, key: string, on: boolean | null, text: string, title: string): void {
  const slot = qs(el, `[data-offer="${key}"]`);
  setText(slot, text);
  setAttr(slot, 'data-on', on === null ? 'unknown' : on ? 'yes' : 'no');
  setAttr(slot, 'title', title);
}

export function paintOffers(el: HTMLElement, o: Offers): void {
  offer(el, 'mcp', o.mcp, o.tools ? F.offerMcpN(o.tools) : F.offerMcp, o.mcp ? F.hasMcp(o.tools) : F.noMcp);
  offer(el, 'skills', o.skills, o.skill_count ? F.offerSkillsN(o.skill_count) : F.offerSkills, o.skills ? F.hasSkills(o.skill_count) : F.noSkills);
  offer(el, 'dock', o.dock, F.offerDock, o.dock === null ? F.unknownDock : o.dock ? F.hasDock(o.dock_tabs) : F.noDock);
  offer(el, 'ext', o.extensions, F.offerExt, o.extensions === null ? F.unknownExt : o.extensions ? F.hasExt : F.noExt);
}

export const offersHtml = `<span class="fam-offers">${['mcp', 'skills', 'dock', 'ext'].map((k) => `<span class="fam-offer" data-offer="${k}" data-on="unknown"></span>`).join('')}</span>`;

export const appRow: KeyedSpec<AppItem> = {
  key: (item) => item.app.id,
  create() {
    const li = document.createElement('li');
    li.className = 'fam-row';
    li.innerHTML = `<button class="fam-row-main" type="button">
      <span class="fam-row-name"><span class="fam-name"></span><span class="fam-summary"></span></span>
      <span class="fam-kind"></span>
      <span class="fam-licence"></span>
      <span class="chip fam-verdict"></span>
      ${offersHtml}
      <span class="fam-pulled"></span>
    </button>`;
    return li;
  },
  update(li, item) {
    const { app, right } = item;
    const btn = qs<HTMLButtonElement>(li, '.fam-row-main');
    setAttr(btn, 'aria-pressed', item.selected ? 'true' : 'false');
    setAttr(li, 'data-selected', item.selected ? '' : null);
    setText(qs(li, '.fam-name'), app.name || app.id);
    setText(qs(li, '.fam-summary'), app.summary || '');
    setAttr(qs(li, '.fam-summary'), 'title', app.summary || null);
    setText(qs(li, '.fam-kind'), app.kind || '');
    setText(qs(li, '.fam-licence'), app.licence || F.noLicence);
    const verdict = qs(li, '.fam-verdict');
    setText(verdict, right ? F.verdict[right.verdict] : F.verdictNone);
    setAttr(verdict, 'data-verdict', right ? right.verdict : null);
    setAttr(verdict, 'title', right ? right.reason : F.verdictNoneTitle);
    paintOffers(li, app.offers);
    const pulled = qs(li, '.fam-pulled');
    setText(pulled, app.source ? app.source.tag : F.notPulled);
    setAttr(pulled, 'data-on', app.source ? 'yes' : null);
    setAttr(btn, 'aria-label', F.rowLabel(app.name || app.id, app.licence || F.noLicence, right ? F.verdict[right.verdict] : F.verdictNone));
  },
};

export const sourceRow: KeyedSpec<Source> = {
  key: (s) => s.app,
  create() {
    const li = document.createElement('li');
    li.className = 'fam-src';
    li.innerHTML = `<span class="fam-src-name"></span><span class="fam-src-ref mono"></span><span class="fam-src-by"></span><span class="fam-src-when"></span>`;
    return li;
  },
  update(li, s) {
    setText(qs(li, '.fam-src-name'), s.name || s.app);
    const ref = qs(li, '.fam-src-ref');
    setText(ref, F.refAt(s.tag || '', shortCommit(s.commit)));
    setAttr(ref, 'title', s.commit || null);
    const by = qs(li, '.fam-src-by');
    setText(by, F.by(s.by, s.origin));
    setAttr(by, 'title', s.origin || null);
    const when = qs(li, '.fam-src-when');
    setText(when, s.fetched_at ? ago(s.fetched_at) : '');
    setAttr(when, 'title', s.fetched_at ? new Date(s.fetched_at).toLocaleString() : null);
    setAttr(li, 'data-missing', s.present ? null : '');
  },
};

export function headHtml(): string {
  return `<div class="fam-cols" aria-hidden="true"><span>${esc(F.colApp)}</span><span>${esc(F.colKind)}</span><span>${esc(F.colLicence)}</span><span>${esc(F.colVerdict)}</span><span>${esc(F.colOffers)}</span><span>${esc(F.colSource)}</span></div>`;
}
