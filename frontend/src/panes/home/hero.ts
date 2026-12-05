import { chooseFolder, errorText, esc, icon, inDesktop, qs, setAttr, setText, S } from '../../shell';
import type { ShellContext } from '../../shell';
import { FAMILY, familyArt } from './art';
import { HI } from './strings';

const H = S.home;
const LATE_MS = 300;

interface FamilyAnswer {
  count?: number;
  apps?: Array<{ kind?: unknown }>;
}

export function heroHtml(): string {
  return `
    <section class="hero home-start" data-product="formanything" aria-labelledby="home-start-title">
      <div class="home-start-copy">
        <div class="home-start-head"><h2 id="home-start-title">${esc(HI.heroTitle)}</h2><span class="hero-meta home-start-meta">${esc(HI.heroMeta(FAMILY.length, 0))}</span></div>
        <p>${esc(HI.heroText)}</p>
        <div class="home-start-apps" aria-hidden="true">${FAMILY.map((a) => `<span class="app-icon" title="${esc(a.name)}">${familyArt(a.id)}</span>`).join('')}</div>
      </div>
      <div class="hero-tree home-start-tree" aria-hidden="true">${HI.tree.map((line, i) => (i === 0 ? `<b>${esc(line)}</b>` : `<span>${esc(line)}</span>`)).join('')}</div>
      <div class="home-start-act">
        <button class="btn primary lg" type="button" data-act="idea">${icon('idea')}<span>${esc(HI.fromIdea)}</span></button>
        <button class="btn lg" type="button" data-act="new">${icon('new')}<span>${esc(HI.newApp)}</span></button>
        <button class="btn lg" type="button" data-act="folder" aria-controls="home-path-form">${icon('folder-open')}<span>${esc(HI.openFolder)}</span></button>
        <a class="home-start-link" href="#/docs" data-act="contract"><span>${esc(HI.contract)}</span>${icon('arrow')}</a>
      </div>
      <form class="home-path" id="home-path-form" novalidate hidden>
        <label for="home-path">${esc(HI.pathLabel)}</label>
        <div class="field-line">
          <input class="input mono" id="home-path" name="path" autocomplete="off" spellcheck="false" placeholder="${esc(H.pathPlaceholder)}" aria-describedby="home-path-hint home-path-error" />
          <button class="btn" type="submit" data-act="open">${esc(H.open)}</button>
        </div>
        <div class="field-hint" id="home-path-hint">${esc(HI.pathHint)}</div>
        <div class="field-error" id="home-path-error" role="status"></div>
      </form>
    </section>`;
}

export function mountHero(box: HTMLElement, ctx: ShellContext): () => void {
  const form = qs<HTMLFormElement>(box, '.home-path');
  const input = qs<HTMLInputElement>(box, '#home-path');
  const submit = qs<HTMLButtonElement>(form, '[data-act="open"]');
  const error = qs(box, '#home-path-error');
  const meta = qs(box, '.home-start-meta');
  let busy = false;

  function fail(text: string): void {
    setText(error, text);
    setAttr(input, 'aria-invalid', text ? 'true' : null);
  }

  function showPath(): void {
    if (form.hidden) form.hidden = false;
    input.focus();
  }

  async function openPath(path: string): Promise<void> {
    if (busy) return;
    if (!path) {
      fail(H.pathEmpty);
      showPath();
      return;
    }
    busy = true;
    setAttr(submit, 'aria-disabled', 'true');
    const late = window.setTimeout(() => setText(submit, H.opening), LATE_MS);
    fail('');
    try {
      await ctx.projects.open(path);
      input.value = '';
      form.hidden = true;
      ctx.openPane('project');
    } catch (err) {
      fail(errorText(err));
      showPath();
    } finally {
      window.clearTimeout(late);
      busy = false;
      setAttr(submit, 'aria-disabled', null);
      setText(submit, H.open);
    }
  }

  box.addEventListener('click', async (ev) => {
    const act = (ev.target as HTMLElement).closest<HTMLElement>('[data-act]');
    if (!act || !box.contains(act)) return;
    const what = act.dataset.act;
    if (what === 'new') ctx.openPane('new', { from: 'home' });
    else if (what === 'idea') {
      ctx.openPane('idea', { from: 'home' });
      requestAnimationFrame(() => document.querySelector<HTMLElement>('#idea-words')?.focus());
    } else if (what === 'contract') {
      ev.preventDefault();
      ctx.openPane('docs', { doc: 'contract', section: 'contract' });
    } else if (what === 'folder') {
      const typed = input.value.trim();
      if (typed && !form.hidden) return openPath(typed);
      if (!inDesktop()) return showPath();
      const choice = await chooseFolder(HI.openFolder);
      if (choice.kind === 'chosen') return openPath(choice.path);
      if (choice.kind === 'unavailable') showPath();
    }
  });

  form.addEventListener('submit', (ev) => {
    ev.preventDefault();
    void openPath(input.value.trim());
  });

  input.addEventListener('input', () => {
    if (error.textContent) fail('');
  });

  input.addEventListener('keydown', (ev) => {
    if (ev.key !== 'Escape' || busy) return;
    form.hidden = true;
    fail('');
    qs<HTMLElement>(box, '[data-act="folder"]').focus();
  });

  async function count(): Promise<void> {
    try {
      const got = await ctx.engine.get<FamilyAnswer>('/api/family?cached=true');
      const apps = Array.isArray(got.apps) ? got.apps : [];
      if (!apps.length) return;
      const kinds = new Set(apps.map((a) => a.kind).filter((k) => typeof k === 'string'));
      setText(meta, HI.heroMeta(apps.length, kinds.size));
    } catch {
      return;
    }
  }

  return ctx.engine.watch((s) => {
    if (s.state === 'up') void count();
  });
}
