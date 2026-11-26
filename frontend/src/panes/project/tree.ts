import { icon, patchList, setAttr, setText, S } from '../../shell';
import type { KeyedSpec } from '../../shell';

export interface Entry {
  path: string;
  type: 'file' | 'dir' | 'link';
  size: number | null;
}

interface Node {
  path: string;
  name: string;
  dir: boolean;
  link?: boolean;
  depth: number;
  size: number | null;
  parent: string;
  children: Node[];
}

function bytes(n: number | null): string {
  if (n === null || n === undefined) return '';
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(n < 10240 ? 1 : 0)} KB`;
  return `${(n / 1024 / 1024).toFixed(1)} MB`;
}

function build(entries: Entry[]): Map<string, Node> {
  const nodes = new Map<string, Node>();
  const root: Node = { path: '', name: '', dir: true, depth: -1, size: null, parent: '', children: [] };
  nodes.set('', root);
  const ensure = (path: string, dir: boolean, size: number | null): Node => {
    const have = nodes.get(path);
    if (have) {
      if (dir) have.dir = true;
      if (size !== null) have.size = size;
      return have;
    }
    const cut = path.lastIndexOf('/');
    const parentPath = cut < 0 ? '' : path.slice(0, cut);
    const parent = ensure(parentPath, true, null);
    const node: Node = { path, name: path.slice(cut + 1), dir, depth: parent.depth + 1, size, parent: parentPath, children: [] };
    parent.children.push(node);
    nodes.set(path, node);
    return node;
  };
  for (const e of entries) {
    const path = e.path.replace(/\\/g, '/').replace(/^\.?\/+|\/+$/g, '');
    if (!path) continue;
    const node = ensure(path, e.type === 'dir', e.type === 'file' ? e.size ?? null : null);
    if (e.type === 'link') node.link = true;
  }
  for (const n of nodes.values()) {
    n.children.sort((a, b) => Number(b.dir) - Number(a.dir) || a.name.localeCompare(b.name));
  }
  return nodes;
}

export class FileTree {
  private box: HTMLElement;
  private onOpen: (path: string) => void;
  private nodes = new Map<string, Node>();
  private open = new Set<string>();
  private selected = '';
  private focused = '';
  private visible: Node[] = [];
  private spec: KeyedSpec<Node>;

  constructor(box: HTMLElement, onOpen: (path: string) => void) {
    this.box = box;
    this.onOpen = onOpen;
    this.spec = {
      key: (n) => n.path,
      create: () => {
        const row = document.createElement('div');
        row.className = 'tree-row';
        row.setAttribute('role', 'treeitem');
        row.tabIndex = -1;
        row.innerHTML = '<span class="tree-chev"></span><span class="tree-icon"></span><span class="tree-name"></span><span class="tree-size"></span>';
        return row;
      },
      update: (row, n) => this.paintRow(row, n),
    };
    box.addEventListener('click', (ev) => {
      const row = (ev.target as HTMLElement).closest<HTMLElement>('.tree-row');
      if (row?.dataset.key !== undefined) this.activate(row.dataset.key, true);
    });
    box.addEventListener('keydown', (ev) => this.key(ev));
  }

  private paintRow(row: HTMLElement, n: Node): void {
    setAttr(row, 'aria-level', String(n.depth + 1));
    setAttr(row, 'aria-expanded', n.dir ? String(this.open.has(n.path)) : null);
    setAttr(row, 'aria-selected', n.path === this.selected ? 'true' : 'false');
    setAttr(row, 'data-dir', n.dir ? '' : null);
    setAttr(row, 'title', n.path);
    const depth = String(n.depth);
    if (row.style.getPropertyValue('--depth') !== depth) row.style.setProperty('--depth', depth);
    const chev = row.firstElementChild as HTMLElement;
    const want = n.dir ? 'chevron' : '';
    if (chev.dataset.icon !== want) {
      chev.dataset.icon = want;
      chev.innerHTML = want ? icon(want) : '';
    }
    const ic = chev.nextElementSibling as HTMLElement;
    const glyph = n.dir ? 'folder' : n.link ? 'arrow' : 'file';
    if (ic.dataset.icon !== glyph) {
      ic.dataset.icon = glyph;
      ic.innerHTML = icon(glyph);
    }
    setText(row.querySelector('.tree-name'), n.name);
    setText(row.querySelector('.tree-size'), n.dir ? '' : n.link ? S.project.treeLink : bytes(n.size));
    const tab = n.path === this.focusKey() ? 0 : -1;
    if (row.tabIndex !== tab) row.tabIndex = tab;
  }

  private focusKey(): string {
    if (this.focused && this.nodes.has(this.focused)) return this.focused;
    return this.visible[0]?.path ?? '';
  }

  private walk(out: Node[], n: Node): void {
    for (const c of n.children) {
      out.push(c);
      if (c.dir && this.open.has(c.path)) this.walk(out, c);
    }
  }

  private draw(): void {
    const root = this.nodes.get('');
    const out: Node[] = [];
    if (root) this.walk(out, root);
    this.visible = out;
    patchList(this.box, out, this.spec);
  }

  set(entries: Entry[]): void {
    this.nodes = build(entries);
    for (const p of [...this.open]) if (!this.nodes.has(p)) this.open.delete(p);
    if (this.selected && !this.nodes.has(this.selected)) this.selected = '';
    this.draw();
  }

  clear(): void {
    this.nodes = new Map();
    this.open.clear();
    this.selected = '';
    this.focused = '';
    this.draw();
  }

  has(path: string): boolean {
    return this.nodes.has(path);
  }

  reveal(path: string): void {
    let at = this.nodes.get(path)?.parent ?? '';
    while (at) {
      this.open.add(at);
      at = this.nodes.get(at)?.parent ?? '';
    }
    this.selected = path;
    this.focused = path;
    this.draw();
    this.row(path)?.scrollIntoView({ block: 'nearest' });
  }

  private row(path: string): HTMLElement | null {
    for (const child of Array.from(this.box.children)) {
      if ((child as HTMLElement).dataset.key === path) return child as HTMLElement;
    }
    return null;
  }

  private moveFocus(path: string): void {
    if (!path) return;
    this.focused = path;
    this.draw();
    this.row(path)?.focus();
  }

  private activate(path: string, byPointer: boolean): void {
    const n = this.nodes.get(path);
    if (!n) return;
    this.focused = path;
    if (n.dir) {
      if (this.open.has(path)) this.open.delete(path);
      else this.open.add(path);
      this.draw();
    } else {
      this.selected = path;
      this.draw();
      if (!n.link) this.onOpen(path);
    }
    if (!byPointer) this.row(path)?.focus();
  }

  private key(ev: KeyboardEvent): void {
    const current = this.focusKey();
    const i = this.visible.findIndex((n) => n.path === current);
    const n = this.visible[i];
    if (!n) return;
    let handled = true;
    switch (ev.key) {
      case 'ArrowDown':
        this.moveFocus(this.visible[Math.min(i + 1, this.visible.length - 1)].path);
        break;
      case 'ArrowUp':
        this.moveFocus(this.visible[Math.max(i - 1, 0)].path);
        break;
      case 'Home':
        this.moveFocus(this.visible[0].path);
        break;
      case 'End':
        this.moveFocus(this.visible[this.visible.length - 1].path);
        break;
      case 'ArrowRight':
        if (n.dir && !this.open.has(n.path)) this.activate(n.path, false);
        else if (n.dir && n.children[0]) this.moveFocus(n.children[0].path);
        break;
      case 'ArrowLeft':
        if (n.dir && this.open.has(n.path)) this.activate(n.path, false);
        else if (n.parent) this.moveFocus(n.parent);
        break;
      case 'Enter':
      case ' ':
        this.activate(n.path, false);
        break;
      default:
        handled = false;
    }
    if (handled) ev.preventDefault();
  }
}
