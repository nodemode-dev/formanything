import { icon } from '../icons';
import { qs, setAttr, setHtml } from './dom';
import { run } from './commands';
import { mountTyping } from './typing';

export type FormFactor = 'desktop' | 'tablet' | 'phone';

interface Platform {
  os?: string;
  form?: string;
  keyboard?: boolean;
}

interface Bridge {
  save(token: string, path: string, name: string, mime: string): void;
  saveFolder(token: string, path: string): void;
  termuxProbe(token: string): void;
  termuxAllow(token: string): void;
  termuxStart(token: string, id: string): void;
}

type Win = Window & {
  __FORM_PLATFORM__?: Platform;
  FormanythingAndroid?: Bridge;
  __formanythingAndroidDone?: (token: string, text: string) => void;
  __formanythingShare?: (text: string) => void;
};

const MORE = 'Every command';
const WAIT_MS = 20000;
const waiting = new Map<string, (text: string) => void>();
let serial = 0;

function platform(): Platform | undefined {
  return (window as Win).__FORM_PLATFORM__;
}

export function onAndroid(): boolean {
  return platform()?.os === 'android';
}

export function formFactor(): FormFactor {
  const form = platform()?.form;
  return form === 'desktop' || form === 'tablet' ? form : 'phone';
}

function paint(): void {
  if (!onAndroid()) return;
  const root = document.documentElement;
  setAttr(root, 'data-platform', 'android');
  setAttr(root, 'data-form', formFactor());}

export function bridge(): Bridge | undefined {
  return (window as Win).FormanythingAndroid;
}

export function ask(send: (token: string) => void, waitMs = WAIT_MS): Promise<string> {
  const token = `t${++serial}`;
  return new Promise((done) => {
    const timer = waitMs === 0 ? 0 : window.setTimeout(() => {
      waiting.delete(token);
      done('');
    }, waitMs);
    waiting.set(token, (text) => {
      window.clearTimeout(timer);
      done(text);
    });
    send(token);
  });
}

export function mountAndroid(share: (text: string) => void): void {
  if (!onAndroid()) return;
  const w = window as Win;
  w.__formanythingAndroidDone = (token, text) => {
    const cb = waiting.get(token);
    waiting.delete(token);
    cb?.(text);
  };
  w.__formanythingShare = share;
  paint();
  window.addEventListener('form-platform', paint);
  mountTyping();
  const more = qs<HTMLButtonElement>(document, '.fa-top [data-action="more"]');
  setHtml(more, icon('command'));
  setAttr(more, 'title', MORE);
  more.addEventListener('click', () => run('window.palette'));
}
