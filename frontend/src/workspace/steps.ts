import type { StepId } from './api';

export interface Step {
  id: StepId;
  pane: string;
  fallback: string;
  title: string;
  icon: string;
  stages: string[];
}

export const STEPS: Step[] = [
  { id: 'overview', pane: 'project', fallback: 'project', title: 'Overview', icon: 'project', stages: ['made'] },
  { id: 'brief', pane: 'brief', fallback: 'idea', title: 'Brief', icon: 'idea', stages: ['idea', 'items'] },
  { id: 'family', pane: 'family', fallback: 'family', title: 'Family', icon: 'family', stages: [] },
  { id: 'spec', pane: 'spec', fallback: 'spec', title: 'Spec', icon: 'spec', stages: ['specification'] },
  { id: 'check', pane: 'check', fallback: 'check', title: 'Check', icon: 'contract', stages: ['check'] },
  { id: 'build', pane: 'build', fallback: 'build', title: 'Build', icon: 'build', stages: ['run', 'desktop'] },
  { id: 'submit', pane: 'submit', fallback: 'submit', title: 'Submit', icon: 'send', stages: ['papers', 'submit'] },
];

export const STEP_PANES = new Set(STEPS.map((s) => s.pane));

export const NO_PROJECT_NEEDED = new Set(['family']);

export function stepOfPane(pane: string): Step | null {
  return STEPS.find((s) => s.pane === pane) ?? null;
}
