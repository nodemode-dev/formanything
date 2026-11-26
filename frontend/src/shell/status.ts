import { qs, setAttr, setText } from './dom';
import { checkEngine, engineAddress, watchEngine, type EngineStatus } from '../engine';
import { VERSION } from '../version';
import { S } from '../strings';

function engineLabel(s: EngineStatus): string {
  if (s.state === 'up') return S.shell.engineUp(s.version);
  if (s.state === 'down') return S.shell.engineDown;
  return S.shell.engineWait;
}

function paint(s: EngineStatus): void {
  const item = qs(document, '[data-status="engine"]');
  setAttr(item, 'data-state', s.state);
  setText(item.querySelector('.label'), engineLabel(s));
  setAttr(item, 'title', s.state === 'down' ? `${s.detail} ${S.shell.checkAgain}` : S.shell.checkAgain);
}

export function mountStatusBar(): void {
  setText(qs(document, '[data-status="address"]'), engineAddress());
  setText(qs(document, '[data-status="version"]'), S.shell.product(VERSION));
  qs(document, '[data-status="engine"]').addEventListener('click', () => void checkEngine());
  watchEngine(paint);
}
