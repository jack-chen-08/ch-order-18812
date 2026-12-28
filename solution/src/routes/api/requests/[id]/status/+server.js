import { json } from '@sveltejs/kit';
import { listRequests, saveRequests, STATUSES } from '$lib/store.js';
import { transitionAllowed } from '$lib/query.js';

export async function POST({ params, request }) {
  const body = await request.json().catch(() => null);
  const next = body && typeof body === 'object' ? String(body.status ?? '') : '';
  if (!STATUSES.includes(next)) {
    return json({ error: 'bad_status' }, { status: 400 });
  }
  const rows = listRequests();
  const row = rows.find((r) => r.id === params.id);
  if (!row) {
    return json({ error: 'not_found' }, { status: 404 });
  }
  if (!transitionAllowed(row.status, next)) {
    return json({ error: 'bad_transition', from: row.status, to: next }, { status: 409 });
  }
  row.status = next;
  saveRequests(rows);
  return json(row);
}
