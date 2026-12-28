import { json } from '@sveltejs/kit';
import { listRequests, saveRequests, nextId, QTY_MIN, QTY_MAX } from '$lib/store.js';
import { sortNewestFirst, filterByStatus } from '$lib/query.js';

const DATE_RX = /^\d{4}-\d{2}-\d{2}$/;

export function GET({ url }) {
  const status = url.searchParams.get('status') || 'all';
  const rows = filterByStatus(sortNewestFirst(listRequests()), status);
  return json(rows);
}

export async function POST({ request }) {
  const body = await request.json().catch(() => null);
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return json({ error: 'bad_json' }, { status: 400 });
  }
  const item = String(body.item ?? '');
  const dept = String(body.dept ?? '');
  const qty = Number(body.qty);
  const rows = listRequests();
  const row = {
    id: nextId(rows),
    item,
    dept,
    qty,
    status: 'pending',
    date: typeof body.date === 'string' && body.date ? body.date : new Date().toISOString().slice(0, 10)
  };
  saveRequests([row]);
  return json(row, { status: 201 });
}
