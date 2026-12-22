import { esc, icon, qs, setAttr, setText } from '../../shell';
import { NB } from './strings';

export interface PreviewValues {
  name: string;
  id: string;
  folder: string;
  identifier: string;
  kind: string;
  stack: string;
  stackName: string;
  summary: string;
  licence: string;
  window_port: string;
  engine_port: string;
}

const ROWS: Array<[string, string]> = [
  ['folder', NB.pv.folder],
  ['identifier', NB.pv.identifier],
  ['kind', NB.pv.kind],
  ['stack', NB.pv.stack],
  ['licence', NB.pv.licence],
  ['ports', NB.pv.ports],
  ['idea', NB.pv.idea],
];

export function previewHtml(): string {
  return `
    <aside class="new-preview" aria-labelledby="new-preview-title">
      <div class="new-preview-head">
        <span class="new-preview-icon" aria-hidden="true">${icon('project')}</span>
        <div class="new-preview-text"><b class="new-preview-name" id="new-preview-title">&nbsp;</b><p class="new-preview-summary">&nbsp;</p></div>
      </div>
      <div class="section-title">${esc(NB.pv.made)}</div>
      <dl class="new-preview-rows">${ROWS.map(([k, label]) => `<dt>${esc(label)}</dt><dd class="mono" data-pv="${k}">&nbsp;</dd>`).join('')}</dl>
      <div class="section-title">${esc(NB.pv.files)}</div>
      <div class="new-preview-tree mono" aria-hidden="true">${NB.pv.tree.map((_, i) => `<span data-tree="${i}">&nbsp;</span>`).join('')}</div>
      <p class="new-preview-note">${esc(NB.pv.note)}</p>
    </aside>`;
}

function line(box: HTMLElement, key: string, text: string, empty: boolean): void {
  const dd = qs(box, `[data-pv="${key}"]`);
  setText(dd, text);
  setAttr(dd, 'title', text);
  setAttr(dd, 'data-empty', empty ? '' : null);
}

export function paintPreview(box: HTMLElement, v: PreviewValues, ideaName: string): void {
  const id = v.id || NB.pv.idPlaceholder;
  setText(qs(box, '.new-preview-name'), v.name || NB.pv.namePlaceholder);
  setAttr(qs(box, '.new-preview-name'), 'data-empty', v.name ? null : '');
  setText(qs(box, '.new-preview-summary'), v.summary || NB.pv.summaryPlaceholder);
  setAttr(qs(box, '.new-preview-summary'), 'data-empty', v.summary ? null : '');
  const folder = v.folder ? `${v.folder.replace(/[\\/]+$/, '')}/${id}/` : NB.pv.folderEmpty;
  line(box, 'folder', folder, !v.folder);
  line(box, 'identifier', v.identifier || `ai.nodemode.${id}`, !v.identifier);
  line(box, 'kind', v.kind || NB.pv.none, !v.kind);
  line(box, 'stack', v.stackName, false);
  line(box, 'licence', v.licence || NB.pv.none, !v.licence);
  const w = Number(v.window_port);
  const ports = v.window_port || v.engine_port ? NB.pv.portsText(v.window_port || NB.pv.auto, Number.isInteger(w) && w > 0 ? String(w + 1) : NB.pv.auto, v.engine_port || NB.pv.auto) : NB.pv.portsAuto;
  line(box, 'ports', ports, !(v.window_port || v.engine_port));
  line(box, 'idea', ideaName || NB.pv.blank, !ideaName);
  NB.pv.tree.forEach((t, i) => setText(qs(box, `[data-tree="${i}"]`), t.replaceAll('{id}', id).replace('{engine}', NB.kit.folders[v.stack] ?? 'backend')));
}
