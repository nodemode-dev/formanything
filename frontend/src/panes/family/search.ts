import { esc, icon, S } from '../../shell';
import type { Hit, HitFile, Verdict } from './types';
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

export function hitsHtml(files: HitFile[], verdictOf: (app: string) => Verdict | null): string {
  return files
    .map((f) => {
      const verdict = verdictOf(f.app);
      return `<section class="fam-hit">
        <h3 class="fam-hit-head"><span class="fam-hit-app">${esc(f.app)}</span>
          <span class="fam-hit-path mono" title="${esc(f.path)}">${esc(f.path)}</span>
          <span class="fam-hit-ref mono" title="${esc(f.commit ?? '')}">${esc(F.refAt(f.tag ?? '', shortCommit(f.commit)))}</span>
          <span class="fam-hit-count">${esc(F.hitCount(f.matches.length))}</span>
          <span class="chip fam-hit-verdict"${verdict ? ` data-verdict="${verdict}"` : ''}>${esc(verdict ? F.verdict[verdict] : F.verdictNone)}</span>
          <button class="btn ghost fam-hit-borrow" type="button" data-app="${esc(f.app)}" data-path="${esc(f.path)}" title="${esc(F.borrowTitle(f.path))}"${verdict === 'take' || verdict === 'review' ? '' : ' disabled'}>
            ${icon('spec')}<span>${esc(F.borrow)}</span></button></h3>
        ${f.matches.map(block).join('')}
      </section>`;
    })
    .join('');
}
