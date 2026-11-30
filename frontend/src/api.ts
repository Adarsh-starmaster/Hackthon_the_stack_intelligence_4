// The only place the browser talks to the backend.
const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

// SIMULATED sign-in. sessionStorage is per tab, so a customer tab and an
// employee tab can be shown side by side.
export const session = {
  get applicant(): { caseId: string; code: string } | null {
    const raw = sessionStorage.getItem('applicant');
    return raw ? JSON.parse(raw) : null;
  },
  set applicant(value: { caseId: string; code: string } | null) {
    if (value) sessionStorage.setItem('applicant', JSON.stringify(value));
    else sessionStorage.removeItem('applicant');
  },
  get token(): string {
    return sessionStorage.getItem('reviewer') ?? '';
  },
  set token(value: string) {
    if (value) sessionStorage.setItem('reviewer', value);
    else sessionStorage.removeItem('reviewer');
  },
};

async function send(path: string, init: RequestInit = {}): Promise<Response> {
  let response: Response;
  try {
    response = await fetch(BASE + path, init);
  } catch {
    throw new ApiError('Cannot reach the server. Check that the backend is running.', 0);
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = body?.detail;
    const message = Array.isArray(detail)
      ? detail
          .map((d) => `${String(d.loc?.at(-1) ?? 'input').replace(/_/g, ' ')}: ${d.msg}`)
          .join('. ')
      : detail || `Something went wrong (${response.status}).`;
    throw new ApiError(message, response.status);
  }
  return response;
}

async function call<T>(path: string, method: string, headers: Record<string, string>, body?: unknown): Promise<T> {
  const form = body instanceof FormData;
  const response = await send(path, {
    method,
    headers: body && !form ? { ...headers, 'Content-Type': 'application/json' } : headers,
    body: form ? body : body ? JSON.stringify(body) : undefined,
  });
  return response.json();
}

export function applicantApi<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const me = session.applicant;
  return call<T>(`/cases/${encodeURIComponent(me?.caseId ?? '')}${path}`, method, { 'X-Access-Code': me?.code ?? '' }, body);
}

export function createCase<T>(body: unknown): Promise<T> {
  return call<T>('/cases', 'POST', {}, body);
}

export function reviewApi<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  return call<T>(`/review${path}`, method, { 'X-Reviewer-Token': session.token }, body);
}

/** PDFs need the token header, so they are fetched and shown from memory. */
export async function documentUrl(documentId: string): Promise<string> {
  const response = await send(`/review/documents/${documentId}/file`, {
    headers: { 'X-Reviewer-Token': session.token },
  });
  return URL.createObjectURL(await response.blob());
}
