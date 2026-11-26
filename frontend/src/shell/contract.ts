import text from '../../../kit/CONTRACT.md?raw';

export type Level = 'MUST' | 'SHOULD';

export interface Clause {
  number: string;
  section: number;
  level: Level;
  tool: boolean;
  review: boolean;
  text: string;
}

export interface Section {
  number: number;
  title: string;
  clauses: Clause[];
}

const HEAD = /^## (\d+)\. (.+)$/;
const ITEM = /^- \*\*(\d+)\.(\d+)\*\* (MUST|SHOULD), ([a-z ,]+)\. (.*)$/;

function plain(md: string): string {
  return md.replace(/\*\*/g, '').replace(/`/g, '').trim();
}

function parse(source: string): Section[] {
  const sections: Section[] = [];
  let at: Section | null = null;
  let last: Clause | null = null;
  for (const line of source.split(/\r?\n/)) {
    const head = HEAD.exec(line);
    if (head) {
      at = { number: Number(head[1]), title: plain(head[2]), clauses: [] };
      sections.push(at);
      last = null;
      continue;
    }
    if (line.startsWith('## ')) {
      at = null;
      last = null;
      continue;
    }
    const item = ITEM.exec(line);
    if (item && at) {
      const how = item[4];
      last = {
        number: `${item[1]}.${item[2]}`,
        section: Number(item[1]),
        level: item[3] as Level,
        tool: how.includes('tool'),
        review: how.includes('review'),
        text: plain(item[5]),
      };
      at.clauses.push(last);
      continue;
    }
    if (last && /^\s{2,}\S/.test(line)) last.text = `${last.text} ${plain(line)}`;
    else if (!line.trim()) last = null;
  }
  return sections.filter((s) => s.clauses.length);
}

export const CONTRACT: Section[] = parse(text);

export function sectionOf(clause: string): number {
  return Number(clause.split('.')[0]) || 0;
}
