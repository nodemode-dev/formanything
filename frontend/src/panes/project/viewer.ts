import { esc, listState, qs, setAttr, setText, S } from '../../shell';

const P = S.project;

export class Viewer {
  private body: HTMLElement;
  private gutter: HTMLElement;
  private code: HTMLElement;
  private mark: HTMLElement;
  private path: HTMLElement;
  private where: HTMLElement;
  private foot: HTMLElement;
  private lines = 0;

  constructor(box: HTMLElement) {
    box.innerHTML = `
      <div class="viewer-head"><span class="viewer-path mono"></span><span class="viewer-where"></span></div>
      <div class="list viewer-body" data-state="empty" tabindex="0" role="region" aria-label="${esc(P.viewer)}">
        <div class="viewer-scroll">
          <pre class="viewer-gutter" aria-hidden="true"></pre>
          <div class="viewer-text"><div class="viewer-mark" hidden></div><pre class="viewer-code"><code></code></pre></div>
        </div>
        <div class="list-state"><span class="list-state-text">${esc(P.viewerEmpty)}</span></div>
      </div>
      <div class="viewer-foot" role="status"></div>`;
    this.body = qs(box, '.viewer-body');
    this.gutter = qs(box, '.viewer-gutter');
    this.code = qs(box, '.viewer-code code');
    this.mark = qs(box, '.viewer-mark');
    this.path = qs(box, '.viewer-path');
    this.where = qs(box, '.viewer-where');
    this.foot = qs(box, '.viewer-foot');
  }

  private setBody(text: string): void {
    this.lines = text ? text.split('\n').length : 0;
    setText(this.code, text);
    const numbers = Array.from({ length: this.lines }, (_, i) => String(i + 1)).join('\n');
    setText(this.gutter, numbers);
  }

  private head(path: string): void {
    setText(this.path, path);
    setAttr(this.path, 'title', path || null);
  }

  empty(): void {
    this.head('');
    this.setBody('');
    this.goto(0);
    setText(this.foot, '');
    listState(this.body, 'empty', P.viewerEmpty);
  }

  loading(path: string): void {
    this.head(path);
    listState(this.body, 'loading', P.viewerLoading);
  }

  error(path: string, message: string): void {
    this.head(path);
    this.setBody('');
    this.goto(0);
    setText(this.foot, '');
    listState(this.body, 'error', message);
  }

  show(path: string, text: string, truncated: boolean, line = 0): void {
    this.head(path);
    if (text.includes('\u0000')) {
      this.setBody('');
      this.goto(0);
      setText(this.foot, '');
      listState(this.body, 'empty', P.viewerBinary);
      return;
    }
    this.setBody(text.replace(/\r\n?/g, '\n'));
    setText(this.foot, truncated ? P.truncated : '');
    listState(this.body, 'ready');
    this.body.scrollTop = 0;
    this.body.scrollLeft = 0;
    this.goto(line);
  }

  focus(): void {
    this.body.focus({ preventScroll: true });
  }

  goto(line: number): void {
    const n = line > 0 && line <= Math.max(this.lines, 1) ? line : 0;
    setText(this.where, n ? P.line(n) : '');
    if (!n) {
      if (!this.mark.hidden) this.mark.hidden = true;
      return;
    }
    const at = String(n);
    if (this.mark.style.getPropertyValue('--mark-at') !== at) this.mark.style.setProperty('--mark-at', at);
    if (this.mark.hidden) this.mark.hidden = false;
    const lh = parseFloat(getComputedStyle(this.body).getPropertyValue('--code-line-h')) || 20;
    this.body.scrollTop = Math.max(0, (n - 1) * lh - this.body.clientHeight / 3);
  }
}
