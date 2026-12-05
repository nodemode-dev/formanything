import type { PaneDef } from '../../shell';
import { mountIdea } from '../idea';

export const pane: PaneDef = { id: 'brief', title: 'Brief', icon: 'idea', order: 21, place: 'step', mount: (el, ctx) => mountIdea(el, ctx, 'project') };
