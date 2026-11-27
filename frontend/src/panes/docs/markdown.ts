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

function startsBlock(line: string): boolean {
  return ATX.test(line);
}

function inline(text: string, parent: Node): void {
  parent.appendChild(document.createTextNode(text));
}

function uniqueId(base: string, ctx: Ctx): string {
  const root = base || 'section';
  const seen = ctx.ids.get(root);
  ctx.ids.set(root, (seen ?? -1) + 1);
  return seen === undefined ? root : `${root}-${seen + 1}`;
}

function blocks(lines: string[], parent: Node, ctx: Ctx): void {
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (blank(line)) {
      i++;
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
    while (i < lines.length && !blank(lines[i]) && (para.length === 0 || !startsBlock(lines[i]))) {
      para.push(lines[i].trim());
      i++;
    }
    inline(para.join(' '), el('p', parent));
  }
}

export function render(src: string): Rendered {
  const lines = src.replace(/\r\n?/g, '\n').replace(/\t/g, '    ').split('\n');
  const ctx: Ctx = { headings: [], ids: new Map() };
  const nodes = document.createDocumentFragment();
  blocks(lines, nodes, ctx);
  return { nodes, headings: ctx.headings };
}
