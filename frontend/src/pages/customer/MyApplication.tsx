import { ReactNode, useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { applicantApi, session } from '../../api';
import { ApplicationFields, KycFields } from '../../components/forms';
import { Alert, Badge, DOCUMENT_NAMES, STATUS, time, useAction, useLoad } from '../../components/ui';
import type { ApplicantCase, Application, DocumentType, Kyc } from '../../types';

function Section({ title, done, open, onToggle, children }: {
  title: string; done: boolean; open: boolean; onToggle: () => void; children: ReactNode;
}) {
  return (
    <section className="card">
      <button type="button" onClick={onToggle} aria-expanded={open} className="flex w-full items-center justify-between gap-3 text-left">
        <h2 className="font-semibold">{title}</h2>
        <span className="flex items-center gap-3">
          <Badge style={done ? 'bg-green-950 text-green-200' : 'bg-slate-700 text-slate-300'}>{done ? 'Added' : 'To do'}</Badge>
          <span className="text-sm text-blue-400">{open ? 'Close' : done ? 'Edit' : 'Open'}</span>
        </span>
      </button>
      {open && <div className="mt-4">{children}</div>}
    </section>
  );
}

function Progress({ status }: { status: ApplicantCase['status'] }) {
  const steps = ['Fill in and upload', 'Team review', 'Corrections if needed', 'Checks complete'];
  const current = { submitted: 0, in_review: 1, needs_information: 2, complete: 3 }[status];
  return (
    <ol className="grid grid-cols-2 gap-2 sm:grid-cols-4">
      {steps.map((step, i) => (
        <li key={step} aria-current={i === current ? 'step' : undefined}
          className={`border-t-4 pt-2 text-xs font-medium sm:text-sm ${i === current ? 'border-blue-400 text-blue-300' : 'border-slate-600 text-slate-400'}`}>
          {step}
        </li>
      ))}
    </ol>
  );
}

export default function MyApplication() {
  const navigate = useNavigate();
  const me = session.applicant;
  const { data, error, replace } = useLoad(() => applicantApi<ApplicantCase>(''), me?.caseId ?? '', 4000);
  const action = useAction();
  const [open, setOpen] = useState<string | null>(null);
  const [saved, setSaved] = useState('');

  if (!me) return <Navigate to="/track" replace />;
  if (!data) return error ? <Alert>{error}</Alert> : <p>Loading your application...</p>;

  const editable = data.status === 'submitted' || data.status === 'needs_information';
  const update = (path: string, method: string, body: unknown, message: string) =>
    action.run(async () => {
      setSaved('');
      replace(await applicantApi<ApplicantCase>(path, method, body));
      setSaved(message);
      setOpen(null);
    });
  const upload = (type: DocumentType, file: File) => {
    const body = new FormData();
    body.append('document_type', type);
    body.append('file', file);
    update('/documents', 'POST', body, `${DOCUMENT_NAMES[type]} uploaded.`);
  };
  const toggle = (name: string) => () => setOpen(open === name ? null : name);
  const blankKyc: Kyc = {
    occupation: '', annual_income: '', source_of_funds: '', politically_exposed: false,
    foreign_tax_resident: false, additional_details: '', signature_name: '', accepted: false,
  };
  const missing = [
    !data.kyc && 'KYC declaration',
    ...(['identity_proof', 'address_proof'] as const).map(
      (t) => !data.documents.some((d) => d.document_type === t) && DOCUMENT_NAMES[t]),
  ].filter(Boolean);

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Hello, {data.application.full_name}</h1>
        <Badge style={STATUS[data.status].style}>{STATUS[data.status].customer}</Badge>
      </div>
      <Progress status={data.status} />

      <div className="card flex flex-wrap items-center justify-between gap-3 text-sm">
        <div className="min-w-0">
          <p>Case ID: <strong className="break-all font-mono">{data.case_id}</strong></p>
          <p>Access code: <strong className="break-all font-mono">{me.code}</strong></p>
          <p className="mt-1 text-slate-400">Keep both to return to this application.</p>
        </div>
        <button className="btn-secondary" onClick={() => { session.applicant = null; navigate('/'); }}>Sign out</button>
      </div>

      {data.status === 'needs_information' && data.request_message && (
        <section className="rounded-xl border-2 border-amber-600 bg-amber-950 p-4 sm:p-6">
          <h2 className="font-bold text-amber-200">What you need to do</h2>
          <p className="text-xs text-amber-300">Sent {time(data.request_sent_at)}</p>
          <p className="mt-3 whitespace-pre-wrap break-words text-sm">{data.request_message}</p>
        </section>
      )}
      {data.status === 'in_review' && <Alert tone="info">Your application is with our team. This page updates automatically.</Alert>}
      {data.status === 'complete' && <Alert tone="success">Your document checks are complete. This is not yet an account approval.</Alert>}

      <Alert>{action.error || error}</Alert>
      <Alert tone="success">{saved}</Alert>

      <Section title="Account opening form" done open={open === 'form'} onToggle={toggle('form')}>
        {editable ? (
          <ApplicationFields initial={data.application} busy={action.busy} button="Save changes"
            onSave={(form: Application) => update('', 'PUT', form, 'Account form saved.')} />
        ) : <p className="text-sm text-slate-300">Locked while your application is {STATUS[data.status].customer.toLowerCase()}.</p>}
      </Section>

      <Section title="KYC declaration" done={!!data.kyc} open={open === 'kyc'} onToggle={toggle('kyc')}>
        {editable ? (
          <KycFields initial={data.kyc ?? { ...blankKyc, signature_name: '' }} busy={action.busy} button="Sign and save"
            onSave={(kyc) => update('/kyc', 'PUT', kyc, 'KYC declaration saved.')} />
        ) : <p className="text-sm text-slate-300">Signed by {data.kyc?.signature_name ?? 'nobody'}. Locked at this stage.</p>}
      </Section>

      <section className="card space-y-3">
        <h2 className="font-semibold">Your documents</h2>
        <p className="text-sm text-slate-400">Text-based PDF, up to 5 MB. Scans and photos cannot be read.</p>
        {(['identity_proof', 'address_proof'] as const).map((type) => {
          const document = data.documents.find((d) => d.document_type === type);
          return (
            <div key={type} className="rounded-lg border border-dashed border-slate-600 p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="min-w-0">
                  <p className="text-sm font-medium">{DOCUMENT_NAMES[type]}</p>
                  <p className="break-all text-xs text-slate-400">
                    {document ? `${document.filename}, uploaded ${time(document.uploaded_at)}` : 'No file yet'}
                  </p>
                </div>
                {editable && (
                  <label className={`btn-secondary cursor-pointer focus-within:ring-2 ${action.busy ? 'pointer-events-none opacity-50' : ''}`}>
                    {document ? 'Replace file' : 'Choose PDF'}
                    <input type="file" accept="application/pdf,.pdf" className="sr-only" disabled={action.busy}
                      aria-label={`Upload ${DOCUMENT_NAMES[type]}`}
                      onChange={(e) => {
                        const file = e.target.files?.[0];
                        if (file) upload(type, file);
                        e.target.value = '';
                      }} />
                  </label>
                )}
              </div>
            </div>
          );
        })}
      </section>

      {editable && (
        <section className="card space-y-3">
          {missing.length > 0 && <p className="text-sm text-amber-300">Still missing: {missing.join(', ')}. You can send now, but we will ask for these.</p>}
          <button className="btn-primary w-full sm:w-auto" disabled={action.busy}
            onClick={() => update('/check', 'POST', undefined, 'Sent to our team.')}>
            {action.busy ? 'Please wait...' : data.status === 'needs_information' ? 'Resubmit application' : 'Submit application'}
          </button>
        </section>
      )}
    </div>
  );
}
