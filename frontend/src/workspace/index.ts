import './workspace.css';
import { esc, qs, setAttr } from '../shell/dom';
import { icon } from '../icons';
import type { ShellContext } from '../shell';
import type { Follow } from '../follow/follow';
import { guideHtml, mountGuide } from '../guide';
import type { WorkspaceApi } from './api';
import { columns, primeWidths } from './columns';
import { mountBottom } from './bottom';
import { markStep, mountToolbar } from './toolbar';
import { mountProblems } from './problems';
import { mountActivity } from './activity';
import { NO_PROJECT_NEEDED, STEP_PANES } from './steps';
import type { Step } from './steps';
import { W } from './strings';

export { markStepAgent } from './toolbar';
export { STEP_PANES } from './steps';

const root = qs(document, '.fa-ws');
primeWidths(root);
const bottom = mountBottom(qs(root, '.fa-ws-bottom'), root);
qs(root, '.fa-ws-bottom .ws-bb[data-tab="build"]').dataset.none = W.build.none;

export const workspace: WorkspaceApi = { columns, bottom, mark: markStep };

export function isStepPane(id: string): boolean {
  return STEP_PANES.has(id);
}

export function mountWorkspace(ctx: ShellContext, follow: Follow): (pane: string, step: boolean) => void {
  const empty = qs(root, '.fa-ws-empty');
  empty.innerHTML = `
    <div class="fa-empty ws-none">
      ${icon('project')}
      <h3>${esc(W.emptyTitle)}</h3>
      <p>${esc(W.emptyText)}</p>
      <div class="ws-none-acts">
        <button type="button" class="btn primary" data-act="open">${icon('folder-open')}<span>${esc(W.openFolder)}</span></button>
        <button type="button" class="btn" data-act="new">${icon('new')}<span>${esc(W.newApp)}</span></button>
      </div>
    </div>`;
  empty.addEventListener('click', (e) => {
    const act = (e.target as Element).closest<HTMLElement>('[data-act]')?.dataset.act;
    if (act === 'open') ctx.commands.run('project.open');
    else if (act === 'new') ctx.commands.run('project.new');
  });

  const open = (s: Step): void => ctx.openPane(ctx.hasPane(s.pane) ? s.pane : s.fallback);
  const toolbarAt = mountToolbar(qs(root, '.fa-ws-bar'), ctx, open);

  const line = qs(root, '.fa-ws-guide');
  line.innerHTML = guideHtml();
  mountGuide(line, ctx);

  mountProblems(ctx, bottom);
  mountActivity(ctx, bottom, follow);

  let pane = '';
  const paintEmpty = (): void => {
    const none = !ctx.projects.current() && !NO_PROJECT_NEEDED.has(pane);
    if (empty.hidden !== !none) empty.hidden = !none;
    setAttr(root, 'data-project', ctx.projects.current() ? '' : null);
  };
  ctx.projects.watch(paintEmpty);

  return (id: string, step: boolean) => {
    pane = id;
    if (step) toolbarAt(id);
    paintEmpty();
  };
}
