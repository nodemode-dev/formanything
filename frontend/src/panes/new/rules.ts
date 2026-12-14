import { S } from '../../shell';

const N = S.new;

export type FieldName = 'name' | 'id' | 'folder' | 'identifier' | 'kind' | 'summary' | 'licence' | 'hue' | 'window_port' | 'engine_port';

export const FIELDS: FieldName[] = ['name', 'id', 'folder', 'identifier', 'kind', 'summary', 'licence', 'hue', 'window_port', 'engine_port'];

const NAME = /^[A-Za-z][A-Za-z0-9]{1,39}$/;
const ID = /^[a-z][a-z0-9]{1,31}$/;
const IDENTIFIER = /^[a-z0-9]+(\.[a-z0-9-]+)+$/;
const KIND = /^[a-z][a-z-]{1,23}$/;
const SPDX = /^[A-Za-z0-9][A-Za-z0-9.+-]{1,40}$/;

export function idFrom(name: string): string {
  let out = name
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]+/g, '')
    .replace(/^[^a-z]+/, '')
    .slice(0, 32);
  if (out.length === 1) out = `${out}app`;
  return out;
}

export function identifierFrom(id: string): string {
  return id ? `ai.nodemode.${id}` : '';
}

function port(value: string): string {
  if (!value) return '';
  const n = Number(value);
  return Number.isInteger(n) && n >= 1024 && n <= 65535 ? '' : N.badPort;
}

export function problems(v: Record<FieldName, string>): Partial<Record<FieldName, string>> {
  const out: Partial<Record<FieldName, string>> = {};
  if (!v.name) out.name = N.required;
  else if (!NAME.test(v.name)) out.name = N.badName;
  if (!v.id) out.id = N.required;
  else if (!ID.test(v.id)) out.id = N.badId;
  if (!v.folder) out.folder = N.required;
  if (v.identifier && !IDENTIFIER.test(v.identifier)) out.identifier = N.badIdentifier;
  if (v.kind && !KIND.test(v.kind)) out.kind = N.badKind;
  if (v.hue && !/^#[0-9a-fA-F]{6}$/.test(v.hue)) out.hue = N.badHue;
  if (!v.licence) out.licence = N.required;
  else if (!SPDX.test(v.licence)) out.licence = N.badLicence;
  const w = port(v.window_port);
  const e = port(v.engine_port);
  if (w) out.window_port = w;
  if (e) out.engine_port = e;
  if (!w && !e && v.window_port && v.engine_port && [Number(v.window_port), Number(v.window_port) + 1].includes(Number(v.engine_port))) out.engine_port = N.samePort;
  return out;
}
