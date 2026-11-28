import { chooseFolder, errorText, esc, icon, inDesktop, qs, setAttr, setText, S } from '../../shell';
import type { ShellContext } from '../../shell';
import { HI } from './strings';

const H = S.home;
const LATE_MS = 300;

export function mountStart(box: HTMLElement, ctx: ShellContext): void {
  const desktop = inDesktop();
  box.innerHTML = `
    <div class="card-head">${icon('new')}<h2 id="home-start">${esc(H.startTitle)}</h2></div>
    <p>${esc(HI.startText)}</p>
    <div class="btn-row">
      <button class="btn primary lg" type="button" data-act="idea">${icon('idea')}<span>${esc(HI.fromIdea)}</span></button>
      <button class="btn lg" type="button" data-act="new">${icon('plus')}<span>${esc(H.newApp)}</span></button>
      <button class="btn lg" type="button" data-act="folder">${icon('folder-open')}<span>${esc(H.openFolder)}</span></button>
    </div>
    <form class="field home-path" novalidate>
      <label for="home-path">${esc(H.pathLabel)}</label>
      <div class="field-line">
        <input class="input mono" id="home-path" name="path" autocomplete="off" spellcheck="false" placeholder="${esc(H.pathPlaceholder)}" aria-describedby="home-path-hint home-path-error" />
        <button class="btn" type="submit" data-act="open">${esc(H.open)}</button>
      </div>
      <div class="field-hint" id="home-path-hint">${esc(desktop ? H.pathHintDesktop : H.pathHintBrowser)}</div>
      <div class="field-error" id="home-path-error" role="status"></div>
    </form>`;

  const input = qs<HTMLInputElement>(box, '#home-path');
  const submit = qs<HTMLButtonElement>(box, '[data-act="open"]');
  const error = qs(box, '.field-error');
  let busy = false;

  function fail(text: string): void {
    setText(error, text);
    setAttr(input, 'aria-invalid', text ? 'true' : null);
  }

  async function openPath(path: string): Promise<void> {
    if (busy) return;
    if (!path) {
      fail(H.pathEmpty);
      input.focus();
      return;
    }
    busy = true;
    setAttr(submit, 'aria-disabled', 'true');
    const late = window.setTimeout(() => setText(submit, H.opening), LATE_MS);
    fail('');
    try {
      await ctx.projects.open(path);
      input.value = '';
      ctx.openPane('project');
    } catch (err) {
      fail(errorText(err));
      input.focus();
    } finally {
      window.clearTimeout(late);
      busy = false;
      setAttr(submit, 'aria-disabled', null);
      setText(submit, H.open);
    }
  }

  qs(box, '[data-act="new"]').addEventListener('click', () => ctx.openPane('new', { from: 'home' }));
  qs(box, '[data-act="idea"]').addEventListener('click', () => {
    ctx.openPane('idea', { from: 'home' });
    requestAnimationFrame(() => document.querySelector<HTMLElement>('#idea-words')?.focus());
  });

  qs(box, '[data-act="folder"]').addEventListener('click', async () => {
    const typed = input.value.trim();
    if (typed) return openPath(typed);
    const choice = await chooseFolder(H.openFolder);
    if (choice.kind === 'chosen') return openPath(choice.path);
    if (choice.kind === 'unavailable') input.focus();
  });

  qs<HTMLFormElement>(box, 'form').addEventListener('submit', (ev) => {
    ev.preventDefault();
    void openPath(input.value.trim());
  });

  input.addEventListener('input', () => {
    if (error.textContent) fail('');
  });
}
