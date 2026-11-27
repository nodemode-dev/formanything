import { setAttr } from '../../shell';

const SCREEN_MAX = 4000;
const SCREEN_DROP = 500;
const END_SLACK = 4;

export class LogView {
  private box: HTMLElement;
  private body: HTMLElement;
  private jump: HTMLButtonElement;
  private key = '';
  private next = 0;
  private shown = 0;
  private first = 0;
  private trimmed = 0;
  onChange: () => void = () => undefined;

  constructor(box: HTMLElement, jump: HTMLButtonElement) {
    this.box = box;
    this.body = box.querySelector<HTMLElement>('.log-lines') ?? box;
    this.jump = jump;
    box.addEventListener('scroll', () => this.paintJump(), { passive: true });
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
    return this.first;
  }

  atEnd(): boolean {
    return this.box.scrollTop + this.box.clientHeight >= this.box.scrollHeight - END_SLACK;
  }

  toEnd(): void {
    this.box.scrollTop = this.box.scrollHeight;
    this.paintJump();
  }

  reset(key: string, from = 0): void {
    this.key = key;
    this.next = from;
    this.first = from;
    this.shown = 0;
    this.trimmed = 0;
    this.body.style.removeProperty('--log-trimmed');
    this.body.replaceChildren();
    this.box.scrollTop = 0;
    this.paintJump();
    this.onChange();
  }

  append(from: number, lines: readonly string[]): boolean {
    if (from > this.next) return false;
    const fresh = lines.slice(this.next - from);
    if (!fresh.length) return true;
    const follow = this.atEnd();
    const pack = document.createDocumentFragment();
    for (const line of fresh) {
      const row = document.createElement('div');
      row.className = 'log-line';
      row.textContent = line || ' ';
      pack.append(row);
    }
    this.body.append(pack);
    this.next += fresh.length;
    this.shown += fresh.length;
    if (this.shown > SCREEN_MAX + SCREEN_DROP) {
      const drop = this.shown - SCREEN_MAX;
      const head = this.body.firstElementChild as HTMLElement | null;
      const kept = this.body.children[drop] as HTMLElement | undefined;
      if (head && kept) this.trimmed += kept.offsetTop - head.offsetTop;
      this.body.style.setProperty('--log-trimmed', `${this.trimmed}px`);
      for (let i = 0; i < drop && this.body.firstChild; i++) this.body.firstChild.remove();
      this.shown -= drop;
      this.first += drop;
    }
    if (follow) this.box.scrollTop = this.box.scrollHeight;
    this.paintJump();
    this.onChange();
    return true;
  }

  text(): string {
    return Array.from(this.body.children, (el) => el.textContent ?? '').join('\n');
  }

  private paintJump(): void {
    const off = this.shown === 0 || this.atEnd();
    if (this.jump.disabled !== off) this.jump.disabled = off;
    setAttr(this.box, 'data-follow', off ? '' : null);
  }
}

export const LOG_SCREEN = SCREEN_MAX;
