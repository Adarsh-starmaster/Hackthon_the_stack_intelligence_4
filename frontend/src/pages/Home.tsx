import { Link } from 'react-router-dom';

const STEPS = [
  ['1. Customer applies', 'Account form, KYC declaration and two PDF documents.'],
  ['2. System checks', 'Fixed rules and AI find missing items and mismatches, with source text.'],
  ['3. Employee decides', 'Each finding is accepted or rejected by a person.'],
  ['4. One clear request', 'The customer gets a single list, corrects it and resubmits.'],
];

export default function Home() {
  return (
    <div className="space-y-6">
      <section className="rounded-2xl bg-brand-900 p-6 text-white sm:p-10">
        <h1 className="text-2xl font-bold sm:text-4xl">One clear request instead of several rounds of back-and-forth</h1>
        <p className="mt-3 max-w-2xl text-blue-100">Account opening and KYC document checks for a fictional bank.</p>
      </section>
      <div className="grid gap-4 md:grid-cols-2">
        <section className="card">
          <h2 className="text-xl font-bold">Customer</h2>
          <p className="mt-1 text-sm text-slate-300">Open an account, upload your documents and follow your application.</p>
          <div className="mt-4 flex flex-wrap gap-3">
            <Link to="/apply" className="btn-primary">Open an account</Link>
            <Link to="/track" className="btn-secondary">Track my application</Link>
          </div>
        </section>
        <section className="card">
          <h2 className="text-xl font-bold">Bank employee</h2>
          <p className="mt-1 text-sm text-slate-300">Receive applications, check the evidence and send one correction request.</p>
          <div className="mt-4"><Link to="/employee" className="btn-primary">Employee sign in</Link></div>
        </section>
      </div>
      <ol className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {STEPS.map(([title, text]) => (
          <li key={title} className="card">
            <h3 className="font-semibold">{title}</h3>
            <p className="mt-1 text-sm text-slate-300">{text}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}
