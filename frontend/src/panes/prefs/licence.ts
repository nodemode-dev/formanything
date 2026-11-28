import { errorText, esc, icon, qs, setAttr, setText, S } from '../../shell';
import type { SettingsState } from '../../shell';
import type { PrefsSection } from './section';
import { flash, soon } from './saved';

const P = S.prefs;
const OTHER = '__other';

interface Choices {
  licences: { id?: unknown }[];
}

export const licence: PrefsSection = {
  id: 'licence',
  html: () => `
    <div class="card-head">${icon('contract')}<h2 id="prefs-licence">${esc(P.newTitle)}</h2><span class="prefs-saved" role="status"></span></div>
    <div class="prefs-row">
      <label class="prefs-label" for="prefs-licence-pick">${esc(P.licence)}</label>
      <div class="prefs-control prefs-licence">
        <select class="input prefs-select" id="prefs-licence-pick" aria-describedby="prefs-licence-hint"><option value="" disabled selected>${esc(S.common.notKnown)}</option><option value="${OTHER}">${esc(P.other)}</option></select>
        <input class="input mono prefs-other" type="text" aria-label="${esc(P.otherLabel)}" placeholder="${esc(P.otherPlaceholder)}" autocomplete="off" spellcheck="false" disabled>
      </div>
      <div class="prefs-hint prefs-licence-text">
        <p id="prefs-licence-hint">${esc(P.licenceHint)}</p>
        <p class="field-error" role="status"></p>
        <p class="prefs-note"></p>
      </div>
    </div>`,
  mount(box, ctx) {
    const saved = qs(box, '.prefs-saved');
    const select = qs<HTMLSelectElement>(box, 'select');
    const other = qs<HTMLInputElement>(box, '.prefs-other');
    const error = qs(box, '.field-error');
    const note = qs(box, '.prefs-note');
    let listed: string[] = [];
    let current = '';

    const fail = (text: string) => {
      setText(error, text);
      setAttr(error, 'title', text || null);
      setAttr(other, 'aria-invalid', text ? 'true' : null);
    };

    const fill = (names: string[]) => {
      if (names.join('\n') === listed.join('\n')) return;
      listed = names;
      const keep = new Set([...names, OTHER]);
      for (const opt of Array.from(select.options)) if (!keep.has(opt.value)) opt.remove();
      const last = select.querySelector(`option[value="${OTHER}"]`);
      for (const name of names) {
        if (select.querySelector(`option[value="${CSS.escape(name)}"]`)) continue;
        const opt = document.createElement('option');
        opt.value = name;
        opt.textContent = name;
        select.insertBefore(opt, last);
      }
    };

    const paint = (st: SettingsState) => {
      const v = st.values;
      if (!v || !listed.length) return;
      current = v.licence;
      const known = listed.includes(current);
      if (document.activeElement !== other) {
        select.value = known ? current : OTHER;
        other.disabled = known;
        other.value = known ? '' : current;
      }
      setText(note, v.licence_note ?? '');
      setAttr(note, 'title', v.licence_note);
    };

    const save = (value: string) => {
      if (!value || value === current) return;
      fail('');
      soon(saved, P.saving);
      ctx.settings.set({ licence: value }).then(
        () => flash(saved, P.saved, 2500),
        (err: unknown) => {
          flash(saved, '');
          fail(errorText(err));
        },
      );
    };

    select.addEventListener('change', () => {
      if (select.value === OTHER) {
        other.disabled = false;
        other.focus();
        return;
      }
      other.disabled = true;
      other.value = '';
      save(select.value);
    });
    other.addEventListener('keydown', (ev) => {
      if (ev.key !== 'Enter') return;
      ev.preventDefault();
      save(other.value.trim());
    });
    other.addEventListener('change', () => save(other.value.trim()));
    other.addEventListener('input', () => fail(''));

    let asked = false;
    const offEngine = ctx.engine.watch((s) => {
      if (s.state !== 'up' || asked) return;
      asked = true;
      void ctx.engine.get<Choices>('/api/new/licences').then(
        (c) => {
          fill(Array.isArray(c?.licences) ? c.licences.map((x) => x?.id).filter((x): x is string => typeof x === 'string') : []);
          paint(ctx.settings.state());
        },
        () => {
          asked = false;
        },
      );
    });
    const offSettings = ctx.settings.watch(paint);
    return () => {
      offEngine();
      offSettings();
    };
  },
};
