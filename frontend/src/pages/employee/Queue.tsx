import { useRef, useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { reviewApi, session } from '../../api';
import { Alert, Badge, STATUS, time, useLoad, words } from '../../components/ui';
import type { CaseStatus, CaseSummary } from '../../types';

const TABS: (CaseStatus | 'all')[] = ['in_review', 'needs_information', 'submitted', 'complete', 'all'];

export default function Queue() {
  const navigate = useNavigate();
  const [tab, setTab] = useState<CaseStatus | 'all'>('in_review');
  const { data, error } = useLoad(() => reviewApi<CaseSummary[]>('/cases'), 'queue', 4000);
  // Submissions present when the page opened. Anything later is marked as new.
  const seen = useRef<Set<string> | null>(null);
  if (data && !seen.current) seen.current = new Set(data.map((c) => `${c.case_id}:${c.check_round}`));

  if (!session.token) return <Navigate to="/employee" replace />;
  const rows = data?.filter((c) => tab === 'all' || c.status === tab) ?? [];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Applications received</h1>
          <p className="text-sm text-slate-400">New submissions appear here within a few seconds.</p>
        </div>
        <button className="btn-secondary" onClick={() => { session.token = ''; navigate('/'); }}>Sign out</button>
      </div>
      <div className="flex flex-wrap gap-2" role="group" aria-label="Filter by status">
        {TABS.map((t) => (
          <button key={t} aria-pressed={tab === t} onClick={() => setTab(t)}
            className={tab === t ? 'btn-primary' : 'btn-secondary'}>
            {t === 'all' ? 'All' : STATUS[t].employee} ({data?.filter((c) => t === 'all' || c.status === t).length ?? 0})
          </button>
        ))}
      </div>
      <Alert>{error}</Alert>
      {!data && !error && <p>Loading...</p>}
      {data && rows.length === 0 && <div className="card text-sm text-slate-400">No applications in this list.</div>}
      <ul className="space-y-3">
        {rows.map((c) => {
          const isNew = c.status === 'in_review' && !seen.current?.has(`${c.case_id}:${c.check_round}`);
          return (
            <li key={c.case_id}>
              <Link to={`/employee/cases/${c.case_id}`} className="card flex flex-wrap items-center justify-between gap-3 hover:border-blue-400">
                <div className="min-w-0">
                  <p className="font-semibold">
                    {c.applicant_label}{' '}
                    {isNew && <Badge style="bg-brand-600 text-white">{c.check_round > 1 ? 'Resubmitted' : 'New'}</Badge>}
                  </p>
                  <p className="break-words text-xs text-slate-400">
                    {c.case_id} · {words(c.account_type)} account · {c.document_count} of 2 documents
                  </p>
                  <p className="text-xs text-slate-400">
                    {c.submitted_at ? `Received ${time(c.submitted_at)}` : `Started ${time(c.created_at)}`}
                    {c.check_round > 1 && ` · submission ${c.check_round}`}
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  {c.status === 'in_review' && (
                    <Badge style="bg-slate-700 text-slate-200">{c.finding_count} {c.finding_count === 1 ? 'finding' : 'findings'}, {c.pending_count} to decide</Badge>
                  )}
                  <Badge style={STATUS[c.status].style}>{STATUS[c.status].employee}</Badge>
                </div>
              </Link>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
