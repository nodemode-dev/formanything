import { errorText, esc, icon, qs, setAttr, setText, setTheme, themeMode, S } from '../../shell';
import type { DockSide } from '../../shell';
import { onSeg, pick, seg } from './section';
import type { PrefsSection } from './section';
import { flash, soon } from './saved';
import { DOCK_RIGHT_MIN as RIGHT_MIN } from '../../dock-adapter';

const P = S.prefs;

export const look: PrefsSection = {
  id: 'look',
  html: () => `
    <div class="card-head">${icon('sun')}<h2 id="prefs-look">${esc(P.lookTitle)}</h2><span class="prefs-saved" role="status"></span></div>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.theme)}</span>
      ${seg('theme', P.theme, P.themes, 'prefs-theme-hint')}
      <p class="prefs-hint" id="prefs-theme-hint">${esc(P.themeHint)}</p>
    </div>
    <div class="prefs-row">
      <span class="prefs-label">${esc(P.dock)}</span>
      ${seg('dock', P.dock, P.sides, 'prefs-dock-hint')}
      <p class="prefs-hint" id="prefs-dock-hint" data-field="dock-hint"></p>
    </div>`,
  mount(box, ctx) {
    const saved = qs(box, '.prefs-saved');
    const hint = qs(box, '[data-field="dock-hint"]');
    const right = qs<HTMLButtonElement>(box, '[data-seg="dock"] [data-value="right"]');

    const paintTheme = () => pick(box, 'theme', themeMode());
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

    onSeg(box, 'theme', (value) => {
      if (value !== 'dark' && value !== 'light') return;
      setTheme(value, false);
      soon(saved, P.saving);
      ctx.settings.set({ theme: value }).then(
        () => flash(saved, P.saved, 2500),
        (err: unknown) => flash(saved, errorText(err), 6000, true),
      );
    });
    onSeg(box, 'dock', (value) => {
      ctx.dock.setSide(value as DockSide);
      paintDock();
      flash(saved, P.saved, 2500);
    });

    const watcher = new MutationObserver(paintTheme);
    watcher.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    const offDock = ctx.dock.watch(paintDock);
    window.addEventListener('resize', paintDock);
    paintTheme();
    paintDock();
    return () => {
      watcher.disconnect();
      offDock();
      window.removeEventListener('resize', paintDock);
    };
  },
};
