import { FormEvent, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { reviewApi, session } from '../../api';
import { Alert, useAction } from '../../components/ui';

export default function Login() {
  const navigate = useNavigate();
  const [token, setToken] = useState('');
  const { busy, error, run } = useAction();
  const submit = (e: FormEvent) => {
    e.preventDefault();
    run(async () => {
      session.token = token.trim();
      try {
        await reviewApi('/cases');
      } catch (problem) {
        session.token = '';
        throw problem;
      }
      navigate('/employee/cases');
    });
  };
  return (
    <form onSubmit={submit} className="card mx-auto max-w-md space-y-4">
      <h1 className="text-xl font-bold">Employee sign in</h1>
      <p className="text-sm text-slate-400">Simulated access. The token is REVIEWER_TOKEN in backend/.env.</p>
      <Alert>{error}</Alert>
      <label className="label">Reviewer token
        <input className="input" type="password" required autoComplete="off" value={token} onChange={(e) => setToken(e.target.value)} />
      </label>
      <button className="btn-primary w-full" disabled={busy}>Sign in</button>
    </form>
  );
}
