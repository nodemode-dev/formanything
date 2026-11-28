interface Hints {
  platform?: string;
}

const APPLE = /^(Mac|iPhone|iPad|iPod)/;
const APPLE_AGENT = /Mac OS X|Macintosh|iPhone|iPad/;

let decided: boolean | null = null;

function decide(): boolean {
  const hints = (navigator as Navigator & { userAgentData?: Hints }).userAgentData;
  if (hints && typeof hints.platform === 'string' && hints.platform) return hints.platform === 'macOS';
  if (navigator.platform) return APPLE.test(navigator.platform);
  return APPLE_AGENT.test(navigator.userAgent);
}

export function onMac(): boolean {
  if (decided === null) decided = decide();
  return decided;
}
