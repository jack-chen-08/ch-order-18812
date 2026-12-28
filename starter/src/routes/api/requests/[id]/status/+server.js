import { json } from '@sveltejs/kit';
import { listRequests, saveRequests, STATUSES } from '$lib/store.js';

export async function POST({ params, request }) {
  const body = await request.json().catch(() => null);
  const next = body && typeof body === 'object' ? String(body.status ?? '') : '';
  if (!STATUSES.includes(next)) {
    return json({ error: 'bad_status' }, { status: 400 });
  }
  const rows = listRequests();
  const row = rows.find((r) => r.id === params.id);
  if (row) {
    row.status = next;
    saveRequests(rows);
  }
  return json({ id: params.id, status: next });
}
