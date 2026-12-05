import { ago, patchList, qs, setAttr, setText } from '../shell';
import type { ShellContext } from '../shell';
import { paneTitle } from '../shell/panes';
import type { Activity, Follow } from '../follow/follow';
import type { BottomApi } from './api';
import { W } from './strings';

const STATE: Record<Activity['state'], string> = { working: W.activity.working, waiting: W.activity.waiting, done: W.activity.done };

export function mountActivity(ctx: ShellContext, bottom: BottomApi, follow: Follow): void {
  const box = bottom.tab('activity');
  box.innerHTML = `<ul class="ws-rows ws-act-rows" role="list"></ul><p class="ws-empty ws-act-none">${W.activity.none}</p>`;
  const rowsEl = qs(box, '.ws-act-rows');
  const none = qs(box, '.ws-act-none');
  let rows: Activity[] = [];

  function paint(): void {
    patchList<Activity>(rowsEl, rows, {
      key: (r) => r.id,
      create: () => {
        const li = document.createElement('li');
        li.innerHTML = `<button type="button" class="ws-row ws-act-row"><span class="ws-act-dot" aria-hidden="true"></span><span class="ws-act-who"></span><span class="ws-act-doing"></span><span class="ws-act-state"></span><span class="ws-row-meta"></span></button>`;
        return li;
      },
      update: (li, r) => {
        const b = qs<HTMLButtonElement>(li, 'button');
        setAttr(b, 'data-state', r.state);
        b.dataset.pane = r.pane;
        b.disabled = !r.pane || !ctx.hasPane(r.pane);
        setText(qs(li, '.ws-act-who'), r.who);
        setText(qs(li, '.ws-act-doing'), r.doing);
        setText(qs(li, '.ws-act-state'), STATE[r.state]);
        const where = r.pane ? paneTitle(r.pane) : '';
        setText(qs(li, '.ws-row-meta'), [where, ago(r.at)].filter(Boolean).join(' · '));
        setAttr(b, 'title', `${r.who} · ${r.doing}${r.project ? ` · ${r.project}` : ''}`);
      },
    });
    if (none.hidden !== rows.length > 0) none.hidden = rows.length > 0;
    const busy = rows.filter((r) => r.state !== 'done').length;
    bottom.count('activity', busy ? busy : null);
  }

  box.addEventListener('click', (e) => {
    const b = (e.target as Element).closest<HTMLButtonElement>('.ws-act-row');
    if (b?.dataset.pane && !b.disabled) ctx.openPane(b.dataset.pane);
  });
  follow.watch((next) => {
    rows = next;
    paint();
  });
  window.setInterval(paint, 60000);
}
