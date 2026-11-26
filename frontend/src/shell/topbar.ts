import { qs, setHtml } from './dom';
import { mark } from '../icons';

export function mountTopBar(goHome: () => void): void {
  setHtml(qs(document, '.fa-brand-mark'), mark());
  qs(document, '[data-action="home"]').addEventListener('click', goHome);
}
