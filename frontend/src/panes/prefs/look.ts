import { errorText, esc, icon, qs, setAttr, setText, setTheme, S } from '../../shell';
import { currentAccent, currentTheme, setAccent, SPECTRUM, THEMES } from '../../shell/theme';
import type { DockSide } from '../../shell';
import { onSeg, pick, seg } from './section';
import type { PrefsSection } from './section';
import { flash, soon } from './saved';
import { DOCK_RIGHT_MIN as RIGHT_MIN } from '../../dock-adapter';
import { desktopEntry, setDesktopEntry, watchDesktopEntry } from '../../shell/desktop-entry';
import type { DesktopEntryStatus } from '../../shell/desktop-entry';
import { titlebarMode, useDesktopTitlebar } from '../../shell/titlebar';
import { readScale, setScale, syncScale, UI_SCALE_EVENT, UI_SCALE_MAX, UI_SCALE_MIN, UI_SCALE_PRESETS } from '../../shell/ui-scale';

const P = S.prefs;
const BAR = {
  label: 'Titlebar',
  toggle: "Use the desktop's titlebar",
  hint: "FormAnything draws its own titlebar with the menus in it. On, the desktop's own titlebar comes back and the menus sit in the row under it.",
};
const SIZES: Record<string, string> = Object.fromEntries(UI_SCALE_PRESETS.map((v) => [String(v), `${Math.round(v * 100)}%`]));

export const look: PrefsSection = {
  id: 'look',
  html: () => `
    <div class="card-head">${icon('sun')}<h2 id="prefs-look">${esc(P.lookTitle)}</h2><span class="prefs-saved" role="status"></span></div>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.theme)}</span>
      <select class="input prefs-control prefs-theme" data-field="theme" aria-label="${esc(P.theme)}" aria-describedby="prefs-theme-hint">${THEMES.map((t) => `<option value="${esc(t.id)}">${esc(t.light ? `${t.label} (${P.lightWord})` : t.label)}</option>`).join('')}</select>
      <p class="prefs-hint" id="prefs-theme-hint">${esc(P.themeHint)}</p>
    </div>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.accent)}</span>
      <div class="prefs-accent"><button class="btn prefs-spectrum" type="button" data-field="spectrum" aria-pressed="false"><span class="prefs-spectrum-mark" aria-hidden="true"></span>${esc(P.spectrum)}</button><label class="prefs-accent-pick"><input type="color" data-field="accent" aria-label="${esc(P.accentPick)}"><span>${esc(P.accentOwn)}</span></label></div>
      <p class="prefs-hint" id="prefs-accent-hint">${esc(P.accentHint)}</p>
    </div>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.scale)}</span>
      <div class="prefs-size">${seg('scale', P.scale, SIZES, 'prefs-size-hint')}<label class="prefs-size-custom"><input class="input" type="number" min="50" max="200" step="10" inputmode="numeric" data-field="scale" aria-label="${esc(P.sizeCustom)}"><span aria-hidden="true">%</span></label></div>
      <p class="prefs-hint" id="prefs-size-hint">${esc(P.sizeHint)}</p>
    </div>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.dock)}</span>
      ${seg('dock', P.dock, P.sides, 'prefs-dock-hint')}
      <p class="prefs-hint" id="prefs-dock-hint" data-field="dock-hint"></p>
    </div>
    <div class="prefs-row" data-field="entry-row" hidden>
      <span class="prefs-label">${esc(S.desktopEntry.label)}</span>
      <label class="prefs-check"><input type="checkbox" data-field="entry" aria-describedby="prefs-entry-hint"> ${esc(S.desktopEntry.toggle)}</label>
      <p class="prefs-hint" id="prefs-entry-hint">${esc(S.desktopEntry.hint)}</p>
    </div>
    <div class="prefs-row" data-field="bar-row" hidden>
      <span class="prefs-label">${esc(BAR.label)}</span>
      <label class="prefs-check"><input type="checkbox" data-field="bar" aria-describedby="prefs-bar-hint"> ${esc(BAR.toggle)}</label>
      <p class="prefs-hint" id="prefs-bar-hint">${esc(BAR.hint)}</p>
    </div>`,
  mount(box, ctx) {
    const saved = qs(box, '.prefs-saved');
    const hint = qs(box, '[data-field="dock-hint"]');
    const right = qs<HTMLButtonElement>(box, '[data-seg="dock"] [data-value="right"]');

    const themeBox = qs<HTMLSelectElement>(box, '[data-field="theme"]');
    const spectrum = qs<HTMLButtonElement>(box, '[data-field="spectrum"]');
    const own = qs<HTMLInputElement>(box, '[data-field="accent"]');
    const paintTheme = () => {
      const id = currentTheme();
      if (themeBox.value !== id) themeBox.value = id;
      const accent = currentAccent();
      setAttr(spectrum, 'aria-pressed', String(accent === SPECTRUM));
      const shown = accent === SPECTRUM ? '#8366fe' : accent;
      if (own.value !== shown) own.value = shown;
    };
    const keep = (patch: { theme?: string; accent?: string }) => {
      soon(saved, P.saving);
      ctx.settings.set(patch).then(
        () => flash(saved, P.saved, 2500),
        (err: unknown) => flash(saved, errorText(err), 6000, true),
      );
    };
    themeBox.addEventListener('change', () => {
      setTheme(themeBox.value, false);
      keep({ theme: themeBox.value });
    });
    spectrum.addEventListener('click', () => {
      setAccent(SPECTRUM, false);
      paintTheme();
      keep({ accent: SPECTRUM });
    });
    own.addEventListener('change', () => {
      setAccent(own.value, false);
      paintTheme();
      keep({ accent: own.value.toLowerCase() });
    });
    const paintDock = () => {
      const stored = ctx.dock.storedSide();
      const fits = ctx.dock.canRight();
      pick(box, 'dock', fits ? stored : 'bottom');
      right.disabled = !fits;
      setAttr(right, 'title', fits ? null : P.dockNarrow(RIGHT_MIN, false));
      const text = fits ? P.dockHint(ctx.dock.chord()) : P.dockNarrow(RIGHT_MIN, stored === 'right');
      setText(hint, text);
      setAttr(hint, 'title', text);
    };

    onSeg(box, 'dock', (value) => {
      ctx.dock.setSide(value as DockSide);
      paintDock();
      flash(saved, P.saved, 2500);
    });

    const custom = qs<HTMLInputElement>(box, '[data-field="scale"]');
    const paintScale = () => {
      const scale = readScale();
      pick(box, 'scale', String(UI_SCALE_PRESETS.find((v) => Math.abs(v - scale) < 0.001) ?? ''));
      const shown = String(Math.round(scale * 100));
      if (custom.value !== shown && document.activeElement !== custom) custom.value = shown;
    };
    const scaled = (value: number) => {
      void setScale(value).then(() => flash(saved, P.saved, 2500), (err: unknown) => flash(saved, errorText(err), 6000, true));
    };
    onSeg(box, 'scale', (value) => scaled(Number(value)));
    custom.addEventListener('change', () => {
      const n = Number(custom.value);
      if (!Number.isFinite(n)) return paintScale();
      scaled(Math.min(UI_SCALE_MAX, Math.max(UI_SCALE_MIN, n / 100)));
    });
    document.addEventListener(UI_SCALE_EVENT, paintScale);
    void syncScale().then(paintScale);
    paintScale();

    const entryRow = qs(box, '[data-field="entry-row"]');
    const entry = qs<HTMLInputElement>(box, '[data-field="entry"]');
    const paintEntry = (s: DesktopEntryStatus) => {
      if (entryRow.hidden === s.appimage) entryRow.hidden = !s.appimage;
      if (entry.checked !== s.enabled) entry.checked = s.enabled;
    };
    entry.addEventListener('change', () => {
      soon(saved, P.saving);
      setDesktopEntry(entry.checked).then(
        () => flash(saved, P.saved, 2500),
        (err: unknown) => flash(saved, errorText(err), 6000, true),
      );
    });
    const offEntry = watchDesktopEntry(paintEntry);
    paintEntry(desktopEntry());

    const watcher = new MutationObserver(paintTheme);
    watcher.observe(document.documentElement, { attributes: true, attributeFilter: ['data-profile', 'data-accent', 'style'] });
    const offDock = ctx.dock.watch(paintDock);
    window.addEventListener('resize', paintDock);
    paintTheme();
    paintDock();
    const barRow = qs(box, '[data-field="bar-row"]');
    const bar = qs<HTMLInputElement>(box, '[data-field="bar"]');
    if (titlebarMode() === 'own' || titlebarMode() === 'desktop') {
      void import('@tauri-apps/api/core').then(({ invoke }) => invoke<{ desktop: boolean; setting: boolean }>('titlebar_get')).then((t) => {
        barRow.hidden = !t.setting;
        bar.checked = t.desktop;
      }, () => undefined);
    }
    bar.addEventListener('change', () => {
      useDesktopTitlebar(bar.checked).then(
        () => flash(saved, P.saved, 2000),
        (err: unknown) => {
          bar.checked = !bar.checked;
          flash(saved, errorText(err), 4000, true);
        },
      );
    });
    return () => {
      watcher.disconnect();
      document.removeEventListener(UI_SCALE_EVENT, paintScale);
      offEntry();
      offDock();
      window.removeEventListener('resize', paintDock);
    };
  },
};
