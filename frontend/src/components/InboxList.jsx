import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { listEmails, syncInbox } from '../lib/api';

const CATEGORY_COLORS = {
  question: 'bg-blue-100 text-blue-800',
  request: 'bg-purple-100 text-purple-800',
  scheduling: 'bg-amber-100 text-amber-800',
  newsletter: 'bg-gray-100 text-gray-600',
  spam_or_promo: 'bg-gray-100 text-gray-600',
  other: 'bg-gray-100 text-gray-600',
};

function CategoryBadge({ category }) {
  if (!category) return null;
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full ${CATEGORY_COLORS[category] || CATEGORY_COLORS.other}`}>
      {category.replaceAll('_', ' ')}
    </span>
  );
}

function computeStats(emails) {
  return emails.reduce(
    (acc, e) => ({
      pending: acc.pending + (e.status === 'pending' ? 1 : 0),
      urgent: acc.urgent + (e.status === 'pending' && e.is_urgent ? 1 : 0),
      sent: acc.sent + (e.status === 'sent' ? 1 : 0),
    }),
    { pending: 0, urgent: 0, sent: 0 }
  );
}

export default function InboxList() {
  const [state, setState] = useState('loading');
  const [emails, setEmails] = useState([]);
  const [syncing, setSyncing] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');

  function loadEmails() {
    setState('loading');
    setErrorMessage('');
    return listEmails()
      .then((data) => {
        setEmails(data);
        setState('ready');
      })
      .catch((error) => {
        setErrorMessage(error instanceof Error ? error.message : String(error));
        setState('error');
      });
  }

  useEffect(() => {
    loadEmails();
  }, []);

  async function handleSync() {
    setSyncing(true);
    try {
      await syncInbox();
      await loadEmails();
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : String(error));
      setState('error');
    } finally {
      setSyncing(false);
    }
  }

  const stats = computeStats(emails);
  const pendingEmails = emails.filter((e) => e.status === 'pending');

  return (
    <div>
      <div className="flex items-center justify-between px-6 py-3 border-b bg-gray-50 text-sm">
        <span className="text-gray-600">
          {stats.pending} pending · {stats.urgent} urgent · {stats.sent} sent
        </span>
        <button
          onClick={handleSync}
          disabled={syncing}
          className="px-3 py-1.5 rounded-md bg-blue-600 text-white text-sm disabled:opacity-50"
        >
          {syncing ? 'Syncing…' : 'Sync inbox'}
        </button>
      </div>

      {state === 'loading' && <p className="p-6 text-gray-500">Loading inbox…</p>}
      {state === 'error' && (
        <p className="p-6 text-red-600">
          Couldn't load your inbox: {errorMessage || 'Unknown error'}
        </p>
      )}
      {state === 'ready' && pendingEmails.length === 0 && (
        <p className="p-6 text-gray-500">All caught up — no pending emails.</p>
      )}

      {state === 'ready' && pendingEmails.length > 0 && (
        <ul className="divide-y divide-gray-200">
          {pendingEmails.map((email) => (
            <li key={email.id} className={email.is_urgent ? 'bg-red-50' : ''}>
              <Link to={`/emails/${email.id}`} className="block px-6 py-4 hover:bg-gray-100">
                <div className="flex justify-between items-center gap-3">
                  <span className="font-medium text-gray-900 truncate">{email.subject}</span>
                  <div className="flex items-center gap-2 shrink-0">
                    {email.is_urgent && (
                      <span className="text-xs px-2 py-0.5 rounded-full bg-red-100 text-red-700">urgent</span>
                    )}
                    <CategoryBadge category={email.category} />
                  </div>
                </div>
                <p className="text-sm text-gray-500 truncate">{email.sender}</p>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
