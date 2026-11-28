import { errorText, esc, icon, qs, setAttr, setText, S } from '../../shell';
import type { PrefsSection } from './section';
import { flash } from './saved';
import { whenSeen } from './seen';

const P = S.prefs;
const ROWS = 6;
const LATE_MS = 300;

interface Usage {
  path: string;
  bytes: number;
  files: number;
  parts: { name: string; bytes: number; files: number }[];
  loose?: { bytes: number; files: number };
  partial: boolean;
  problem: string | null;
}

export function bytes(n: number): string {
  const units = ['bytes', 'kB', 'MB', 'GB', 'TB'];
  let v = n;
  let u = 0;
  while (v >= 1024 && u < units.length - 1) {
    v /= 1024;
    u++;
  }
  return u === 0 ? `${v} ${units[0]}` : `${v < 10 ? v.toFixed(1) : Math.round(v)} ${units[u]}`;
}

export const data: PrefsSection = {
  id: 'data',
  html: () => `
    <div class="card-head">${icon('folder')}<h2 id="prefs-data">${esc(P.dataTitle)}</h2><span class="prefs-saved" role="status"></span></div>
    <p>${esc(P.dataText)}</p>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.folder)}</span>
      <div class="prefs-control field-line">
        <input class="input mono" type="text" readonly data-field="path" value="" aria-label="${esc(P.folder)}">
        <button class="btn" type="button" data-act="copy">${icon('copy')}<span>${esc(P.copy)}</span></button>
      </div>
    </div>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.size)}</span>
      <div class="prefs-control prefs-size">
        <span class="prefs-total" data-field="total">${esc(S.common.notKnown)}</span>
        <button class="btn" type="button" data-act="measure">${esc(P.measure)}</button>
      </div>
      <p class="prefs-hint" data-field="size-note"></p>
    </div>
    <ol class="prefs-parts" aria-label="${esc(P.size)}">${Array.from({ length: ROWS }, () => '<li><span class="name"></span><span class="bytes"></span></li>').join('')}</ol>`,
  mount(box, ctx) {
    const saved = qs(box, '.prefs-saved');
    const path = qs<HTMLInputElement>(box, '[data-field="path"]');
    const total = qs(box, '[data-field="total"]');
    const note = qs(box, '[data-field="size-note"]');
    const measure = qs<HTMLButtonElement>(box, '[data-act="measure"]');
    const rows = Array.from(box.querySelectorAll<HTMLElement>('.prefs-parts li'));
    let busy = false;

    const paintParts = (u: Usage) => {
      const list = [...u.parts];
      if (u.loose?.files) list.push({ name: P.loose, bytes: u.loose.bytes, files: u.loose.files });
      const shown = list.length > ROWS ? list.slice(0, ROWS - 1) : list;
      const rest = list.slice(shown.length);
      if (rest.length) shown.push({ name: `+ ${rest.length}`, bytes: rest.reduce((n, p) => n + p.bytes, 0), files: rest.reduce((n, p) => n + p.files, 0) });
      rows.forEach((li, i) => {
        const part = shown[i];
        setText(qs(li, '.name'), part?.name ?? '');
        setAttr(qs(li, '.name'), 'title', part?.name || null);
        setText(qs(li, '.bytes'), part ? bytes(part.bytes) : '');
        setAttr(li, 'data-empty', part ? null : '');
      });
    };

    const run = async () => {
      if (busy) return;
      busy = true;
      setAttr(measure, 'aria-disabled', 'true');
      const late = window.setTimeout(() => setText(total, P.measuring), LATE_MS);
      try {
        const u = await ctx.engine.get<Usage>('/api/prefs/data', 15000);
        window.clearTimeout(late);
        if (path.value !== u.path) path.value = u.path;
        setAttr(path, 'title', u.path || null);
        setText(total, u.problem ? S.common.none : P.total(bytes(u.bytes), u.files));
        setText(note, u.problem ?? (u.partial ? P.partial : ''));
        paintParts(u);
      } catch (err) {
        window.clearTimeout(late);
        setText(total, S.common.notKnown);
        setText(note, errorText(err));
      } finally {
        busy = false;
        setAttr(measure, 'aria-disabled', null);
      }
    };

    measure.addEventListener('click', () => void run());
    qs(box, '[data-act="copy"]').addEventListener('click', () => {
      if (!path.value) return;
      void navigator.clipboard?.writeText(path.value).then(
        () => flash(saved, P.copied, 2000),
        () => {
          path.select();
          flash(saved, '');
        },
      );
    });
    const offSettings = ctx.settings.watch((st) => {
      if (st.values?.home && !path.value) path.value = st.values.home;
    });
    const offSeen = whenSeen(box, ctx, run);
    return () => {
      offSettings();
      offSeen();
    };
  },
};
