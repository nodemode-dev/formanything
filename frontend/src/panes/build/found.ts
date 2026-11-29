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
  logFound: 'FormAnything did not run this step, so it has no log of it. What the step makes was found on this computer: see the step.',
};
