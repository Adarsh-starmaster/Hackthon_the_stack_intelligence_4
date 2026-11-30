import { ReactNode, useCallback, useEffect, useRef, useState } from 'react';
import type { CaseStatus } from '../types';

export const STATUS: Record<CaseStatus, { customer: string; employee: string; style: string }> = {
  submitted: { customer: 'Not yet sent', employee: 'Being filled in', style: 'bg-slate-700 text-slate-200' },
  in_review: { customer: 'With our team', employee: 'Ready for review', style: 'bg-blue-950 text-blue-200' },
  needs_information: { customer: 'Action needed', employee: 'Waiting for customer', style: 'bg-amber-950 text-amber-200' },
  complete: { customer: 'Checks complete', employee: 'Checks complete', style: 'bg-green-950 text-green-200' },
};

export const DOCUMENT_NAMES = { identity_proof: 'Identity proof', address_proof: 'Address proof' };

export const words = (value: string) => {
  const text = value.replace(/_/g, ' ');
  return text.charAt(0).toUpperCase() + text.slice(1);
};

/** The server stores UTC times without a zone marker. */
export const time = (value?: string | null) =>
  value ? new Date(value.replace(' ', 'T') + 'Z').toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }) : '';

export function Badge({ children, style }: { children: ReactNode; style: string }) {
  return <span className={`inline-block whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-semibold ${style}`}>{children}</span>;
}

export function Alert({ children, tone = 'error' }: { children: ReactNode; tone?: 'error' | 'success' | 'info' }) {
  if (!children) return null;
  const styles = {
    error: 'border-red-800 bg-red-950 text-red-200',
    success: 'border-green-800 bg-green-950 text-green-200',
    info: 'border-blue-800 bg-blue-950 text-blue-100',
  };
  return <div role={tone === 'error' ? 'alert' : 'status'} className={`rounded-lg border p-3 text-sm ${styles[tone]}`}>{children}</div>;
}

/** Load data, and optionally refresh it every few seconds. */
export function useLoad<T>(load: () => Promise<T>, key: string, refreshMs = 0) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState('');
  const loader = useRef(load);
  loader.current = load;
  const version = useRef(0);

  const reload = useCallback(async () => {
    const mine = ++version.current;
    try {
      const result = await loader.current();
      if (mine === version.current) {
        setData(result);
        setError('');
      }
    } catch (problem) {
      if (mine === version.current) setError((problem as Error).message);
    }
  }, []);

  /** Use a newer answer from an action, ignoring any refresh still in flight. */
  const replace = useCallback((value: T) => {
    version.current++;
    setData(value);
  }, []);

  useEffect(() => {
    setData(null);
    reload();
    if (!refreshMs) return;
    const timer = setInterval(reload, refreshMs);
    return () => clearInterval(timer);
  }, [key, refreshMs, reload]);

  return { data, error, reload, replace };
}

/** Run one action at a time and show its error. */
export function useAction() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const run = async (action: () => Promise<void>) => {
    setBusy(true);
    setError('');
    try {
      await action();
      return true;
    } catch (problem) {
      setError((problem as Error).message);
      return false;
    } finally {
      setBusy(false);
    }
  };
  return { busy, error, run };
}
