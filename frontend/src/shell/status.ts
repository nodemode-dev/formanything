import { qs, setAttr, setHtml, setText } from './dom';
import { checkEngine, engineAddress, watchEngine, type EngineStatus } from '../engine';
import { VERSION } from '../version';
import { S } from '../strings';
import { icon } from '../icons';
import { run } from './commands';
import { projects } from './projects';
import { checks } from './checks';
import type { CheckRun } from './checks';
import { onPaneChange, paneTitle } from './panes';

function engineLabel(s: EngineStatus): string {
  if (s.state === 'up') return S.shell.engineUp(s.version);
  if (s.state === 'down') return S.shell.engineDown;
  return S.shell.engineWait;
}

function paint(s: EngineStatus): void {
  const item = qs(document, '[data-status="engine"]');
  setAttr(item, 'data-state', s.state);
  setText(item.querySelector('.label'), engineLabel(s));
  setAttr(item, 'title', T.engineTitle(engineAddress(), s.state === 'down' ? `${s.detail} ${S.shell.checkAgain}` : S.shell.checkAgain));
}

const T = {
  noProject: 'No project',
  projectTitle: (path: string) => `${path} · Overview`,
  noProjectTitle: 'Open a project from Home, or File, Open Recent',
  notChecked: 'Not checked',
  checking: 'Checking',
  failed: 'Check could not run',
  passes: 'Contract passes',
  counts: (must: number, should: number) => [must ? `${must} MUST` : '', should ? `${should} SHOULD` : ''].filter(Boolean).join(' · '),
  problemsTitle: 'Problems from the last check. Opens Check.',
  engineTitle: (address: string, again: string) => `${address} · ${again}`,
};

function mountProject(): void {
  const item = qs<HTMLButtonElement>(document, '[data-status="project"]');
  const problems = qs<HTMLButtonElement>(document, '[data-status="problems"]');
  setHtml(qs(item, '.glyph'), icon('folder'));
  setHtml(qs(problems, '.glyph'), icon('shield'));
  setAttr(problems, 'title', T.problemsTitle);
  item.addEventListener('click', () => run(projects.current() ? 'go.project' : 'go.home'));
  problems.addEventListener('click', () => run('go.check'));
  const paintProblems = (r: CheckRun | null): void => {
    const counts = r?.report?.counts;
    let text = T.notChecked;
    let tone = 'none';
    if (r?.state === 'running') {
      text = T.checking;
      tone = 'wait';
    } else if (r?.state === 'error' && !counts) {
      text = T.failed;
      tone = 'down';
    } else if (counts) {
      text = counts.must_failed || counts.should_failed ? T.counts(counts.must_failed, counts.should_failed) : T.passes;
      tone = counts.must_failed ? 'down' : counts.should_failed ? 'wait' : 'up';
    }
    setText(qs(problems, '.label'), text);
    setAttr(problems, 'data-tone', tone);
  };
  let shown = '';
  projects.watch(() => {
    const p = projects.current();
    setText(qs(item, '.label'), p ? p.name || p.id : T.noProject);
    setAttr(item, 'title', p ? T.projectTitle(p.path) : T.noProjectTitle);
    setAttr(item, 'data-empty', p ? null : '');
    const id = p?.id ?? '';
    if (id === shown) return;
    shown = id;
    setAttr(problems, 'data-off', id ? null : '');
    problems.tabIndex = id ? 0 : -1;
    paintProblems(id ? checks.last(id) : null);
    if (id) void checks.load(id).then((r) => shown === id && paintProblems(r));
  });
  checks.watch((r) => {
    if (r.id === shown) paintProblems(r);
  });
}

function mountPlace(): void {
  const item = qs(document, '[data-status="place"]');
  setHtml(qs(item, '.glyph'), icon('panes'));
  onPaneChange((id) => {
    const title = paneTitle(id);
    setText(qs(item, '.label'), title || ' ');
    setAttr(item, 'title', title || null);
  });
}

export function mountStatusBar(): void {
  setText(qs(document, '[data-status="version"]'), S.shell.product(VERSION));
  qs(document, '[data-status="engine"]').addEventListener('click', () => void checkEngine());
  watchEngine(paint);
  mountProject();
  mountPlace();
}
