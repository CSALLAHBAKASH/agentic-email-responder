const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }
  return res.status === 204 ? null : res.json();
}

export function listEmails(filters = {}) {
  const params = new URLSearchParams(filters).toString();
  return request(`/api/emails${params ? `?${params}` : ''}`);
}

export function getEmail(id) {
  return request(`/api/emails/${id}`);
}

export function syncInbox() {
  return request('/api/sync', { method: 'POST' });
}

export function approveEmail(id, draftText) {
  return request(`/api/emails/${id}/approve`, {
    method: 'POST',
    body: JSON.stringify({ draft_text: draftText }),
  });
}

export function dismissEmail(id) {
  return request(`/api/emails/${id}/dismiss`, { method: 'POST' });
}