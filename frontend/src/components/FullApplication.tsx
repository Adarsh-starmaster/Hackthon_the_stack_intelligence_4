import type { Application, BankDocument, Evidence, Kyc, ReviewCase } from '../types';
import { FUNDS, INCOME } from './forms';
import { Alert, DOCUMENT_NAMES, time, words } from './ui';
import { usePdf } from './usePdf';

function Details({ title, rows }: { title: string; rows: [string, string][] }) {
  return (
    <section className="card">
      <h2 className="font-semibold">{title}</h2>
      <dl className="mt-2 space-y-1 text-sm">
        {rows.map(([label, value]) => (
          <div key={label} className="flex justify-between gap-3">
            <dt className="text-slate-400">{label}</dt>
            <dd className="min-w-0 break-words text-right">{value || 'None'}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

export function ApplicationDetails({ application: a }: { application: Application }) {
  return (
    <Details title="Account opening form" rows={[
      ['Account', words(a.account_type)], ['Name', a.full_name], ['Date of birth', a.date_of_birth],
      ['Address', a.address], ['Email', a.email], ['Phone', a.phone]]} />
  );
}

export function KycDetails({ kyc }: { kyc: Kyc | null }) {
  if (!kyc) return <section className="card text-sm text-slate-400">No KYC declaration yet.</section>;
  return (
    <Details title="KYC declaration" rows={[
      ['Occupation', kyc.occupation],
      ['Yearly income', INCOME[kyc.annual_income as keyof typeof INCOME]],
      ['Source of funds', FUNDS[kyc.source_of_funds as keyof typeof FUNDS]],
      ['Politically exposed', kyc.politically_exposed ? 'Yes' : 'No'],
      ['Foreign tax resident', kyc.foreign_tax_resident ? 'Yes' : 'No'],
      ['Details', kyc.additional_details],
      ['Declaration accepted', kyc.accepted ? 'Yes' : 'No'],
      ['Signed by', kyc.signature_name],
      ['Last saved', time(kyc.updated_at)]]} />
  );
}

function FullDocument({ document, fields, checked }: {
  document: BankDocument; fields: Evidence[]; checked: boolean;
}) {
  const { url, error } = usePdf(document.document_id);
  const name = DOCUMENT_NAMES[document.document_type];
  return (
    <section className="card space-y-3">
      <div>
        <h2 className="font-semibold">{name}</h2>
        <p className="break-words text-xs text-slate-400">{document.filename} · uploaded {time(document.uploaded_at)}</p>
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <Alert>{error}</Alert>
          {url ? <iframe title={`${name} preview`} src={url} className="h-96 w-full rounded border border-slate-700" />
            : !error && <p className="text-sm">Loading document...</p>}
          {url && <a className="mt-2 inline-block text-sm font-semibold text-blue-400 underline" href={url} download={document.filename}>Download PDF</a>}
        </div>
        <div>
          <h3 className="text-sm font-semibold">Details read from this document</h3>
          {fields.length === 0 ? (
            <p className="mt-2 text-sm text-slate-400">{checked ? 'No details could be read.' : 'Not checked yet.'}</p>
          ) : (
            <dl className="mt-2 space-y-2 text-sm">
              {fields.map((f, i) => (
                <div key={i} className="rounded-lg bg-slate-900 p-2">
                  <dt className="text-xs text-slate-400">{words(f.field_name)} · page {f.page_number}</dt>
                  <dd className="break-words">{f.field_value}</dd>
                  {!f.verified && <dd className="text-xs font-semibold text-red-400">Not verified against the document</dd>}
                </div>
              ))}
            </dl>
          )}
        </div>
      </div>
    </section>
  );
}

/** Everything the customer submitted, whether or not a problem was found. */
export default function FullApplication({ data }: { data: ReviewCase }) {
  return (
    <div className="space-y-4">
      <div className="grid gap-4 md:grid-cols-2">
        <ApplicationDetails application={data.application} />
        <KycDetails kyc={data.kyc} />
      </div>
      {(['identity_proof', 'address_proof'] as const).map((type) => {
        const document = data.documents.find((d) => d.document_type === type);
        if (!document) {
          return <section key={type} className="card text-sm text-slate-400">{DOCUMENT_NAMES[type]}: not uploaded.</section>;
        }
        return (
          <FullDocument key={document.document_id} document={document} checked={data.check_round > 0}
            fields={data.fields.filter((f) => f.document_id === document.document_id)} />
        );
      })}
    </div>
  );
}
