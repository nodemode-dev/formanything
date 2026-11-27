export interface SourceSection {
  title: string;
  text: string;
  intro: boolean;
}

export interface SplitManual {
  title: string;
  sections: SourceSection[];
}

const FENCE = /^ {0,3}(`{3,}|~{3,})/;
const H1 = /^ {0,3}#\s+(.*?)\s*#*\s*$/;
const H2 = /^ {0,3}##\s+(.*?)\s*#*\s*$/;
const SKIPPED = new Set(['contents', 'table of contents']);

export function split(src: string): SplitManual {
  const lines = src.replace(/\r\n?/g, '\n').split('\n');
  let title = '';
  const sections: SourceSection[] = [];
  let cur: SourceSection = { title: '', text: '', intro: true };
  let body: string[] = [];
  let fence = '';
  const close = () => {
    cur.text = body.join('\n').trim();
    if (cur.text && !SKIPPED.has(cur.title.trim().toLowerCase())) sections.push(cur);
  };
  for (const line of lines) {
    const f = FENCE.exec(line);
    if (f) {
      if (!fence) fence = f[1];
      else if (line.trim().startsWith(fence) && /^[`~]+$/.test(line.trim())) fence = '';
      body.push(line);
      continue;
    }
    if (!fence) {
      const h2 = H2.exec(line);
      if (h2) {
        close();
        cur = { title: h2[1], text: '', intro: false };
        body = [line];
        continue;
      }
      const h1 = H1.exec(line);
      if (h1 && cur.intro && !title) {
        title = h1[1];
        continue;
      }
    }
    body.push(line);
  }
  close();
  if (sections[0]?.intro) sections[0].title = title;
  return { title, sections };
}
