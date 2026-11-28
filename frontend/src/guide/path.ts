import { setAttr } from '../shell';
import { G } from './strings';

export function pathLead(lead: HTMLElement): () => void {
  lead.classList.add('fa-path-lead');
  setAttr(lead, 'role', 'button');
  setAttr(lead, 'tabindex', '0');
  setAttr(lead, 'aria-expanded', 'false');
  setAttr(lead, 'aria-label', null);
  const flip = (e?: Event): void => {
    if (e?.type === 'click' && (window.getSelection()?.toString() ?? '') !== '') return;
    const full = lead.getAttribute('aria-expanded') !== 'true';
    setAttr(lead, 'aria-expanded', full ? 'true' : 'false');
    setAttr(lead, 'data-full', full ? '' : null);
    setAttr(lead, 'aria-description', full ? G.folderShut : G.folderOpen);
  };
  const key = (e: KeyboardEvent): void => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    e.preventDefault();
    flip();
  };
  setAttr(lead, 'aria-description', G.folderOpen);
  lead.addEventListener('click', flip);
  lead.addEventListener('keydown', key);
  return () => {
    lead.removeEventListener('click', flip);
    lead.removeEventListener('keydown', key);
  };
}
