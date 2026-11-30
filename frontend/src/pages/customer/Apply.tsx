import { useNavigate } from 'react-router-dom';
import { createCase, session } from '../../api';
import { ApplicationFields, EMPTY_APPLICATION } from '../../components/forms';
import { Alert, useAction } from '../../components/ui';

export default function Apply() {
  const navigate = useNavigate();
  const { busy, error, run } = useAction();
  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <h1 className="text-2xl font-bold">Account opening form</h1>
      <Alert tone="info">This is a demonstration. Enter invented details only, never your real information.</Alert>
      <Alert>{error}</Alert>
      <div className="card">
        <ApplicationFields initial={EMPTY_APPLICATION} busy={busy} button="Save and continue"
          onSave={(form) => run(async () => {
            const made = await createCase<{ case_id: string; access_code: string }>(form);
            session.applicant = { caseId: made.case_id, code: made.access_code };
            navigate('/my');
          })} />
      </div>
    </div>
  );
}
