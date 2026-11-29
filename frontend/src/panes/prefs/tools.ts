import '../../styles/prefs-tools.css';
import { errorField, errorText, esc, icon, patchList, qs, setAttr, setText } from '../../shell';
import type { PrefsSection } from './section';
import { flash } from './saved';
import { whenSeen } from './seen';

const WAIT_MS = 20000;
const KINDS = ['node', 'python'] as const;
type Kind = (typeof KINDS)[number];

interface Found {
  path: string | null;
  version: string | null;
  where: string | null;
  note?: string;
}

interface Tools {
  chosen: Record<Kind, string>;
  found: Record<Kind, Found>;
  folders: { folder: string; why: string }[];
  looked: string;
}

const T = {
  title: 'Where tools are',
  text: "Build finds Node and Python by itself, in FormAnything's own path, your shell's path and the usual install folders. If it finds none, or the wrong one, give the folder that holds it or the program's own file. Leave a box empty for FormAnything to find it. A change counts at once, with no restart.",
  names: { node: 'Node', python: 'Python' } as Record<Kind, string>,
  hints: { node: 'Found by FormAnything, such as /usr/local/bin', python: 'Found by FormAnything, such as /usr/local/bin/python3.12' } as Record<Kind, string>,
  save: 'Save',
  saved: 'Saved',
  reading: 'Reading where the tools are.',
  found: (version: string, path: string, where: string, chosen: boolean) => `${chosen ? 'Uses' : 'Found'} ${version} at ${path}${chosen ? '' : `, in ${where}`}.`,
  missing: (looked: string) => `Not found. ${looked}.`,
  looks: 'Where FormAnything looks, in order',
  notChosen: 'Not set',
  yours: (name: string) => `your choice for ${name}`,
};

export const tools: PrefsSection = {
  id: 'tools',
  html: () => `
    <div class="card-head">${icon('terminal')}<h2 id="prefs-tools">${esc(T.title)}</h2><span class="prefs-saved" role="status"></span></div>
    <p>${esc(T.text)}</p>
    <form class="prefs-tools" novalidate>
      ${KINDS.map(
        (k) => `<div class="prefs-row">
        <label class="prefs-label" for="prefs-tool-${k}">${esc(T.names[k])}</label>
        <div class="prefs-control"><input id="prefs-tool-${k}" class="input mono" type="text" autocomplete="off" spellcheck="false" data-tool="${k}" placeholder="${esc(T.hints[k])}"></div>
        <p class="prefs-tools-said" data-said="${k}" data-tone="wait">${esc(T.reading)}</p>
      </div>`,
      ).join('')}
      <div class="prefs-tools-act"><button class="btn" type="submit">${icon('save')}<span>${esc(T.save)}</span></button></div>
    </form>
    <p class="prefs-tools-looks-title">${esc(T.looks)}</p>
    <div class="prefs-tools-looks" role="list" aria-label="${esc(T.looks)}">
      ${KINDS.map((k) => `<div class="prefs-tools-row" role="listitem" data-slot="${k}"><span class="prefs-tools-folder mono">${esc(T.notChosen)}</span><span class="prefs-tools-why">${esc(T.yours(T.names[k]))}</span></div>`).join('')}
      <div class="prefs-tools-rows"></div>
    </div>`,
  mount(box, ctx) {
    const saved = qs(box, '.prefs-saved');
    const form = qs<HTMLFormElement>(box, '.prefs-tools');
    const save = qs<HTMLButtonElement>(form, 'button[type="submit"]');
    const looks = qs(box, '.prefs-tools-rows');
    const input = (k: Kind) => qs<HTMLInputElement>(box, `[data-tool="${k}"]`);
    const said = (k: Kind) => qs(box, `[data-said="${k}"]`);
    const edited = new Set<Kind>();

    const say = (k: Kind, text: string, tone: string) => {
      const el = said(k);
      setText(el, text);
      setAttr(el, 'title', text || null);
      setAttr(el, 'data-tone', tone);
    };

    const paint = (t: Tools, force: boolean) => {
      for (const k of KINDS) {
        const value = t.chosen[k] ?? '';
        if ((force || !edited.has(k)) && input(k).value !== value) input(k).value = value;
        if (force) edited.delete(k);
        setAttr(input(k), 'aria-invalid', null);
        const f = t.found[k];
        if (f?.path && f.version && f.note) say(k, `${T.found(f.version, f.path, f.where ?? '', !!value)} ${f.note}.`, 'wait');
        else if (f?.path && f.version) say(k, T.found(f.version, f.path, f.where ?? '', !!value), 'up');
        else say(k, T.missing(t.looked), 'down');
      }
      for (const k of KINDS) {
        const slot = qs(box, `[data-slot="${k}"]`);
        const folder = t.chosen[k] ?? '';
        setText(qs(slot, '.prefs-tools-folder'), folder || T.notChosen);
        setAttr(slot, 'data-empty', folder ? null : '');
        setAttr(slot, 'title', folder || null);
      }
      patchList(looks, t.folders, {
        key: (r) => r.folder,
        create: () => {
          const li = document.createElement('div');
          li.className = 'prefs-tools-row';
          li.setAttribute('role', 'listitem');
          li.innerHTML = '<span class="prefs-tools-folder mono"></span><span class="prefs-tools-why"></span>';
          return li;
        },
        update: (li, r) => {
          setText(qs(li, '.prefs-tools-folder'), r.folder);
          setAttr(li, 'title', r.folder);
          setText(qs(li, '.prefs-tools-why'), r.why);
        },
      });
    };

    const load = async () => {
      try {
        const got = await ctx.engine.post<{ tools: Tools }>('/api/build/tools', {}, WAIT_MS);
        paint(got.tools, false);
      } catch (err) {
        for (const k of KINDS) say(k, errorText(err), 'down');
      }
    };

    for (const k of KINDS) input(k).addEventListener('input', () => edited.add(k));
    form.addEventListener('submit', (ev) => {
      ev.preventDefault();
      save.disabled = true;
      const body = { node: input('node').value.trim(), python: input('python').value.trim() };
      void ctx.engine
        .post<{ tools: Tools }>('/api/build/tools', body, WAIT_MS)
        .then((got) => {
          paint(got.tools, true);
          flash(saved, T.saved, 2000);
        })
        .catch((err) => {
          const field = errorField(err) as Kind;
          const k = KINDS.includes(field) ? field : 'node';
          setAttr(input(k), 'aria-invalid', 'true');
          say(k, errorText(err), 'down');
          flash(saved, '');
        })
        .finally(() => {
          save.disabled = false;
        });
    });
    return whenSeen(box, ctx, () => void load());
  },
};
