export interface Evidence {
  found: boolean;
  what: string;
  when: string;
}

export const F = {
  state: 'Found',
  meta: (what: string, ago: string) => `Found on this computer, made outside FormAnything: ${what}, ${ago}.`,
  bundlesFound: (n: number) => `${n} found`,
  bundleFound: (folder: string) => `Found on this computer, made outside FormAnything · ${folder}`,
  at: (version: string, path: string) => `${version} at ${path}`,
};
