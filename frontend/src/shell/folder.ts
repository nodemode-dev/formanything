export function inDesktop(): boolean {
  return '__TAURI_INTERNALS__' in window;
}

export type FolderChoice = { kind: 'chosen'; path: string } | { kind: 'cancelled' } | { kind: 'unavailable' };

export async function chooseFolder(title: string): Promise<FolderChoice> {
  if (!inDesktop()) return { kind: 'unavailable' };
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    const picked = await invoke<string | string[] | null>('plugin:dialog|open', {
      options: { directory: true, multiple: false, title },
    });
    const path = Array.isArray(picked) ? picked[0] : picked;
    return typeof path === 'string' && path ? { kind: 'chosen', path } : { kind: 'cancelled' };
  } catch {
    return { kind: 'unavailable' };
  }
}
