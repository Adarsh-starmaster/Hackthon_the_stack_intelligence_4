import { useEffect, useState } from 'react';
import { Link, Navigate, useParams } from 'react-router-dom';
import { reviewApi, session } from '../../api';
import FullApplication, { ApplicationDetails, KycDetails } from '../../components/FullApplication';
import { usePdf } from '../../components/usePdf';
import { Alert, Badge, DOCUMENT_NAMES, STATUS, time, useAction, useLoad, words } from '../../components/ui';
import type { BankDocument, Evidence, Finding, ReviewCase } from '../../types';

const SEVERITY = {
  high: 'bg-red-950 text-red-200', medium: 'bg-amber-950 text-amber-200',
  low: 'bg-yellow-950 text-yellow-200', info: 'bg-slate-700 text-slate-300',
};
const SOURCE = { rule: 'Fixed rule', lookup: 'Fixed lookup', ai: 'AI suggestion', mock: 'Simulated AI' };

function Quote({ item, documents, onView }: { item: Evidence; documents: BankDocument[]; onView: (d: BankDocument) => void }) {
  const document = documents.find((d) => d.document_id === item.document_id);
  const origin = document
    ? `${DOCUMENT_NAMES[document.document_type]}, page ${item.page_number}`
    : words(item.source_type);
  return (
    <li className="rounded-lg bg-slate-900 p-2">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
        <span>{origin}{!item.verified && <strong className="text-red-400"> · not verified</strong>}</span>
        {document && <button className="font-semibold text-blue-400 underline" onClick={() => onView(document)}>Open PDF</button>}
      </div>
      <blockquote className="mt-1 break-words font-mono text-sm">{item.source_quote}</blockquote>
    </li>
  );
}

function FindingCard({ finding, documents, locked, busy, onDecide, onView }: {
  finding: Finding; documents: BankDocument[]; locked: boolean; busy: boolean;
  onDecide: (decision: 'accepted' | 'rejected', note: string) => void; onView: (d: BankDocument) => void;
}) {
  const [note, setNote] = useState(finding.reviewer_note);
  const harmless = finding.finding_type === 'likely_harmless_variation';
  const border = { pending: 'border-slate-700', accepted: 'border-green-500', rejected: 'border-slate-600 opacity-75' };
  return (
    <article className={`rounded-xl border-2 bg-slate-800 p-4 ${border[finding.status]}`}>
      <div className="flex flex-wrap items-center gap-2">
        <Badge style={SEVERITY[finding.severity]}>{harmless ? 'Likely harmless' : `${words(finding.severity)} severity`}</Badge>
        <Badge style="bg-blue-950 text-blue-300">{finding.rule_id} · {SOURCE[finding.source]}</Badge>
        {finding.status !== 'pending' && <Badge style="bg-green-950 text-green-200">{words(finding.status)}</Badge>}
      </div>
      <h3 className="mt-2 font-semibold">{words(finding.finding_type)}: {words(finding.field_name).toLowerCase()}</h3>
      <p className="mt-1 text-sm">{finding.explanation}</p>
      {finding.evidence.length > 0 ? (
        <ul className="mt-3 grid gap-2 sm:grid-cols-2">
          {finding.evidence.map((item, i) => <Quote key={i} item={item} documents={documents} onView={onView} />)}
        </ul>
      ) : <p className="mt-2 text-xs text-slate-400">No source text: the item is missing or could not be read.</p>}
      <p className="mt-3 text-xs text-slate-400">If accepted, the customer is told: {finding.applicant_text}</p>
      {!locked && (
        <div className="mt-3 flex flex-col gap-2 sm:flex-row">
          <input className="input !mt-0" maxLength={500} placeholder="Internal note (optional)" aria-label="Internal note"
            value={note} onChange={(e) => setNote(e.target.value)} />
          <div className="flex gap-2">
            <button className={finding.status === 'accepted' ? 'btn-primary' : 'btn-secondary'} disabled={busy}
              aria-pressed={finding.status === 'accepted'} onClick={() => onDecide('accepted', note)}>Accept</button>
            <button className={finding.status === 'rejected' ? 'btn-primary' : 'btn-secondary'} disabled={busy}
              aria-pressed={finding.status === 'rejected'} onClick={() => onDecide('rejected', note)}>Reject</button>
          </div>
        </div>
      )}
      {locked && finding.reviewer_note && <p className="mt-2 text-xs">Note: {finding.reviewer_note}</p>}
    </article>
  );
}

function Viewer({ document, onClose }: { document: BankDocument; onClose: () => void }) {
  const { url, error } = usePdf(document.document_id);
  useEffect(() => {
    const escape = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', escape);
    return () => window.removeEventListener('keydown', escape);
  }, [onClose]);
  return (
    <div className="fixed inset-0 z-20 flex items-center justify-center bg-black/75 p-3" role="dialog" aria-modal="true" aria-label={document.filename}>
      <div className="flex h-full w-full max-w-4xl flex-col rounded-xl bg-slate-800 p-3">
        <div className="flex items-center justify-between gap-3 pb-2">
          <p className="min-w-0 break-all text-sm font-semibold">{DOCUMENT_NAMES[document.document_type]}: {document.filename}</p>
          <div className="flex gap-2">
            {url && <a className="btn-secondary" href={url} download={document.filename}>Download</a>}
            <button autoFocus className="btn-primary" onClick={onClose}>Close</button>
          </div>
        </div>
        <Alert>{error}</Alert>
        {url ? <iframe title="Document preview" src={url} className="w-full flex-1 rounded border" /> : !error && <p>Loading document...</p>}
      </div>
    </div>
  );
}

export default function CaseReview() {
  const { caseId = '' } = useParams();
  const { data, error, replace } = useLoad(() => reviewApi<ReviewCase>(`/cases/${encodeURIComponent(caseId)}`), caseId, 4000);
  const action = useAction();
  const [viewing, setViewing] = useState<BankDocument | null>(null);
  const [message, setMessage] = useState('');
  const [view, setView] = useState<'findings' | 'full'>('findings');
  const requestId = data?.request?.request_id;

  // Load the draft into the editor once, so refreshes do not overwrite edits.
  useEffect(() => setMessage(data?.request?.request_text ?? ''), [requestId]);

  if (!session.token) return <Navigate to="/employee" replace />;
  if (!data) return error ? <Alert>{error}</Alert> : <p>Loading application...</p>;

  const act = (path: string, method: string, body?: unknown) =>
    action.run(async () => replace(await reviewApi<ReviewCase>(path, method, body)));
  const reviewing = data.status === 'in_review';
  const pending = data.findings.filter((f) => f.status === 'pending').length;
  const accepted = data.findings.filter((f) => f.status === 'accepted').length;
  const draft = data.request?.status === 'draft' ? data.request : null;
  const base = `/cases/${data.case_id}`;

  return (
    <div className="space-y-4">
      <Link to="/employee/cases" className="text-sm font-semibold text-blue-400">Back to all applications</Link>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <h1 className="text-2xl font-bold">{data.application.full_name || 'Applicant'}</h1>
          <p className="break-words text-xs text-slate-400">
            {data.case_id}{data.submitted_at && ` · received ${time(data.submitted_at)} · submission ${data.check_round}`} · AI mode: {data.ai_mode}
          </p>
        </div>
        <Badge style={STATUS[data.status].style}>{STATUS[data.status].employee}</Badge>
      </div>
      <Alert>{action.error || error}</Alert>

      <div className="flex flex-wrap gap-2" role="group" aria-label="Choose what to look at">
        {([['findings', `Findings (${data.findings.length})`], ['full', 'Full application']] as const).map(([key, text]) => (
          <button key={key} aria-pressed={view === key} onClick={() => setView(key)}
            className={view === key ? 'btn-primary' : 'btn-secondary'}>{text}</button>
        ))}
      </div>

      {view === 'full' ? <FullApplication data={data} /> : (
      <div className="grid gap-4 lg:grid-cols-3">
        <div className="space-y-4 lg:col-span-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-bold">Findings ({data.findings.length})</h2>
            {reviewing && <p className="text-sm text-slate-300">{pending} to decide · {accepted} accepted</p>}
          </div>
          {data.check_round === 0 && <div className="card text-sm">The customer has not submitted yet.</div>}
          {data.check_round > 0 && data.findings.length === 0 && (
            <Alert tone="success">No issues were found. Check the documents, then complete the checks.</Alert>
          )}
          {data.findings.map((f) => (
            <FindingCard key={f.finding_id} finding={f} documents={data.document_history} locked={!reviewing}
              busy={action.busy} onView={setViewing}
              onDecide={(decision, note) => act(`/findings/${f.finding_id}`, 'PATCH', { decision, note })} />
          ))}

          {reviewing && (
            <section className="card space-y-3">
              <h2 className="font-semibold">Next step</h2>
              {pending > 0 ? <p className="text-sm text-slate-300">Decide every finding first.</p> : accepted > 0 ? (
                <>
                  <button className={draft ? 'btn-secondary' : 'btn-primary'} disabled={action.busy}
                    onClick={() => act(`${base}/draft`, 'POST')}>{draft ? 'Draft again' : `Draft one request (${accepted} items)`}</button>
                  {draft && (
                    <>
                      <label className="label">
                        Check and edit the message ({draft.drafted_by === 'ai' ? 'drafted by AI' : 'built from template'})
                        <textarea className="input font-sans" rows={12} maxLength={6000} value={message} onChange={(e) => setMessage(e.target.value)} />
                      </label>
                      <button className="btn-primary" disabled={action.busy || message.trim().length < 10}
                        onClick={() => act(`${base}/send`, 'POST', { request_id: draft.request_id, request_text: message })}>
                        Send to customer
                      </button>
                    </>
                  )}
                </>
              ) : (
                <>
                  <p className="text-sm text-slate-300">Nothing needs to be requested from the customer.</p>
                  <button className="btn-primary" disabled={action.busy} onClick={() => act(`${base}/complete`, 'POST')}>Mark checks complete</button>
                </>
              )}
            </section>
          )}
          {data.status === 'needs_information' && data.request && (
            <section className="card">
              <h2 className="font-semibold">Request sent {time(data.request.sent_at)}</h2>
              <p className="mt-2 whitespace-pre-wrap break-words text-sm">{data.request.request_text}</p>
            </section>
          )}
        </div>

        <aside className="space-y-4">
          <section className="card">
            <h2 className="font-semibold">Documents received</h2>
            {data.document_history.length === 0 && <p className="mt-2 text-sm text-slate-400">None yet.</p>}
            <ul className="mt-2 space-y-2">
              {data.document_history.map((d) => (
                <li key={d.document_id}>
                  <button className="w-full rounded-lg border border-slate-700 p-2 text-left hover:border-blue-400" onClick={() => setViewing(d)}>
                    <span className="flex justify-between gap-2 text-sm font-medium">
                      {DOCUMENT_NAMES[d.document_type]}
                      {!d.is_current && <Badge style="bg-slate-700 text-slate-400">Replaced</Badge>}
                    </span>
                    <span className="block break-all text-xs text-slate-400">
                      {d.filename} · {Math.max(1, Math.round(d.size_bytes / 1024))} KB · {time(d.uploaded_at)}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          </section>
          <ApplicationDetails application={data.application} />
          <KycDetails kyc={data.kyc} />
          {data.previous_requests.length > 0 && (
            <section className="card">
              <h2 className="font-semibold">Earlier requests</h2>
              {data.previous_requests.map((r) => (
                <details key={r.request_id} className="mt-2 text-sm">
                  <summary className="cursor-pointer">Sent {time(r.sent_at)}</summary>
                  <p className="mt-1 whitespace-pre-wrap break-words">{r.request_text}</p>
                </details>
              ))}
            </section>
          )}
          <details className="card">
            <summary className="cursor-pointer font-semibold">Activity log ({data.audit.length})</summary>
            <ol className="mt-2 space-y-2 text-xs">
              {data.audit.map((event, i) => (
                <li key={i}><strong>{words(event.action)}</strong> by {event.actor_label}
                  <span className="block text-slate-400">{time(event.created_at)}</span></li>
              ))}
            </ol>
          </details>
        </aside>
      </div>
      )}
      {viewing && <Viewer document={viewing} onClose={() => setViewing(null)} />}
    </div>
  );
}
