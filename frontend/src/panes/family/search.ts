import { esc, S } from '../../shell';
import type { Hit, HitFile } from './types';
import { shortCommit } from './rows';

const F = S.family;

function line(n: number, text: string, hit: boolean): string {
  return `<span class="fam-code-line"${hit ? ' data-hit=""' : ''}><span class="fam-code-n">${n}</span><span class="fam-code-t">${esc(text) || ' '}</span></span>`;
}

function block(hit: Hit): string {
  const rows = [
    ...(hit.before ?? []).map((b) => line(b.line, b.text, false)),
    line(hit.line, hit.shown ?? hit.text, true),
    ...(hit.after ?? []).map((a) => line(a.line, a.text, false)),
  ];
  return `<pre class="fam-code">${rows.join('')}</pre>`;
}

export function hitsHtml(files: HitFile[]): string {
  return files
    .map(
      (f) => `<section class="fam-hit">
        <h3 class="fam-hit-head"><span class="fam-hit-app">${esc(f.app)}</span><span class="fam-hit-path mono" title="${esc(f.path)}">${esc(f.path)}</span><span class="fam-hit-ref mono" title="${esc(f.commit ?? '')}">${esc(F.refAt(f.tag ?? '', shortCommit(f.commit)))}</span><span class="fam-hit-count">${esc(F.hitCount(f.matches.length))}</span></h3>
        ${f.matches.map(block).join('')}
      </section>`,
    )
    .join('');
}
