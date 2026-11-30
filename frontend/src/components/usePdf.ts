import { useEffect, useState } from 'react';
import { documentUrl } from '../api';

/** Fetch one PDF with the reviewer token and release it when no longer shown. */
export function usePdf(documentId: string) {
  const [url, setUrl] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    let made = '';
    let closed = false;
    setUrl('');
    setError('');
    documentUrl(documentId)
      .then((u) => {
        made = u;
        if (closed) URL.revokeObjectURL(u);
        else setUrl(u);
      })
      .catch((e) => !closed && setError(e.message));
    return () => {
      closed = true;
      if (made) URL.revokeObjectURL(made);
    };
  }, [documentId]);

  return { url, error };
}
