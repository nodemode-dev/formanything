import { S } from '../strings';
import { EngineError } from '../engine';

export function seconds(value: string | number | null | undefined): number {
  if (value === null || value === undefined || value === '') return 0;
  if (typeof value === 'number') return value > 1e12 ? value / 1000 : value;
  const parsed = Date.parse(value);
  return Number.isNaN(parsed) ? 0 : parsed / 1000;
}

export function ago(value: string | number | null | undefined): string {
  const at = seconds(value);
  if (!at) return S.time.never;
  const d = Date.now() / 1000 - at;
  if (d < 60) return S.time.now;
  if (d < 3600) return S.time.minutes(Math.floor(d / 60));
  if (d < 86400) return S.time.hours(Math.floor(d / 3600));
  if (d < 86400 * 30) return S.time.days(Math.floor(d / 86400));
  return new Date(at * 1000).toLocaleDateString();
}

export function errorText(err: unknown): string {
  return err instanceof Error ? err.message : String(err);
}

export function errorField(err: unknown): string {
  return err instanceof EngineError ? err.field : '';
}
