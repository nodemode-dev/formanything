import { qs, setAttr, setText } from './dom';
import { checkEngine, engineAddress, watchEngine, type EngineStatus } from '../engine';
import { VERSION } from '../version';

function engineLabel(s: EngineStatus): string {
  if (s.state === 'up') return `Engine ${s.version}`;
  if (s.state === 'down') return 'Engine not reachable';
  return 'Engine starting';
}

function paint(s: EngineStatus): void {
  const item = qs(document, '[data-status="engine"]');
  setAttr(item, 'data-state', s.state);
  setText(item.querySelector('.label'), engineLabel(s));
  setAttr(item, 'title', s.state === 'down' ? `${s.detail} Click to check again.` : 'Click to check again.');
}

export function mountStatusBar(): void {
  setText(qs(document, '[data-status="address"]'), engineAddress());
  setText(qs(document, '[data-status="version"]'), `FormAnything ${VERSION}`);
  qs(document, '[data-status="engine"]').addEventListener('click', () => void checkEngine());
  watchEngine(paint);
}
