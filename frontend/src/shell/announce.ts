import { S } from '../strings';
import type { ChecksApi, CheckState } from './checks';
import type { ProjectsApi } from './projects';

export function announce(text: string, urgent = false): void {
  const box = document.getElementById(urgent ? 'fa-alert' : 'fa-say');
  if (!box) return;
  box.textContent = '';
  requestAnimationFrame(() => {
    box.textContent = text;
  });
}

export function announceChecks(checks: ChecksApi, projects: ProjectsApi): void {
  const was = new Map<string, CheckState>();
  checks.watch((run) => {
    const before = was.get(run.id);
    was.set(run.id, run.state);
    if (before !== 'running' || run.state === 'running') return;
    const name = projects.state().list.find((p) => p.id === run.id)?.name ?? run.id;
    if (run.state === 'error') announce(S.shell.checkFailed(name, run.error), true);
    else if (run.report) announce(S.shell.checkDone(name, run.report.counts.must_failed, run.report.counts.should_failed));
  });
}
