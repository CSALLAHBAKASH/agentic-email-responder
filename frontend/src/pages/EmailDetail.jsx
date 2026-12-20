import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { getEmail, approveEmail, dismissEmail } from '../lib/api';
import AgentTrace from '../components/AgentTrace';

export default function EmailDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [state, setState] = useState('loading');
  const [email, setEmail] = useState(null);
  const [draftText, setDraftText] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    setState('loading');
    getEmail(id)
      .then((data) => {
        setEmail(data);
        setDraftText(data.draft_text || '');
        setState('ready');
      })
      .catch(() => setState('error'));
  }, [id]);

  async function handleApprove() {
    setSubmitting(true);
    try {
      await approveEmail(id, draftText);
      navigate('/');
    } catch (err) {
      alert(err.message);
      setSubmitting(false);
    }
  }

  async function handleDismiss() {
    setSubmitting(true);
    try {
      await dismissEmail(id);
      navigate('/');
    } catch (err) {
      alert(err.message);
      setSubmitting(false);
    }
  }

  if (state === 'loading') return <p className="p-6 text-gray-500">Loading email…</p>;
  if (state === 'error') return <p className="p-6 text-red-600">Couldn't load this email.</p>;

  return (
    <div className="p-6 space-y-6">
      <Link to="/" className="text-sm text-blue-600">&larr; Back to inbox</Link>

      <div className="min-w-0">
        <h2 className="text-lg font-semibold break-words">{email.subject}</h2>
        <p className="text-sm text-gray-500 break-all">From {email.sender}</p>
        <div className="mt-3 p-4 rounded-md border bg-gray-50 text-sm text-gray-800 whitespace-pre-wrap break-words overflow-x-auto">
          {email.body}
        </div>
      </div>


      {email.draft_text !== null ? (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Draft reply (edit before sending)
          </label>
          <textarea
            className="w-full border rounded-md p-3 text-sm"
            rows={6}
            value={draftText}
            onChange={(e) => setDraftText(e.target.value)}
          />
        </div>
      ) : (
        <p className="text-sm text-gray-500 italic">
          The agent decided this category doesn't need a reply.
        </p>
      )}

      <div className="flex gap-3">
        <button
          onClick={handleApprove}
          disabled={submitting || email.status === 'sent' || !draftText.trim()}
          className="px-4 py-2 rounded-md bg-blue-600 text-white text-sm disabled:opacity-50"
        >
          Approve &amp; Send
        </button>
        <button
          onClick={handleDismiss}
          disabled={submitting || email.status !== 'pending'}
          className="px-4 py-2 rounded-md border text-sm disabled:opacity-50"
        >
          Dismiss
        </button>
      </div>

      <AgentTrace trace={email.trace} />
    </div>
  );
}