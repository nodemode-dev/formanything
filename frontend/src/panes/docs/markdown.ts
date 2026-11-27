export interface Heading {
  level: number;
  text: string;
  id: string;
}

export interface Rendered {
  nodes: DocumentFragment;
  headings: Heading[];
}

interface Ctx {
  headings: Heading[];
  ids: Map<string, number>;
}

const ATX = /^ {0,3}(#{1,6})(?:\s+(.*?))?(?:\s+#+)?\s*$/;

export function slug(text: string): string {
  return text
    .toLowerCase()
    .trim()
    .replace(/[^\p{L}\p{N}\s_-]/gu, '')
    .replace(/\s/g, '-');
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, parent: Node, cls = ''): HTMLElementTagNameMap[K] {
  const made = document.createElement(tag);
  if (cls) made.className = cls;
  parent.appendChild(made);
  return made;
}

function blank(line: string): boolean {
  return line.trim() === '';
}

const LIST = /^(\s*)([-*+]|\d{1,9}[.)])(\s+|$)(.*)$/;

function indentOf(line: string): number {
  return line.length - line.trimStart().length;
}

const FENCE = /^( {0,3})(`{3,}|~{3,})\s*([^`\s]*)[^`]*$/;

const TABLE_SEP = /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$/;

function isTable(line: string, next: string | undefined): boolean {
  return line.includes('|') && next !== undefined && next.includes('-') && TABLE_SEP.test(next);
}

function startsBlock(line: string, next?: string): boolean {
  return ATX.test(line) || LIST.test(line) || FENCE.test(line) || isTable(line, next);
}

function cells(line: string): string[] {
  let s = line.trim();
  if (s.startsWith('|')) s = s.slice(1);
  if (s.endsWith('|') && !s.endsWith('\\|')) s = s.slice(0, -1);
  const out: string[] = [];
  let cur = '';
  for (let k = 0; k < s.length; k++) {
    if (s[k] === '\\' && s[k + 1] === '|') {
      cur += '|';
      k++;
    } else if (s[k] === '|') {
      out.push(cur.trim());
      cur = '';
    } else cur += s[k];
  }
  out.push(cur.trim());
  return out;
}

function table(lines: string[], from: number, parent: Node): number {
  const head = cells(lines[from]);
  const align = cells(lines[from + 1]).map((c) => (c.startsWith(':') && c.endsWith(':') ? 'center' : c.endsWith(':') ? 'right' : ''));
  const box = el('table', el('div', parent, 'md-table'));
  const row = (values: string[], into: Node, tag: 'th' | 'td') => {
    const tr = el('tr', into);
    head.forEach((_, k) => {
      const cell = el(tag, tr);
      if (align[k]) cell.dataset.align = align[k];
      inline(values[k] ?? '', cell);
    });
  };
  row(head, el('thead', box), 'th');
  const body = el('tbody', box);
  let i = from + 2;
  while (i < lines.length && !blank(lines[i]) && lines[i].includes('|')) {
    row(cells(lines[i]), body, 'td');
    i++;
  }
  return i;
}

function fence(lines: string[], from: number, parent: Node): number {
  const m = FENCE.exec(lines[from])!;
  const pad = m[1].length;
  const mark = m[2];
  const body: string[] = [];
  let i = from + 1;
  while (i < lines.length) {
    const t = lines[i].trim();
    i++;
    if (t.startsWith(mark) && new RegExp(`^\\${mark[0]}+$`).test(t)) break;
    body.push(lines[i - 1].slice(Math.min(pad, indentOf(lines[i - 1]))));
  }
  const box = el('div', parent, 'md-fence');
  if (m[3]) box.dataset.lang = m[3];
  el('code', el('pre', box, 'md-pre')).textContent = body.join('\n');
  return i;
}

function list(lines: string[], from: number, parent: Node, ctx: Ctx): number {
  const first = LIST.exec(lines[from])!;
  const base = first[1].length;
  const ordered = /\d/.test(first[2]);
  const items: string[][] = [];
  let loose = false;
  let i = from;
  while (i < lines.length) {
    const m = LIST.exec(lines[i]);
    if (!m || m[1].length !== base || /\d/.test(m[2]) !== ordered) break;
    const inner = m[1].length + m[2].length + Math.max(1, Math.min(m[3].length, 4));
    const item = [m[4]];
    i++;
    while (i < lines.length) {
      const l = lines[i];
      if (blank(l)) {
        let j = i + 1;
        while (j < lines.length && blank(lines[j])) j++;
        if (j < lines.length && indentOf(lines[j]) >= inner) {
          item.push('');
          i++;
          continue;
        }
        break;
      }
      const ind = indentOf(l);
      if (ind >= inner) item.push(l.slice(inner));
      else if (ind > base && LIST.test(l)) item.push(l.slice(Math.min(ind, inner)));
      else if (!startsBlock(l)) item.push(l.trim());
      else break;
      i++;
    }
    items.push(item);
    if (i < lines.length && blank(lines[i])) {
      let j = i;
      while (j < lines.length && blank(lines[j])) j++;
      const next = j < lines.length ? LIST.exec(lines[j]) : null;
      if (!next || next[1].length !== base || /\d/.test(next[2]) !== ordered) break;
      loose = true;
      i = j;
    }
  }
  if (items.some((it) => it.slice(1).includes(''))) loose = true;
  const box = el(ordered ? 'ol' : 'ul', parent, 'md-list');
  const start = ordered ? parseInt(first[2], 10) : 1;
  if (ordered && start !== 1) box.setAttribute('start', String(start));
  for (const item of items) blocks(item, el('li', box), ctx, !loose);
  return i;
}

interface Rule {
  re: RegExp;
  make(m: RegExpExecArray, parent: Node): void;
}

export type LinkTarget = { kind: 'anchor'; id: string } | { kind: 'outside'; href: string } | { kind: 'pane'; pane: string } | null;
export type LinkResolver = (href: string) => LinkTarget;

const UNSAFE = /^\s*(javascript|data|vbscript|file):/i;
const OUTSIDE = /^(https?:|mailto:)/i;

export const defaultLinks: LinkResolver = (href) => {
  if (href.startsWith('#') && href.length > 1) return { kind: 'anchor', id: decodeURIComponent(href.slice(1)) };
  if (OUTSIDE.test(href)) return { kind: 'outside', href };
  return null;
};

let resolve: LinkResolver = defaultLinks;

function anchor(href: string, label: string, parent: Node, title?: string, plain = false): void {
  const target = UNSAFE.test(href) ? null : resolve(href);
  if (!target) {
    const span = el('span', parent, 'md-deadlink');
    span.title = href;
    if (plain) span.textContent = label;
    else inline(label, span);
    return;
  }
  const a = el('a', parent, 'md-link');
  a.dataset.kind = target.kind;
  if (target.kind === 'anchor') {
    a.href = `#${target.id}`;
    a.dataset.target = target.id;
  } else if (target.kind === 'outside') {
    a.href = target.href;
    a.rel = 'noopener noreferrer';
    a.target = '_blank';
  } else {
    a.href = `#/${target.pane}`;
    a.dataset.target = target.pane;
  }
  if (title) a.title = title;
  if (plain) a.textContent = label;
  else inline(label, a);
}

const RULES: Rule[] = [
  { re: /\\([!-/:-@[-`{-~])/gu, make: (m, parent) => void parent.appendChild(document.createTextNode(m[1])) },
  {
    re: /(`+)([\s\S]*?[^`])\1(?!`)/gu,
    make: (m, parent) => {
      const body = m[2].replace(/\n/g, ' ');
      el('code', parent, 'md-code').textContent = /^ .* $/.test(body) && body.trim() ? body.slice(1, -1) : body;
    },
  },
  { re: /!?\[((?:[^[\]]|\[[^\]]*\])*)\]\(\s*<?([^\s)>]*)>?(?:\s+"([^"]*)")?\s*\)/gu, make: (m, parent) => anchor(m[2], m[1], parent, m[3]) },
  { re: /<(https?:\/\/[^\s<>]+)>/gu, make: (m, parent) => anchor(m[1], m[1], parent, undefined, true) },
  { re: /(?<![\p{L}\p{N}/.])(https?:\/\/[^\s<>()]*[^\s<>().,;:!?'"])/gu, make: (m, parent) => anchor(m[1], m[1], parent, undefined, true) },
  { re: /\*\*(?=\S)([\s\S]*?\S)\*\*/gu, make: (m, parent) => inline(m[1], el('strong', parent)) },
  { re: /(?<![\p{L}\p{N}_*\\])\*(?=[^\s*])([\s\S]*?[^\s*\\])\*(?!\*)/gu, make: (m, parent) => inline(m[1], el('em', parent)) },
  { re: /(?<![\p{L}\p{N}_\\])_(?=[^\s_])([\s\S]*?[^\s_])_(?![\p{L}\p{N}_])/gu, make: (m, parent) => inline(m[1], el('em', parent)) },
];

function inline(text: string, parent: Node): void {
  let at = 0;
  while (at < text.length) {
    let best: { m: RegExpExecArray; rule: Rule } | null = null;
    for (const rule of RULES) {
      rule.re.lastIndex = at;
      const m = rule.re.exec(text);
      if (m && (!best || m.index < best.m.index)) best = { m, rule };
    }
    if (!best) break;
    if (best.m.index > at) parent.appendChild(document.createTextNode(text.slice(at, best.m.index)));
    best.rule.make(best.m, parent);
    at = best.m.index + best.m[0].length;
  }
  if (at < text.length) parent.appendChild(document.createTextNode(text.slice(at)));
}

function uniqueId(base: string, ctx: Ctx): string {
  const root = base || 'section';
  const seen = ctx.ids.get(root);
  ctx.ids.set(root, (seen ?? -1) + 1);
  return seen === undefined ? root : `${root}-${seen + 1}`;
}

function blocks(lines: string[], parent: Node, ctx: Ctx, tight = false): void {
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (blank(line)) {
      i++;
      continue;
    }

    if (FENCE.test(line)) {
      i = fence(lines, i, parent);
      continue;
    }

    if (isTable(line, lines[i + 1])) {
      i = table(lines, i, parent);
      continue;
    }

    if (LIST.test(line)) {
      i = list(lines, i, parent, ctx);
      continue;
    }

    const atx = ATX.exec(line);
    if (atx) {
      const level = atx[1].length;
      const h = el(`h${level}` as 'h1', parent, 'md-h');
      inline(atx[2] ?? '', h);
      const text = h.textContent ?? '';
      h.id = uniqueId(slug(text), ctx);
      ctx.headings.push({ level, text, id: h.id });
      i++;
      continue;
    }

    const para: string[] = [];
    while (i < lines.length && !blank(lines[i]) && (para.length === 0 || !startsBlock(lines[i], lines[i + 1]))) {
      para.push(lines[i].trim());
      i++;
    }
    inline(para.join(' '), tight ? parent : el('p', parent));
  }
}

export function render(src: string, links: LinkResolver = defaultLinks, ids: Map<string, number> = new Map()): Rendered {
  const lines = src.replace(/\r\n?/g, '\n').replace(/\t/g, '    ').split('\n');
  const ctx: Ctx = { headings: [], ids };
  const nodes = document.createDocumentFragment();
  resolve = links;
  try {
    blocks(lines, nodes, ctx);
  } finally {
    resolve = defaultLinks;
  }
  return { nodes, headings: ctx.headings };
}
