import { bootScale, readScale, UI_SCALE_EVENT } from './ui-scale';

const inDesktopShell = (): boolean => '__TAURI_INTERNALS__' in window;

function viewportZoom(scale: number): void {
  const want = inDesktopShell() || scale === 1 ? '' : String(scale);
  const root = document.documentElement;
  if (root.style.getPropertyValue('--fa-zoom') !== want) {
    if (want) root.style.setProperty('--fa-zoom', want);
    else root.style.removeProperty('--fa-zoom');
  }
}

bootScale();
viewportZoom(readScale());
document.addEventListener(UI_SCALE_EVENT, (ev) => viewportZoom((ev as CustomEvent<{ scale: number }>).detail.scale));
