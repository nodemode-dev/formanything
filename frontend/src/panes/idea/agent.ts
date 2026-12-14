import { openNext } from '../../shell';
import type { AgentProgram, DockRow, ShellContext } from '../../shell';

export const PROGRAMS: AgentProgram[] = ['claude', 'codex', 'cursor', 'antigravity', 'grok'];

export async function openAgent(ctx: ShellContext, idea: string, kind: string): Promise<boolean> {
  const program = PROGRAMS.find((p) => p === kind) ?? 'claude';
  openNext((asked, o) => ctx.engine.post<DockRow>('/api/idea/tab', { idea, kind: asked, cols: o.cols, rows: o.rows }, 30000));
  return ctx.dock.program(program);
}
