import { esc } from '../../shell';

const TAG = /\[((?:S\d+|B\d+|our own design)(?:[,;] ?(?:S\d+|B\d+|our own design))*)\]/g;
const FENCE = /^\s*`{3,}[^`]*$/;

function inline(text: string): string {
  const parts = text.split(/(`[^`]+`)/g);
  return parts
    .map((part) => {
      if (part.length > 1 && part.startsWith('`') && part.endsWith('`')) return `<code>${esc(part.slice(1, -1))}</code>`;
      return esc(part)
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(TAG, '<span class="spec-tag">[$1]</span>');
    })
    .join('');
}

export function markdown(source: string): string {
  const out: string[] = [];
  let para: string[] = [];
  let list: { kind: 'ul' | 'ol'; items: string[] } | null = null;
  let fence: string[] | null = null;

  const flushPara = () => {
    if (para.length) out.push(`<p>${inline(para.join(' '))}</p>`);
    para = [];
  };
  const flushList = () => {
    if (list) out.push(`<${list.kind}>${list.items.map((i) => `<li>${inline(i)}</li>`).join('')}</${list.kind}>`);
    list = null;
  };

  for (const raw of source.split('\n')) {
    const line = raw.replace(/\s+$/, '');
    if (fence) {
      if (FENCE.test(line)) {
        out.push(`<pre>${esc(fence.join('\n'))}</pre>`);
        fence = null;
      } else fence.push(raw);
      continue;
    }
    if (FENCE.test(line)) {
      flushPara();
      flushList();
      fence = [];
      continue;
    }
    const heading = /^(#{3,6})\s+(.*)$/.exec(line);
    if (heading) {
      flushPara();
      flushList();
      out.push(`<h4>${inline(heading[2])}</h4>`);
      continue;
    }
    const bullet = /^\s*[-*]\s+(.*)$/.exec(line);
    const numbered = /^\s*\d+\.\s+(.*)$/.exec(line);
    if (bullet || numbered) {
      flushPara();
      const kind = bullet ? 'ul' : 'ol';
      if (list && list.kind !== kind) flushList();
      list ??= { kind, items: [] };
      list.items.push((bullet ?? numbered)![1]);
      continue;
    }
    if (!line.trim()) {
      flushPara();
      flushList();
      continue;
    }
    if (list) flushList();
    para.push(line.trim());
  }
  if (fence) out.push(`<pre>${esc(fence.join('\n'))}</pre>`);
  flushPara();
  flushList();
  return out.join('');
}
