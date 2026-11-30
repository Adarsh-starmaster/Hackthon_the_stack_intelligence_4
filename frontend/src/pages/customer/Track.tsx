import { FormEvent, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { applicantApi, session } from '../../api';
import { Alert, useAction } from '../../components/ui';

export default function Track() {
  const navigate = useNavigate();
  const [caseId, setCaseId] = useState('');
  const [code, setCode] = useState('');
  const { busy, error, run } = useAction();
  const submit = (e: FormEvent) => {
    e.preventDefault();
    run(async () => {
      session.applicant = { caseId: caseId.trim().toUpperCase(), code: code.trim() };
      try {
        await applicantApi('');
      } catch (problem) {
        session.applicant = null;
        throw problem;
      }
      navigate('/my');
    });
  };
  return (
    <form onSubmit={submit} className="card mx-auto max-w-md space-y-4">
      <h1 className="text-xl font-bold">Track my application</h1>
      <Alert>{error}</Alert>
      <label className="label">Case ID
        <input className="input" required value={caseId} onChange={(e) => setCaseId(e.target.value)} placeholder="CASE-..." />
      </label>
      <label className="label">Access code
        <input className="input" required value={code} onChange={(e) => setCode(e.target.value)} />
      </label>
      <button className="btn-primary w-full" disabled={busy}>View application</button>
    </form>
  );
}
