import { engine } from './engine';
import { live } from './shell/live';

export interface Provider {
  id: string;
  kind: 'preset' | 'custom';
  name: string;
  base_url: string;
  model: string;
  key_ref: string;
}

export interface ProviderKey {
  id: string;
  present: boolean;
  last4: string | null;
}

export interface Preset {
  id: string;
  name: string;
  base_url: string;
  local: boolean;
}

export interface ProvidersView {
  providers: { active: string; list: Provider[] };
  assistant: { enabled: boolean };
  keys: ProviderKey[];
  presets: Preset[];
  store?: 'system' | 'file';
}

export interface ModelRow {
  id: string;
  messages: boolean;
}

type Listener = (view: ProvidersView) => void;

const listeners = new Set<Listener>();
let held: ProvidersView | null = null;
let asking: Promise<ProvidersView> | null = null;
let started = false;

function take(view: ProvidersView): ProvidersView {
  held = view;
  for (const cb of listeners) cb(view);
  return view;
}

export function loadProviders(): Promise<ProvidersView> {
  asking ??= engine
    .read<ProvidersView>('/api/providers', 15000)
    .then(take)
    .finally(() => {
      asking = null;
    });
  return asking;
}

export function watchProviders(cb: Listener): () => void {
  listeners.add(cb);
  if (held) cb(held);
  if (!started) {
    started = true;
    live.on('providers', () => void loadProviders().catch(() => undefined));
    live.on('assistant', () => void loadProviders().catch(() => undefined));
    live.on(live.opened, () => void loadProviders().catch(() => undefined));
  }
  if (!held) void loadProviders().catch(() => undefined);
  return () => listeners.delete(cb);
}

export function heldProviders(): ProvidersView | null {
  return held;
}

export async function saveProviders(patch: { providers?: ProvidersView['providers']; assistant?: { enabled: boolean } }): Promise<ProvidersView> {
  return take(await engine.put<ProvidersView>('/api/providers', patch, 15000));
}

export async function saveKey(id: string, key: string): Promise<ProvidersView> {
  return take(await engine.post<ProvidersView>('/api/providers/key', { id, key }, 15000));
}

export async function listModels(id: string): Promise<ModelRow[]> {
  return (await engine.post<{ models: ModelRow[] }>('/api/providers/models', { id }, 30000)).models;
}

export function activeProvider(view: ProvidersView): Provider | undefined {
  return view.providers.list.find((p) => p.id === view.providers.active);
}

export function nextCustomId(view: ProvidersView): string {
  let n = 1;
  while (view.providers.list.some((p) => p.id === `custom-${n}`)) n++;
  return `custom-${n}`;
}
