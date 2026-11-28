import type { ShellContext } from '../../shell';

const KIND = /^[a-z][a-z-]{1,23}$/;

interface FamilyAnswer {
  apps?: Array<{ kind?: unknown }>;
}

let asked: Promise<string[]> | null = null;

async function familyKinds(ctx: ShellContext): Promise<string[]> {
  try {
    const answer = await ctx.engine.get<FamilyAnswer>('/api/family?cached=true');
    return (answer.apps ?? []).map((a) => a.kind).filter((k): k is string => typeof k === 'string');
  } catch {
    return [];
  }
}

export async function kinds(ctx: ShellContext): Promise<string[]> {
  asked ??= familyKinds(ctx).then((found) => {
    if (!found.length) asked = null;
    return found;
  });
  const own = ctx.projects.state().list.map((p) => p.kind).filter((k): k is string => typeof k === 'string');
  return Array.from(new Set([...(await asked), ...own].filter((k) => KIND.test(k)))).sort();
}

export function fillKinds(list: HTMLDataListElement, found: string[]): void {
  const have = new Set(Array.from(list.options, (o) => o.value));
  for (const kind of found) {
    if (have.has(kind)) continue;
    const option = document.createElement('option');
    option.value = kind;
    list.append(option);
  }
}
