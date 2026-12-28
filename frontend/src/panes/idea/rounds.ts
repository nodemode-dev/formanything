import { ago, errorText, esc, icon, patchList, qs, setAttr, setText } from '../../shell';
import type { KeyedSpec } from '../../shell';
import { I } from './strings';
import type { Brief, Item, Model, PersonAct, Review, Rounds } from './model';
import { currentRound, roundOf } from './items';
import type { Saves } from './saves';

export type Show = 'proposed' | 'round' | 'found' | 'reviews';

interface Prop {
  at: number;
  item: Item;
  prev: number | null;
  next: number | null;
}

interface Found {
  at: number;
  item: Item;
}

export function roundsHtml(p = 'idea'): string {
  return `
    <div class="idea-rounds">
      <p class="idea-rounds-line" role="status"></p>
      <div class="idea-rounds-acts">
        <button class="btn ghost idea-reviews-go" type="button" aria-expanded="false" aria-controls="${p}-reviews" aria-disabled="true">${icon('docs')}<span class="idea-reviews-label">${esc(I.reviews(0))}</span></button>
        <button class="btn primary idea-start-go" type="button" data-off aria-disabled="true">${icon('play')}<span class="idea-start-label"></span></button>
        <button class="btn idea-found-go" type="button" data-off aria-expanded="false" aria-controls="${p}-found">${icon('check')}<span class="idea-found-label">${esc(I.foundNone)}</span></button>
      </div>
    </div>
    <div class="idea-panel idea-found" id="${p}-found" hidden>
      <h4>${esc(I.foundTitle)}</h4>
      <p class="idea-panel-lead">${esc(I.foundLead)}</p>
      <ol class="idea-found-list"></ol>
      <div class="idea-panel-foot">
        <button class="btn primary idea-found-tick" type="button">${icon('check')}<span class="idea-found-tick-label"></span></button>
        <button class="btn ghost idea-found-cancel" type="button">${esc(I.foundCancel)}</button>
      </div>
    </div>
    <div class="idea-panel idea-reviews" id="${p}-reviews" hidden>
      <div class="idea-panel-head"><h4>${esc(I.reviewsTitle)}</h4><button class="btn ghost idea-reviews-close" type="button">${esc(I.close)}</button></div>
      <ol class="idea-reviews-list" tabindex="0" aria-label="${esc(I.reviewsTitle)}"></ol>
      <p class="idea-reviews-none">${esc(I.reviewsNone)}</p>
    </div>`;
}

export function proposedHtml(p = 'idea'): string {
  return `
    <section class="idea-proposed" aria-labelledby="${p}-proposed-title" hidden>
      <h3 class="idea-proposed-title" id="${p}-proposed-title"></h3>
      <p class="idea-proposed-lead">${esc(I.proposedLead)}</p>
      <div class="idea-proposed-notes">
        <b>${esc(I.proposedNotes)}</b>
        <p class="idea-proposed-notes-text" tabindex="0" aria-label="${esc(I.proposedNotes)}"></p>
      </div>
      <ol class="idea-proposed-list"></ol>
    </section>`;
}

function recount(b: Brief): Brief {
  if (!b.rounds) return b;
  const c = currentRound(b);
  const kept = b.items.filter((i) => i.state !== 'proposed');
  const mine = kept.filter((i) => roundOf(i) === c);
  const done = mine.filter((i) => i.state === 'done').length;
  const proposed = b.items.length - kept.length;
  const nextReady = kept.filter((i) => roundOf(i) === c + 1).length;
  const allDone = mine.length > 0 && done === mine.length;
  const canStart = allDone && proposed === 0 && nextReady > 0;
  const rounds: Rounds = {
    ...b.rounds,
    total: mine.length,
    done,
    all_done: allDone,
    proposed,
    next_ready: nextReady,
    can_start: canStart,
    blocked: canStart ? '' : b.rounds.blocked,
    found: kept.filter((i) => (i.evidence ?? '').trim() && i.state !== 'done').length,
  };
  return { ...b, rounds };
}

function predict(b: Brief, act: PersonAct, body: Record<string, number>): Brief {
  const items = b.items.slice();
  const at = body.index;
  if (act === 'accept' && items[at]) items[at] = { ...items[at], state: 'todo' };
  else if (act === 'drop' && items[at]) items.splice(at, 1);
  else if (act === 'order' && items[at] && body.to >= 0 && body.to < items.length) items.splice(body.to, 0, items.splice(at, 1)[0]);
  else return b;
  return recount({ ...b, items });
}

function line(b: Brief | null): string {
  const r = b?.rounds;
  if (!b || !r) return I.roundsDraft;
  const c = currentRound(b);
  if (r.proposed > 0) {
    const first = b.items.filter((i) => i.state === 'proposed').map(roundOf);
    return I.roundsProposed(r.proposed, Math.min(...first));
  }
  if (r.found > 0) return I.roundsFound(r.found);
  if (!b.project) return I.roundsDraft;
  if (r.can_start) return I.roundsStart(c + 1, r.next_ready);
  if (!r.total) return I.roundsEmptyRound(c);
  if (!r.all_done) return I.roundsBuilding(c, r.done, r.total);
  if (!r.reviewed) return I.roundsReview(c);
  if (!r.next_ready) return I.roundsReviewed(c);
  return r.blocked || I.roundsBuilding(c, r.done, r.total);
}

export function mountRounds(card: HTMLElement, m: Model, onSaved: (error: string) => void, saves: Saves): { paint(b: Brief | null): void; show(what: Show): void } {
  const lineEl = qs(card, '.idea-rounds-line');
  const startBtn = qs<HTMLButtonElement>(card, '.idea-start-go');
  const foundBtn = qs<HTMLButtonElement>(card, '.idea-found-go');
  const reviewsBtn = qs<HTMLButtonElement>(card, '.idea-reviews-go');
  const foundPanel = qs(card, '.idea-found');
  const foundList = qs(card, '.idea-found-list');
  const foundTick = qs<HTMLButtonElement>(card, '.idea-found-tick');
  const reviewsPanel = qs(card, '.idea-reviews');
  const reviewsList = qs(card, '.idea-reviews-list');
  const reviewsNone = qs(card, '.idea-reviews-none');
  const section = qs(card, '.idea-proposed');
  const propList = qs(card, '.idea-proposed-list');
  const notes = qs(card, '.idea-proposed-notes-text');
  let shown: Brief | null = null;
  let note = '';
  let noteAt = -1;

  function showLine(): void {
    if (note && shown?.revision !== noteAt) note = '';
    const text = note || line(shown);
    setText(lineEl, text);
    setAttr(lineEl, 'title', text);
    setAttr(lineEl, 'data-note', note ? '' : null);
  }

  function say(text: string): void {
    note = text;
    noteAt = shown?.revision ?? -1;
    showLine();
  }

  function panel(which: 'found' | 'reviews' | null): void {
    if (foundPanel.hidden !== (which !== 'found')) foundPanel.hidden = which !== 'found';
    if (reviewsPanel.hidden !== (which !== 'reviews')) reviewsPanel.hidden = which !== 'reviews';
    setAttr(foundBtn, 'aria-expanded', which === 'found' ? 'true' : 'false');
    setAttr(reviewsBtn, 'aria-expanded', which === 'reviews' ? 'true' : 'false');
  }

  const propSpec: KeyedSpec<Prop> = {
    key: (p) => String(p.at),
    create: () => {
      const li = document.createElement('li');
      li.className = 'idea-prop';
      li.innerHTML = `
        <span class="idea-item-n" aria-hidden="true"></span>
        <span class="idea-prop-text"><b class="idea-prop-title"></b><span class="idea-prop-detail"></span></span>
        <span class="idea-prop-acts">
          <button class="btn primary idea-prop-accept" type="button" data-act="accept">${icon('check')}<span>${esc(I.accept)}</span></button>
          <button class="btn idea-prop-drop" type="button" data-act="drop">${icon('close')}<span>${esc(I.drop)}</span></button>
          <button class="btn ghost icon" type="button" data-act="up">${icon('arrow')}</button>
          <button class="btn ghost icon" type="button" data-act="down">${icon('arrow')}</button>
        </span>
        <span class="field-error idea-prop-error"></span>`;
      return li;
    },
    update: (li, p) => {
      const title = p.item.title || I.untitled;
      li.dataset.at = String(p.at);
      setText(qs(li, '.idea-item-n'), `${p.at + 1}.`);
      setText(qs(li, '.idea-prop-title'), title);
      setAttr(qs(li, '.idea-prop-title'), 'title', title);
      setText(qs(li, '.idea-prop-detail'), p.item.detail);
      setAttr(qs(li, '.idea-prop-detail'), 'title', p.item.detail || null);
      const label = (sel: string, text: string): void => {
        const b = qs(li, sel);
        setAttr(b, 'aria-label', text);
        setAttr(b, 'title', text);
      };
      label('[data-act="accept"]', I.acceptOne(title));
      label('[data-act="drop"]', I.dropOne(title));
      label('[data-act="up"]', I.moveUp(title));
      label('[data-act="down"]', I.moveDown(title));
      const up = qs(li, '[data-act="up"]');
      const down = qs(li, '[data-act="down"]');
      setAttr(up, 'aria-disabled', p.prev === null ? 'true' : null);
      setAttr(down, 'aria-disabled', p.next === null ? 'true' : null);
      setAttr(up, 'data-to', p.prev === null ? null : String(p.prev));
      setAttr(down, 'data-to', p.next === null ? null : String(p.next));
    },
  };

  const foundSpec: KeyedSpec<Found> = {
    key: (f) => String(f.at),
    create: () => {
      const li = document.createElement('li');
      li.className = 'idea-found-row';
      li.innerHTML = `<span class="idea-item-n"></span><span class="idea-found-text"><b class="idea-found-title"></b><span class="idea-found-where"></span></span>`;
      return li;
    },
    update: (li, f) => {
      setText(qs(li, '.idea-item-n'), `${f.at + 1}.`);
      setText(qs(li, '.idea-found-title'), f.item.title || I.untitled);
      const where = (f.item.evidence ?? '').trim();
      setText(qs(li, '.idea-found-where'), `${I.foundAt} ${where}`);
      setAttr(qs(li, '.idea-found-where'), 'title', where);
    },
  };

  const reviewSpec: KeyedSpec<Review> = {
    key: (r) => `${r.round}:${r.when}`,
    create: () => {
      const li = document.createElement('li');
      li.className = 'idea-review';
      li.innerHTML = `<h5 class="idea-review-head"></h5><p class="idea-review-notes"></p>`;
      return li;
    },
    update: (li, r) => {
      setText(qs(li, '.idea-review-head'), I.reviewOf(r.round, ago(r.when)));
      setText(qs(li, '.idea-review-notes'), r.notes || I.proposedNoNotes);
    },
  };

  function found(b: Brief | null): Found[] {
    return (b?.items ?? []).map((item, at) => ({ at, item })).filter((f) => f.item.state !== 'proposed' && f.item.state !== 'done' && (f.item.evidence ?? '').trim() !== '');
  }

  function paint(b: Brief | null): void {
    shown = b;
    const r = b?.rounds;
    const c = currentRound(b);
    showLine();
    const startable = !!b?.project && !!r && r.next_ready > 0;
    setAttr(startBtn, 'data-off', startable ? null : '');
    setAttr(startBtn, 'aria-disabled', r?.can_start ? null : 'true');
    setAttr(startBtn, 'title', r?.can_start ? null : r?.blocked || null);
    setText(qs(startBtn, '.idea-start-label'), I.start(c + 1));
    const foundRows = found(b);
    setAttr(foundBtn, 'data-off', foundRows.length ? null : '');
    setText(qs(foundBtn, '.idea-found-label'), foundRows.length ? I.found(foundRows.length) : I.foundNone);
    patchList(foundList, foundRows, foundSpec);
    setText(qs(foundTick, '.idea-found-tick-label'), I.foundTick(foundRows.length));
    if (!foundRows.length && !foundPanel.hidden) panel(null);
    const reviews = b?.reviews ?? [];
    setText(qs(reviewsBtn, '.idea-reviews-label'), I.reviews(reviews.length));
    setAttr(reviewsBtn, 'aria-disabled', reviews.length ? null : 'true');
    patchList(reviewsList, reviews, reviewSpec);
    setAttr(reviewsNone, 'hidden', reviews.length ? '' : null);
    const props = (b?.items ?? []).map((item, at) => ({ at, item, prev: null as number | null, next: null as number | null })).filter((p) => p.item.state === 'proposed');
    props.forEach((p, n) => {
      p.prev = n ? props[n - 1].at : null;
      p.next = n < props.length - 1 ? props[n + 1].at : null;
    });
    patchList(propList, props, propSpec);
    if (section.hidden !== !props.length) section.hidden = !props.length;
    const target = props.length ? Math.min(...props.map((p) => roundOf(p.item))) : c + 1;
    setText(qs(section, '.idea-proposed-title'), I.proposedTitle(target));
    const latest = reviews.length ? reviews[reviews.length - 1] : null;
    setText(notes, latest?.notes || I.proposedNoNotes);
  }

  async function act(name: PersonAct, body: Record<string, number> = {}): Promise<boolean> {
    say('');
    try {
      await m.person(name, body, shown ? predict(shown, name, body) : undefined);
      onSaved('');
      return true;
    } catch (err) {
      say(errorText(err));
      onSaved(errorText(err));
      return false;
    }
  }

  function saved(then: () => void): void {
    if (saves.busy()) void saves.flush().then(then);
    else then();
  }

  function focusAfter(at: number, which: string): void {
    const rows = Array.from(propList.querySelectorAll<HTMLElement>('.idea-prop'));
    const same = rows.find((li) => Number(li.dataset.at) >= at) ?? rows[rows.length - 1];
    const target = same?.querySelector<HTMLElement>(`[data-act="${which}"]`);
    if (target && target.getAttribute('aria-disabled') !== 'true') target.focus();
    else if (startBtn.getAttribute('data-off') === null) startBtn.focus();
    else reviewsBtn.focus();
  }

  propList.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('button[data-act]');
    const li = btn?.closest<HTMLElement>('.idea-prop');
    if (!btn || !li || btn.getAttribute('aria-disabled') === 'true') return;
    const at = Number(li.dataset.at);
    const which = btn.dataset.act ?? '';
    if (which === 'accept' || which === 'drop') {
      saved(() => {
        void act(which, { index: at });
        focusAfter(which === 'drop' ? at : at + 1, which);
      });
      return;
    }
    const to = Number(btn.dataset.to);
    saved(() => {
      void act('order', { index: at, to });
      propList.querySelector<HTMLElement>(`li[data-at="${to}"] [data-act="${which}"]`)?.focus();
    });
  });

  startBtn.addEventListener('click', () => {
    if (startBtn.getAttribute('aria-disabled') === 'true') {
      say(shown?.rounds?.blocked ?? '');
      return;
    }
    void act('round').then((ok) => {
      if (ok) reviewsBtn.focus();
    });
  });

  foundBtn.addEventListener('click', () => {
    panel(foundPanel.hidden ? 'found' : null);
    if (!foundPanel.hidden) foundTick.focus();
  });

  foundTick.addEventListener('click', () => {
    const count = found(shown).length;
    panel(null);
    foundBtn.focus();
    void m.person('tick-found').then(
      (got) => {
        const n = got.ticked?.length ?? count;
        say(I.foundTicked(n));
        onSaved('');
        if (startBtn.getAttribute('data-off') === null) startBtn.focus();
        else reviewsBtn.focus();
      },
      (err) => {
        say(errorText(err));
        onSaved(errorText(err));
      },
    );
  });

  qs(card, '.idea-found-cancel').addEventListener('click', () => {
    panel(null);
    foundBtn.focus();
  });

  reviewsBtn.addEventListener('click', () => {
    if (reviewsBtn.getAttribute('aria-disabled') === 'true') return;
    panel(reviewsPanel.hidden ? 'reviews' : null);
  });

  qs(card, '.idea-reviews-close').addEventListener('click', () => {
    panel(null);
    reviewsBtn.focus();
  });

  return {
    paint,
    show(what) {
      if (what === 'reviews' && reviewsBtn.getAttribute('aria-disabled') !== 'true') panel('reviews');
      if (what === 'found' && foundBtn.getAttribute('data-off') === null) panel('found');
      const target = what === 'proposed' && !section.hidden
        ? section.querySelector<HTMLElement>('.idea-prop [data-act="accept"]')
        : what === 'round' && startBtn.getAttribute('data-off') === null
          ? startBtn
          : what === 'found' && !foundPanel.hidden
            ? foundTick
            : null;
      const into = target ?? lineEl;
      into.scrollIntoView({ block: 'center' });
      target?.focus({ preventScroll: true });
    },
  };
}
