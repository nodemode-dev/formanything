import { esc, errorField, errorText, icon, listState, patchList, qs, S, setAttr, setText } from '../../shell';
import type { ShellContext } from '../../shell';
import { F } from './found';

const B = S.build;
const SAVE_WAIT_MS = 10000;
const LIMIT_ROWS = 3;

export interface Bundle {
  name: string;
  kind: string;
  bytes: number;
  path: string;
  present?: boolean;
}

export interface Rust {
  target_dir: string | null;
  target_from: string;
  jobs: number | null;
  jobs_from: string;
  bundles_in?: string[];
  prefix?: string | null;
}

export function size(bytes: number): string {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} kB`;
  if (bytes < 1024 ** 3) return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  return `${(bytes / 1024 ** 3).toFixed(2)} GB`;
}

function folderOf(path: string): string {
  const at = path.lastIndexOf('/');
  return at > 0 ? path.slice(0, at) : path;
}

export function desktopHtml(): string {
  return `
    <section class="card build-bundles" aria-labelledby="build-bundles-title">
      <div class="card-head">${icon('download')}<h2 id="build-bundles-title">${esc(B.bundles)}</h2>
        <span class="chip build-bundles-count">${esc(B.bundlesNone)}</span></div>
      <p class="muted build-bundles-lead">${esc(B.bundlesLead)}</p>
      <div class="build-bundle-head" aria-hidden="true"><span>${esc(B.bundleCols.name)}</span><span>${esc(B.bundleCols.kind)}</span><span>${esc(B.bundleCols.size)}</span></div>
      <div class="list build-bundle-list" data-state="empty" role="list" aria-labelledby="build-bundles-title">
        <div class="build-bundle-rows"></div>
        <div class="list-state"><span class="list-state-text">${esc(B.bundlesEmpty)}</span></div>
      </div>
      <form class="build-rust" novalidate>
        <div class="field build-rust-folder"><label for="build-rust-dir">${esc(B.rustFolder)}</label>
          <input id="build-rust-dir" class="input mono" type="text" autocomplete="off" spellcheck="false" placeholder="${esc(B.rustFolderHint)}"></div>
        <div class="field build-rust-jobs"><label for="build-rust-jobs">${esc(B.rustJobs)}</label>
          <input id="build-rust-jobs" class="input mono" type="number" min="0" max="256" step="1" inputmode="numeric" placeholder="${esc(B.rustJobsHint)}"></div>
        <button class="btn build-rust-save" type="submit">${icon('save')}<span>${esc(B.rustSave)}</span></button>
        <p class="note build-rust-said" data-tone="wait"><span class="note-glyph">${icon('folder')}</span><span class="note-text">${esc(B.rustNone)}</span></p>
      </form>
    </section>
    <section class="card build-limits" aria-labelledby="build-limits-title">
      <div class="card-head">${icon('shield')}<h2 id="build-limits-title">${esc(B.limitsTitle)}</h2></div>
      <ul class="build-limit-list">${Array.from({ length: LIMIT_ROWS }, () => '<li class="build-limit"></li>').join('')}</ul>
    </section>`;
}

export class Desktop {
  private el: HTMLElement;
  private ctx: ShellContext;
  private list: HTMLElement;
  private rows: HTMLElement;
  private dir: HTMLInputElement;
  private jobs: HTMLInputElement;
  private save: HTMLButtonElement;
  private edited = false;

  constructor(el: HTMLElement, ctx: ShellContext) {
    this.el = el;
    this.ctx = ctx;
    this.list = qs(el, '.build-bundle-list');
    this.rows = qs(el, '.build-bundle-rows');
    this.dir = qs<HTMLInputElement>(el, '#build-rust-dir');
    this.jobs = qs<HTMLInputElement>(el, '#build-rust-jobs');
    this.save = qs<HTMLButtonElement>(el, '.build-rust-save');
    const mark = () => {
      this.edited = true;
    };
    this.dir.addEventListener('input', mark);
    this.jobs.addEventListener('input', mark);
    qs(el, '.build-rust').addEventListener('submit', (ev) => {
      ev.preventDefault();
      void this.send();
    });
  }

  bundles(made: Bundle[] | null | undefined, building: boolean, found = false): void {
    const items = made ?? [];
    patchList(this.rows, items, {
      key: (b) => b.path,
      create: () => {
        const row = document.createElement('div');
        row.className = 'build-bundle';
        row.setAttribute('role', 'listitem');
        row.innerHTML = '<span class="build-bundle-name mono"></span><span class="build-bundle-kind"></span><span class="build-bundle-size mono"></span><span class="build-bundle-path mono"></span>';
        return row;
      },
      update: (row, b) => {
        setText(qs(row, '.build-bundle-name'), b.name);
        setText(qs(row, '.build-bundle-kind'), b.kind);
        const gone = b.present === false;
        setText(qs(row, '.build-bundle-size'), size(b.bytes));
        const where = qs(row, '.build-bundle-path');
        setText(where, gone ? B.bundleGone(folderOf(b.path)) : found ? F.bundleFound(folderOf(b.path)) : folderOf(b.path));
        setAttr(row, 'title', b.path);
        setAttr(row, 'data-gone', gone ? '' : null);
      },
    });
    const count = qs(this.el, '.build-bundles-count');
    setText(count, items.length ? (found ? F.bundlesFound(items.length) : B.bundlesCount(items.length)) : building ? B.bundlesBuilding : B.bundlesNone);
    setAttr(count, 'data-tone', items.length ? 'up' : building ? 'wait' : null);
    listState(this.list, items.length ? 'ready' : 'empty', building ? B.bundlesWait : B.bundlesEmpty);
  }

  limits(lines: string[] | null | undefined): void {
    const items = this.el.querySelectorAll<HTMLElement>('.build-limit');
    items.forEach((li, i) => setText(li, lines?.[i] ?? ''));
  }

  rust(r: Rust | null | undefined, force = false): void {
    if (!r) return;
    if (!this.edited || force) {
      const dir = r.target_from === 'chosen' ? (r.target_dir ?? '') : '';
      const jobs = r.jobs_from === 'chosen' && r.jobs ? String(r.jobs) : '';
      if (this.dir.value !== dir) this.dir.value = dir;
      if (this.jobs.value !== jobs) this.jobs.value = jobs;
      this.edited = false;
    }
    this.say(B.rustSaid(r.target_dir, r.target_from, r.jobs, r.prefix ?? null), 'wait');
  }

  private say(text: string, tone: string): void {
    const box = qs(this.el, '.build-rust-said');
    setAttr(box, 'data-tone', tone);
    setText(qs(box, '.note-text'), text);
  }

  private async send(): Promise<void> {
    const jobs = this.jobs.value.trim();
    setAttr(this.dir, 'aria-invalid', null);
    setAttr(this.jobs, 'aria-invalid', null);
    this.save.disabled = true;
    try {
      const got = await this.ctx.engine.post<{ rust: Rust }>('/api/build/options', { target_dir: this.dir.value.trim(), jobs: jobs ? Number(jobs) : 0 }, SAVE_WAIT_MS);
      this.rust(got.rust, true);
      this.say(`${B.rustSaved} ${B.rustSaid(got.rust.target_dir, got.rust.target_from, got.rust.jobs, null)}`, 'up');
    } catch (err) {
      const field = errorField(err);
      if (field === 'target_dir') setAttr(this.dir, 'aria-invalid', 'true');
      if (field === 'jobs') setAttr(this.jobs, 'aria-invalid', 'true');
      this.say(errorText(err), 'down');
    } finally {
      this.save.disabled = false;
    }
  }
}
