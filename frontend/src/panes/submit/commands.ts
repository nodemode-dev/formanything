import { esc, icon, qs, S, setAttr, setText } from '../../shell';
import { COMMAND_SLOTS } from './types';
import type { CommandStep } from './types';

const T = () => S.submit;

export function commandsHtml(): string {
  return Array.from(
    { length: COMMAND_SLOTS },
    (_, i) => `<li class="sub-cmd" data-slot="${i}" data-empty>
      <span class="sub-cmd-num">${i + 1}</span>
      <span class="sub-cmd-text"><code class="sub-cmd-code"></code><span class="sub-cmd-note"></span></span>
      <span class="sub-cmd-copies">
        <button class="btn ghost sub-copy" type="button" data-what="command" disabled>${icon('copy')}<span class="sub-copy-label">${esc(T().copy)}</span></button>
        <button class="btn ghost sub-copy" type="button" data-what="gh" disabled>${icon('copy')}<span class="sub-copy-label">${esc(T().copyGh)}</span></button>
      </span>
    </li>`,
  ).join('');
}

export function paintCommand(li: HTMLElement, step: CommandStep | undefined): void {
  setAttr(li, 'data-empty', step ? null : '');
  const code = qs(li, '.sub-cmd-code');
  setText(code, step?.command ?? '');
  setAttr(code, 'title', step?.command || null);
  const note = qs(li, '.sub-cmd-note');
  const said = step ? (step.gh ? `${step.note}${step.note ? ' ' : ''}${T().ghForm(step.gh)}` : step.note) : '';
  setText(note, said);
  setAttr(note, 'title', said || null);
  const [plain, gh] = Array.from(li.querySelectorAll<HTMLButtonElement>('.sub-copy'));
  plain.disabled = !step;
  gh.disabled = !step?.gh;
  setAttr(gh, 'data-off', step?.gh ? null : '');
  li.dataset.command = step?.command ?? '';
  li.dataset.gh = step?.gh ?? '';
}

export async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const area = document.createElement('textarea');
    area.value = text;
    area.className = 'sub-copy-scratch';
    area.setAttribute('readonly', '');
    document.body.append(area);
    area.select();
    let done = false;
    try {
      done = document.execCommand('copy');
    } catch {
      done = false;
    }
    area.remove();
    return done;
  }
}
