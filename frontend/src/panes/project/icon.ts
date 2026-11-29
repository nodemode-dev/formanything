import './icon.css';
import { errorText, esc, inDesktop, qs, setAttr, setText } from '../../shell';
import type { Project, ShellContext } from '../../shell';

interface IconState {
  id: string;
  set: boolean;
  stand_in: boolean;
  said: string;
  accent: string;
  small: string;
  folder: string;
  made: string;
  packages: boolean;
  least: number;
}

const I = {
  title: 'Icon',
  lead: 'The mark people see in the Dock, the taskbar and the app list. The desktop steps of Build need one. FormAnything never draws or borrows art for it: the image is yours.',
  none: 'Choose a project to see its icon.',
  reading: 'Reading the icon...',
  own: 'Your own image is set.',
  noIcon: 'No icon yet. Build\'s desktop steps cannot start without one: choose your own image, or use a plain square for now.',
  standIn: 'A plain square in the app\'s accent colour, a stand-in until you choose your own image.',
  noPackages: 'The app\'s window packages are not installed yet, and they hold the tool that makes the icon set. Run Build\'s Install step first.',
  pathLabel: 'Image',
  pathHint: 'Full path of a square PNG, at least 1024 pixels',
  choose: 'Choose an image',
  plain: 'Use a plain square for now',
  chooseSays: 'Choose an image: your own PNG, square, at least 1024 pixels; the app\'s Tauri icon tool makes every size from it.',
  plainSays: (colour: string) => `The plain square is flat ${colour}, so the desktop steps can run; Project and Submit call it the stand-in.`,
  typePath: 'Type the full path of your PNG first, such as /Users/you/Pictures/formdemo-icon.png.',
  working: 'Making the icon set with the app\'s own Tauri icon tool...',
  done: (ran: string) => `Made the icon set under src-tauri/icons. Ran: ${ran}`,
  panel: 'Choose the app\'s icon',
  alt: (name: string) => `${name}'s icon`,
};
const TOOL_WAIT_MS = 200000;
const GLYPH ='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M3.5 16l5-5 4 4 2.5-2.5 5.5 5.5"/><circle cx="15.5" cy="8.5" r="1.6"/></svg>';

async function pickPng(): Promise<string | null> {
  if (!inDesktop()) return null;
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    const picked = await invoke<string | string[] | null>('plugin:dialog|open', {
      options: { directory: false, multiple: false, title: I.panel, filters: [{ name: 'PNG', extensions: ['png'] }] },
    });
    const path = Array.isArray(picked) ? picked[0] : picked;
    return typeof path === 'string' && path ? path : null;
  } catch {
    return null;
  }
}

export function mountIconCard(pane: HTMLElement, ctx: ShellContext): void {
  const card = document.createElement('section');
  card.className = 'card project-icon';
  setAttr(card, 'aria-labelledby', 'project-icon-title');
  card.innerHTML = `
    <div class="card-head"><span class="project-icon-glyph">${GLYPH}</span><h2 id="project-icon-title">${esc(I.title)}</h2></div>
    <p class="muted project-icon-lead">${esc(I.lead)}</p>
    <div class="project-icon-body">
      <div class="project-icon-preview" data-state="none"><img alt="" width="64" height="64" hidden></div>
      <div class="project-icon-text"><p class="project-icon-state">${esc(I.none)}</p><p class="project-icon-said"></p></div>
    </div>
    <div class="project-icon-acts">
      <label class="project-icon-path"><span class="sr-only">${esc(I.pathLabel)}</span><input class="input" type="text" spellcheck="false" autocomplete="off" placeholder="${esc(I.pathHint)}" disabled></label>
      <button class="btn" type="button" data-act="choose" disabled>${esc(I.choose)}</button>
      <button class="btn ghost" type="button" data-act="plain" disabled>${esc(I.plain)}</button>
    </div>
    <p class="project-icon-says"></p>
    <p class="project-icon-result" role="status"></p>`;
  const after = pane.querySelector('.project-identity');
  if (after) after.after(card);
  else pane.querySelector('.pane-page')?.append(card);

  const img = qs<HTMLImageElement>(card, 'img');
  const preview = qs(card, '.project-icon-preview');
  const input = qs<HTMLInputElement>(card, 'input');
  const chooseBtn = qs<HTMLButtonElement>(card, '[data-act="choose"]');
  const plainBtn = qs<HTMLButtonElement>(card, '[data-act="plain"]');
  const result = qs(card, '.project-icon-result');
  let shown: Project | null = null;
  let token = 0;
  let busy = false;

  function paint(st: IconState | null, p: Project | null): void {
    const ready = !!p && p.exists;
    input.disabled = !ready || busy;
    chooseBtn.disabled = !ready || busy;
    plainBtn.disabled = !ready || busy;
    setAttr(chooseBtn, 'aria-busy', busy ? 'true' : null);
    if (!st) {
      setText(qs(card, '.project-icon-state'), p ? I.reading : I.none);
      setText(qs(card, '.project-icon-said'), '');
      setText(qs(card, '.project-icon-says'), '');
      preview.dataset.state = 'none';
      img.hidden = true;
      return;
    }
    preview.dataset.state = st.set ? (st.stand_in ? 'stand-in' : 'own') : 'none';
    if (st.small && img.getAttribute('src') !== st.small) img.src = st.small;
    img.alt = I.alt(p?.name ?? st.id);
    img.hidden = !st.small;
    setText(qs(card, '.project-icon-state'), st.set ? (st.stand_in ? I.standIn : I.own) : I.noIcon);
    setText(qs(card, '.project-icon-said'), !st.packages ? I.noPackages : (st.set && st.stand_in) || st.said.includes('missing from') ? st.said : '');
    setText(qs(card, '.project-icon-says'), `${I.chooseSays} ${I.plainSays(st.accent)}`);
  }

  let last: IconState | null = null;
  async function read(p: Project | null): Promise<void> {
    const mine = ++token;
    if (!p || !p.exists) {
      last = null;
      paint(null, p);
      return;
    }
    try {
      const got = await ctx.engine.get<IconState>(`/api/projects/${encodeURIComponent(p.id)}/icon`);
      if (mine !== token) return;
      last = got;
      paint(got, p);
    } catch (err) {
      if (mine !== token) return;
      setText(result, errorText(err));
    }
  }

  async function act(path: string, body: Record<string, unknown>): Promise<void> {
    const p = shown;
    if (!p || busy) return;
    busy = true;
    paint(last, p);
    setText(result, I.working);
    try {
      const got = await ctx.engine.post<IconState & { ran?: string[] }>(`/api/projects/${encodeURIComponent(p.id)}/icon/${path}`, body, TOOL_WAIT_MS);
      last = got;
      setText(result, I.done((got.ran ?? []).join(' ')));
    } catch (err) {
      setText(result, errorText(err));
    } finally {
      busy = false;
      if (shown === p) paint(last, p);
    }
  }

  chooseBtn.addEventListener('click', async () => {
    let path = input.value.trim();
    if (!path) {
      const picked = await pickPng();
      if (picked) {
        input.value = picked;
        path = picked;
      }
    }
    if (!path) {
      setText(result, I.typePath);
      input.focus();
      return;
    }
    await act('choose', { path });
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') chooseBtn.click();
  });
  plainBtn.addEventListener('click', () => void act('plain', {}));

  ctx.projects.watch((s) => {
    const p = s.list.find((x) => x.id === s.currentId) ?? null;
    const changed = (p?.id ?? '') !== (shown?.id ?? '') || p?.exists !== shown?.exists;
    shown = p;
    if (!changed) return;
    setText(result, '');
    input.value = '';
    last = null;
    paint(null, p);
    void read(p);
  });
  ctx.live.on('icon', (event) => {
    const d = event.data as { id?: unknown } | null;
    if (shown && d?.id === shown.id) void read(shown);
  });
  ctx.live.on('build.ended', (event) => {
    const d = event.data as { id?: unknown } | null;
    if (shown && d?.id === shown.id && !busy) void read(shown);
  });
  ctx.live.on(ctx.live.opened, () => void read(shown));
}
