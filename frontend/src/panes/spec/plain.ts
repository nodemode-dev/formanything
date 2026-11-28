import type { CHECK_KEYS } from './types';

export const PLAIN: Record<(typeof CHECK_KEYS)[number], string> = {
  instead_of: 'The product this app replaces, if any',
  statement: 'Your word that nothing was copied',
  borrowed: 'Code taken from other Form apps',
  sources: 'The public pages the app was worked out from',
  goal: 'What the app is for',
  non_goals: 'What it will not do',
  audience: 'Who will use it',
  features: 'What a person can do with it',
};
