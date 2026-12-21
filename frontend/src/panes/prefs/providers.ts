import { errorText, esc, icon, qs, setAttr, setText } from '../../shell';
import type { PrefsSection } from './section';
import { flash, soon } from './saved';
import { activeProvider, listModels, nextCustomId, saveKey, saveProviders, watchProviders } from '../../providers';
import type { Provider, ProvidersView } from '../../providers';

const NEW = '__new';
const T = {
  title: 'Providers',
  text: "The language model the assistant uses. Pick a provider, give its key and choose a model. The key is sent only to that provider's address.",
  storeSystem: "Keys are kept in this computer's password store, not in a file.",
  storeFile: "This computer has no password store FormAnything can use, so keys are kept in a sealed file in its data folder.",
  assistant: 'Assistant',
  assistantToggle: 'Turn the assistant on',
  assistantHint: "Off until you turn it on. On, the agent dock has an Assistant tab: ask it in words and it runs FormAnything's own commands, the ones the menus and keys run.",
  provider: 'Provider',
  own: 'Your own provider (OpenAI-compatible)…',
  name: 'Name',
  nameHint: 'How the provider is shown in the list.',
  address: 'Address',
  addressFixed: "The provider's own address.",
  addressLocal: 'Any address on your network works, with http:// or https://.',
  addressOwn: 'The base address of an OpenAI-compatible API, such as https://example.com/v1.',
  model: 'Model',
  modelHint: 'Type a model id, or List models to pick from what the provider offers.',
  list: 'List models',
  listing: 'Asking the provider for its models.',
  listed: (n: number) => (n === 1 ? 'The provider offers 1 model.' : `The provider offers ${n} models.`),
  key: 'Key',
  keyNone: 'No key saved',
  keyHeld: (last4: string | null) => (last4 ? `A key ending in ${last4} is saved` : 'A key is saved'),
  keySave: 'Save key',
  keyRemove: 'Remove key',
  keyHint: 'Local servers such as Ollama and LM Studio need no key.',
  save: 'Save',
  remove: 'Remove this provider',
  saved: 'Saved',
  keySaved: 'Key saved',
  keyGone: 'Key removed',
};

export const providersSection: PrefsSection = {
  id: 'providers',
  html: () => `
    <div class="card-head">${icon('assistant')}<h2 id="prefs-providers">${esc(T.title)}</h2><span class="prefs-saved" role="status"></span></div>
    <p>${esc(T.text)}</p>
    <div class="prefs-row">
      <span class="prefs-label">${esc(T.assistant)}</span>
      <label class="prefs-check"><input type="checkbox" data-field="assistant" aria-describedby="prefs-assistant-hint"> ${esc(T.assistantToggle)}</label>
      <p class="prefs-hint" id="prefs-assistant-hint">${esc(T.assistantHint)}</p>
    </div>
    <div class="prefs-row">
      <label class="prefs-label" for="prefs-provider">${esc(T.provider)}</label>
      <select id="prefs-provider" class="input prefs-control prefs-theme" data-field="provider"></select>
      <p class="prefs-hint"></p>
    </div>
    <div class="prefs-row" data-field="name-row" hidden>
      <label class="prefs-label" for="prefs-provider-name">${esc(T.name)}</label>
      <div class="prefs-control"><input id="prefs-provider-name" class="input" type="text" maxlength="80" autocomplete="off" spellcheck="false" data-field="name"></div>
      <p class="prefs-hint">${esc(T.nameHint)}</p>
    </div>
    <div class="prefs-row">
      <label class="prefs-label" for="prefs-provider-url">${esc(T.address)}</label>
      <div class="prefs-control"><input id="prefs-provider-url" class="input mono" type="text" autocomplete="off" spellcheck="false" data-field="url"></div>
      <p class="prefs-hint" data-field="url-hint"></p>
    </div>
    <div class="prefs-row">
      <label class="prefs-label" for="prefs-provider-model">${esc(T.model)}</label>
      <div class="prefs-control field-line"><input id="prefs-provider-model" class="input mono" type="text" list="prefs-provider-models" autocomplete="off" spellcheck="false" data-field="model"><datalist id="prefs-provider-models"></datalist><button class="btn" type="button" data-act="list">${esc(T.list)}</button></div>
      <p class="prefs-hint" data-field="model-hint">${esc(T.modelHint)}</p>
    </div>
    <div class="prefs-row">
      <label class="prefs-label" for="prefs-provider-key">${esc(T.key)}</label>
      <div class="prefs-control field-line"><input id="prefs-provider-key" class="input mono" type="password" autocomplete="off" spellcheck="false" data-field="key"><button class="btn" type="button" data-act="key">${esc(T.keySave)}</button><button class="btn" type="button" data-act="unkey">${esc(T.keyRemove)}</button></div>
      <p class="prefs-hint">${esc(T.keyHint)} <span data-field="store">${esc(T.storeSystem)}</span></p>
    </div>
    <div class="prefs-row">
      <span class="prefs-label"></span>
      <div class="prefs-control field-line"><button class="btn" type="button" data-act="save">${icon('save')}<span>${esc(T.save)}</span></button><button class="btn" type="button" data-act="remove" hidden>${esc(T.remove)}</button></div>
      <p class="prefs-hint" data-field="said" role="status"></p>
    </div>`,
  mount(box) {
    const saved = qs(box, '.prefs-saved');
    const enabled = qs<HTMLInputElement>(box, '[data-field="assistant"]');
    const pick = qs<HTMLSelectElement>(box, '[data-field="provider"]');
    const nameRow = qs(box, '[data-field="name-row"]');
    const name = qs<HTMLInputElement>(box, '[data-field="name"]');
    const url = qs<HTMLInputElement>(box, '[data-field="url"]');
    const urlHint = qs(box, '[data-field="url-hint"]');
    const model = qs<HTMLInputElement>(box, '[data-field="model"]');
    const modelHint = qs(box, '[data-field="model-hint"]');
    const choices = qs<HTMLDataListElement>(box, '#prefs-provider-models');
    const key = qs<HTMLInputElement>(box, '[data-field="key"]');
    const said = qs(box, '[data-field="said"]');
    const removeBtn = qs<HTMLButtonElement>(box, '[data-act="remove"]');
    const unkey = qs<HTMLButtonElement>(box, '[data-act="unkey"]');
    let view: ProvidersView | null = null;
    let shown = '';
    let draft: Provider | null = null;
    let optionsKey = '';

    const say = (text: string, bad = false) => {
      setText(said, text);
      setAttr(said, 'data-tone', bad ? 'down' : null);
    };
    const current = (): Provider | undefined => draft ?? view?.providers.list.find((p) => p.id === shown);
    const local = (p: Provider) => p.kind === 'custom' || !!view?.presets.find((x) => x.id === p.id)?.local;

    const paintOptions = (v: ProvidersView) => {
      const rows = [...v.providers.list.map((p) => [p.id, p.name] as const), ...(draft ? [[draft.id, draft.name || T.own] as const] : []), [NEW, T.own] as const];
      const next = rows.map((r) => r.join('\u0001')).join('\u0002');
      if (next === optionsKey) return;
      optionsKey = next;
      pick.replaceChildren(...rows.map(([id, label]) => {
        const o = document.createElement('option');
        o.value = id;
        o.textContent = label;
        return o;
      }));
    };

    const paintFields = (force: boolean) => {
      const p = current();
      if (!view || !p) return;
      if (pick.value !== p.id) pick.value = p.id;
      const own = p.kind === 'custom';
      nameRow.hidden = !own;
      removeBtn.hidden = !own;
      if (force || document.activeElement !== name) name.value = p.name;
      if (force || document.activeElement !== url) url.value = p.base_url;
      url.readOnly = !local(p);
      setText(urlHint, own ? T.addressOwn : local(p) ? T.addressLocal : T.addressFixed);
      if (force || document.activeElement !== model) model.value = p.model;
      const k = view.keys.find((x) => x.id === p.id);
      const holder = k?.present ? T.keyHeld(k.last4) : T.keyNone;
      if (key.placeholder !== holder) key.placeholder = holder;
      unkey.disabled = !k?.present;
      if (force) {
        key.value = '';
        choices.replaceChildren();
        setText(modelHint, T.modelHint);
      }
    };

    const paint = (v: ProvidersView) => {
      view = v;
      if (enabled.checked !== v.assistant.enabled) enabled.checked = v.assistant.enabled;
      setText(qs(box, '[data-field="store"]'), v.store === 'file' ? T.storeFile : T.storeSystem);
      const first = !shown;
      if (!shown || (!draft && !v.providers.list.some((p) => p.id === shown))) shown = activeProvider(v)?.id ?? v.providers.list[0]?.id ?? '';
      paintOptions(v);
      paintFields(first);
    };

    const edited = (): ProvidersView['providers'] | null => {
      if (!view) return null;
      const p = current();
      if (!p) return null;
      const row: Provider = { ...p, name: name.value.trim() || p.name, base_url: url.value.trim(), model: model.value.trim() };
      const list = view.providers.list.filter((x) => x.id !== row.id);
      const at = view.providers.list.findIndex((x) => x.id === row.id);
      list.splice(at < 0 ? list.length : at, 0, row);
      return { active: row.id, list };
    };

    const save = async () => {
      const providers = edited();
      if (!providers) return;
      soon(saved, '');
      try {
        draft = null;
        const v = await saveProviders({ providers });
        shown = providers.active;
        paint(v);
        paintFields(true);
        flash(saved, T.saved, 2000);
        say('');
      } catch (err) {
        flash(saved, '');
        say(errorText(err), true);
      }
    };

    enabled.addEventListener('change', () => {
      void saveProviders({ assistant: { enabled: enabled.checked } }).then(
        () => flash(saved, T.saved, 2000),
        (err: unknown) => {
          enabled.checked = !enabled.checked;
          say(errorText(err), true);
        },
      );
    });
    pick.addEventListener('change', () => {
      if (!view) return;
      if (pick.value === NEW) {
        draft = { id: nextCustomId(view), kind: 'custom', name: '', base_url: '', model: '', key_ref: '' };
        shown = draft.id;
        paintOptions(view);
        paintFields(true);
        name.focus();
        return;
      }
      draft = null;
      shown = pick.value;
      paintOptions(view);
      paintFields(true);
      void save();
    });
    qs(box, '[data-act="save"]').addEventListener('click', () => void save());
    removeBtn.addEventListener('click', () => {
      if (!view) return;
      const p = current();
      if (!p) return;
      if (draft) {
        draft = null;
        shown = view.providers.active;
        paintOptions(view);
        paintFields(true);
        return;
      }
      const list = view.providers.list.filter((x) => x.id !== p.id);
      shown = '';
      void saveKey(p.id, '').then(() => saveProviders({ providers: { active: view?.providers.active === p.id ? (list[0]?.id ?? '') : (view?.providers.active ?? ''), list } }))
        .then(() => flash(saved, T.saved, 2000), (err: unknown) => say(errorText(err), true));
    });
    qs(box, '[data-act="key"]').addEventListener('click', () => {
      const p = current();
      const value = key.value.trim();
      if (!p || !value) return;
      const go = draft ? save() : Promise.resolve();
      void go.then(() => saveKey(p.id, value)).then(
        () => {
          key.value = '';
          flash(saved, T.keySaved, 2000);
          say('');
        },
        (err: unknown) => say(errorText(err), true),
      );
    });
    unkey.addEventListener('click', () => {
      const p = current();
      if (!p) return;
      void saveKey(p.id, '').then(() => flash(saved, T.keyGone, 2000), (err: unknown) => say(errorText(err), true));
    });
    qs(box, '[data-act="list"]').addEventListener('click', () => {
      const p = current();
      if (!p) return;
      setText(modelHint, T.listing);
      const go = draft || url.value.trim() !== p.base_url ? save() : Promise.resolve();
      void go.then(() => listModels(p.id)).then(
        (rows) => {
          choices.replaceChildren(...rows.map((m) => {
            const o = document.createElement('option');
            o.value = m.id;
            return o;
          }));
          setText(modelHint, T.listed(rows.length));
        },
        (err: unknown) => setText(modelHint, errorText(err)),
      );
    });
    return watchProviders(paint);
  },
};
