import { inDesktop } from './folder';

const ALLOWED = /^(https?:|mailto:)/i;

export async function openOutside(href: string): Promise<boolean> {
  if (!ALLOWED.test(href)) return false;
  if (inDesktop()) {
    try {
      const { invoke } = await import('@tauri-apps/api/core');
      await invoke('plugin:shell|open', { path: href });
      return true;
    } catch {
      return false;
    }
  }
  window.open(href, '_blank', 'noopener,noreferrer');
  return true;
}
