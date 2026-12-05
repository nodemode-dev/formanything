import { qs, setAttr, setText } from '../../shell';
import type { KeyedSpec } from '../../shell';
import { Q } from './strings';
import type { SpecRead } from './types';

type Cited = SpecRead['sources'][number];
type Taken = SpecRead['borrowed'][number];

function item(cls: string): HTMLElement {
  const li = document.createElement('li');
  li.className = `spec-ref ${cls}`;
  li.innerHTML = '<span class="spec-ref-name"></span><span class="spec-ref-meta"></span>';
  return li;
}

export const citedRow: KeyedSpec<Cited> = {
  key: (s) => s.source,
  create: () => item('spec-cite-row'),
  update: (li, s) => {
    const name = qs(li, '.spec-ref-name');
    setText(name, s.source);
    setAttr(name, 'title', s.text || s.source);
    const meta = [s.read ? Q.read(s.read) : '', s.established ? Q.established(s.established) : ''].filter(Boolean).join(' · ');
    const m = qs(li, '.spec-ref-meta');
    setText(m, meta);
    setAttr(m, 'title', meta || null);
  },
};

export const takenRow: KeyedSpec<Taken> = {
  key: (b) => `${b.part}|${b.repository ?? ''}|${b.path ?? ''}`,
  create: () => item('spec-take-row'),
  update: (li, b) => {
    const name = qs(li, '.spec-ref-name');
    setText(name, b.part);
    setAttr(name, 'title', b.part);
    const meta = [Q.from(b.repository ?? '', b.path ?? ''), b.licence ?? '', b.used_for ? Q.usedFor(b.used_for) : ''].filter(Boolean).join(' · ');
    const m = qs(li, '.spec-ref-meta');
    setText(m, meta);
    setAttr(m, 'title', meta || null);
  },
};
