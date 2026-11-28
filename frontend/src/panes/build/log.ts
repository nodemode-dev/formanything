import { setAttr } from '../../shell';

const SCREEN_MAX = 4000;
const END_SLACK = 4;
const TAIL_ROWS = 300;
const SETTLE_MS = 400;

export class LogView {
  private box: HTMLElement;
  private body: HTMLElement;
  private jump: HTMLButtonElement;
  private key = '';
  private next = 0;
  private shown = 0;
  private kept: string[] = [];
  private held: string[] = [];
  private dropped = 0;
  private stale = false;
  private settleTimer = 0;
  onChange: () => void = () => undefined;

  constructor(box: HTMLElement, jump: HTMLButtonElement) {
    this.box = box;
    this.body = box.querySelector<HTMLElement>('.log-lines') ?? box;
    this.jump = jump;
    box.addEventListener('scroll', () => {
      if (!this.atEnd()) this.settle();
      this.paintJump();
    }, { passive: true });
    box.addEventListener('selectstart', () => this.settle());
    jump.addEventListener('click', () => this.toEnd());
  }

  get step(): string {
    return this.key;
  }

  get end(): number {
    return this.next;
  }

  get count(): number {
    return this.shown;
  }

  get start(): number {
    return this.next - this.shown - this.behind;
  }

  get behind(): number {
    return this.held.length + this.dropped;
  }

  atEnd(): boolean {
    return this.box.scrollTop + this.box.clientHeight >= this.box.scrollHeight - END_SLACK;
  }

  toEnd(): void {
    const lines = this.held;
    this.held = [];
    this.dropped = 0;
    this.take(lines);
    this.box.scrollTop = this.box.scrollHeight;
    this.paintJump();
    if (lines.length) this.onChange();
  }

  reset(key: string, from = 0): void {
    this.key = key;
    this.next = from;
    this.shown = 0;
    this.kept = [];
    this.held = [];
    this.dropped = 0;
    this.stale = false;
    window.clearTimeout(this.settleTimer);
    this.body.replaceChildren();
    this.box.scrollTop = 0;
    this.paintJump();
    this.onChange();
  }

  append(from: number, lines: readonly string[]): boolean {
    if (from > this.next) return false;
    const fresh = lines.slice(this.next - from);
    if (!fresh.length) return true;
    this.next += fresh.length;
    if (!this.held.length && this.atEnd()) {
      this.take(fresh);
      this.box.scrollTop = this.box.scrollHeight;
    } else {
      const room = this.held.length ? 0 : Math.max(0, SCREEN_MAX - this.shown);
      this.addRows(fresh.slice(0, room));
      this.hold(fresh.slice(room));
    }
    this.paintJump();
    this.onChange();
    return true;
  }

  text(): string {
    return [...this.kept, ...this.held].join('\n');
  }

  private take(lines: readonly string[]): void {
    const room = Math.max(0, SCREEN_MAX - this.shown);
    this.addRows(lines.slice(0, room));
    this.roll(lines.slice(room));
  }

  private addRows(lines: readonly string[]): void {
    if (!lines.length) return;
    const pack = document.createDocumentFragment();
    for (const line of lines) {
      const row = document.createElement('div');
      row.className = 'log-line';
      row.textContent = line || ' ';
      pack.append(row);
    }
    this.body.append(pack);
    this.shown += lines.length;
    this.kept.push(...lines);
  }

  private roll(lines: readonly string[]): void {
    if (!lines.length) return;
    this.kept = this.kept.concat(lines).slice(-this.shown);
    this.write(Math.max(0, this.kept.length - TAIL_ROWS));
    this.stale = this.kept.length > TAIL_ROWS;
    window.clearTimeout(this.settleTimer);
    if (this.stale) this.settleTimer = window.setTimeout(() => this.settle(), SETTLE_MS);
  }

  private settle(): void {
    if (!this.stale) return;
    this.stale = false;
    window.clearTimeout(this.settleTimer);
    this.write(0);
  }

  private write(from: number): void {
    const rows = this.body.children;
    for (let i = from; i < this.kept.length; i++) {
      const text = rows[i]?.firstChild;
      const line = this.kept[i] || ' ';
      if (text instanceof Text && text.data !== line) text.data = line;
    }
  }

  private hold(lines: readonly string[]): void {
    if (!lines.length) return;
    this.held.push(...lines);
    if (this.held.length > SCREEN_MAX) this.dropped += this.held.splice(0, this.held.length - SCREEN_MAX).length;
  }

  private paintJump(): void {
    const off = this.shown === 0 || (this.atEnd() && !this.held.length);
    if (this.jump.disabled !== off) this.jump.disabled = off;
    setAttr(this.box, 'data-follow', off ? '' : null);
  }
}

export const LOG_SCREEN = SCREEN_MAX;
