import { esc, icon, qs, setText, S } from '../../shell';
import type { Command } from '../../shell';
import type { PrefsSection } from './section';
import { inTerminal } from '../../shell/keys';
import { onMac } from '../../shell/platform';

const P = S.prefs;
const K = S.keys;

export const keys: PrefsSection = {
  id: 'keys',
  html: () => `
    <div class="card-head">${icon('keys')}<h2 id="prefs-keys">${esc(P.keysTitle)}</h2></div>
    <p>${esc(K.text)}</p>
    <p class="fa-keys-system">${esc(onMac() ? K.onMac : K.elsewhere)}</p>
    <div class="fa-keys"></div>`,
  mount(box, ctx) {
    const list = qs(box, '.fa-keys');
    const keyed = ctx.commands.all().filter((c) => c.keys);
    const groups = new Map<string, Command[]>();
    for (const c of keyed) groups.set(c.group, [...(groups.get(c.group) ?? []), c]);
    list.innerHTML = Array.from(groups.entries())
      .map(
        ([group, cmds]) => `
        <h3 class="fa-keys-group">${esc(S.commands.groups[group] ?? group)}</h3>
        <dl class="fa-keys-list">${cmds
          .map(
            (c) => `<div class="fa-keys-row" data-id="${esc(c.id)}"><dt><kbd>${esc(ctx.commands.keyText(c.keys!))}</kbd></dt><dd><span class="title"></span>${c.owner === 'dock' ? `<span class="owner">${esc(K.dockOwned)}</span>` : inTerminal(c.keys!) ? `<span class="owner">${esc(K.inTerminal)}</span>` : ''}</dd></div>`,
          )
          .join('')}</dl>`,
      )
      .join('');
    const paint = () => {
      for (const c of keyed) setText(qs(list, `[data-id="${CSS.escape(c.id)}"] .title`), c.title());
    };
    paint();
    const watcher = new MutationObserver(paint);
    watcher.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-ft-dock-side'] });
    return () => watcher.disconnect();
  },
};
