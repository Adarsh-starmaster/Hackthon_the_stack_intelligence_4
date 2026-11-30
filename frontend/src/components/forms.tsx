import { FormEvent, useState } from 'react';
import type { Application, Kyc } from '../types';

export const EMPTY_APPLICATION: Application = {
  full_name: '', date_of_birth: '', address: '', email: '', phone: '', account_type: 'savings',
};

export const INCOME = {
  under_3_lakh: 'Under 3 lakh', '3_to_10_lakh': '3 to 10 lakh',
  '10_to_25_lakh': '10 to 25 lakh', over_25_lakh: 'Over 25 lakh',
};
export const FUNDS = {
  salary: 'Salary', business: 'Business income', savings: 'Savings',
  pension: 'Pension', family: 'Family support', other: 'Other',
};

interface FormProps<T> {
  initial: T;
  busy: boolean;
  button: string;
  onSave: (value: T) => void;
}

export function ApplicationFields({ initial, busy, button, onSave }: FormProps<Application>) {
  const [value, setValue] = useState(initial);
  const field = (name: keyof Application, label: string, props: object = {}) => (
    <label className="label">
      {label}
      <input className="input" required value={value[name]} {...props}
        onChange={(e) => setValue({ ...value, [name]: e.target.value })} />
    </label>
  );
  const submit = (e: FormEvent) => {
    e.preventDefault();
    onSave(value);
  };
  return (
    <form onSubmit={submit} className="grid gap-4 sm:grid-cols-2">
      <label className="label">
        Account type
        <select className="input" value={value.account_type}
          onChange={(e) => setValue({ ...value, account_type: e.target.value })}>
          <option value="savings">Savings account</option>
          <option value="current">Current account</option>
        </select>
      </label>
      {field('full_name', 'Full name, as on your ID', { minLength: 2, maxLength: 100 })}
      {field('date_of_birth', 'Date of birth', { type: 'date', max: new Date().toISOString().slice(0, 10) })}
      {field('phone', 'Phone number', { type: 'tel', minLength: 7, maxLength: 20, pattern: '[0-9+\\(\\) \\-]+' })}
      {field('email', 'Email', { type: 'email', maxLength: 120 })}
      <div className="sm:col-span-2">
        {field('address', 'Current address', { minLength: 5, maxLength: 250 })}
      </div>
      <div className="sm:col-span-2">
        <button className="btn-primary" disabled={busy}>{button}</button>
      </div>
    </form>
  );
}

export function KycFields({ initial, busy, button, onSave }: FormProps<Kyc>) {
  const [value, setValue] = useState(initial);
  const select = (name: 'annual_income' | 'source_of_funds', label: string, options: Record<string, string>) => (
    <label className="label">
      {label}
      <select className="input" required value={value[name]}
        onChange={(e) => setValue({ ...value, [name]: e.target.value })}>
        <option value="" disabled>Choose one</option>
        {Object.entries(options).map(([key, text]) => <option key={key} value={key}>{text}</option>)}
      </select>
    </label>
  );
  const yesNo = (name: 'politically_exposed' | 'foreign_tax_resident', question: string) => (
    <fieldset className="sm:col-span-2">
      <legend className="label">{question}</legend>
      <div className="mt-1 flex gap-6 text-sm">
        {[false, true].map((answer) => (
          <label key={String(answer)} className="flex items-center gap-2">
            <input type="radio" name={name} checked={value[name] === answer}
              onChange={() => setValue({ ...value, [name]: answer })} />
            {answer ? 'Yes' : 'No'}
          </label>
        ))}
      </div>
    </fieldset>
  );
  const submit = (e: FormEvent) => {
    e.preventDefault();
    const { updated_at: _, ...body } = value;
    onSave(body);
  };
  return (
    <form onSubmit={submit} className="grid gap-4 sm:grid-cols-2">
      <label className="label sm:col-span-2">
        Occupation
        <input className="input" required minLength={2} maxLength={80} value={value.occupation}
          onChange={(e) => setValue({ ...value, occupation: e.target.value })} />
      </label>
      {select('annual_income', 'Yearly income', INCOME)}
      {select('source_of_funds', 'Main source of funds', FUNDS)}
      {yesNo('politically_exposed', 'Are you, or a close family member, a politically exposed person?')}
      {yesNo('foreign_tax_resident', 'Are you a tax resident of another country?')}
      <label className="label sm:col-span-2">
        Details (explain any Yes answer)
        <textarea className="input" rows={2} maxLength={500} value={value.additional_details}
          onChange={(e) => setValue({ ...value, additional_details: e.target.value })} />
      </label>
      <label className="label sm:col-span-2">
        Signature: type your full name
        <input className="input" required minLength={2} maxLength={100} value={value.signature_name}
          onChange={(e) => setValue({ ...value, signature_name: e.target.value })} />
      </label>
      <label className="flex items-start gap-2 text-sm sm:col-span-2">
        <input type="checkbox" required className="mt-1" checked={value.accepted}
          onChange={(e) => setValue({ ...value, accepted: e.target.checked })} />
        I declare that this information is true. (Demonstration only: use invented details.)
      </label>
      <div className="sm:col-span-2">
        <button className="btn-primary" disabled={busy}>{button}</button>
      </div>
    </form>
  );
}
