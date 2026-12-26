import { engine } from '../engine';
import { S } from '../strings';
import { ask, bridge } from './android';
import { errorText } from './format';
import type { Project } from './projects';
import { flashNote } from './topbar';

const COPY_WAIT_MS = 120000;
const NO_LIMIT = 0;
let busy = false;

export async function saveProjectCopy(p: Project): Promise<void> {
  const b = bridge();
  if (busy || !b) return;
  const C = S.commands;
  busy = true;
  try {
    const { path } = await engine.post<{ path: string }>(`/api/android/outbox/projects/${encodeURIComponent(p.id)}`, {}, COPY_WAIT_MS);
    const said = await ask((token) => b.saveFolder(token, path), NO_LIMIT);
    if (!said) return;
    const got = JSON.parse(said) as { files: number; of: number; name: string };
    flashNote(got.files === got.of ? C.copySaved(got.name || p.name) : C.copyPart(got.files, got.of, got.name || p.name));
  } catch (err) {
    flashNote(errorText(err));
  } finally {
    busy = false;
  }
}
