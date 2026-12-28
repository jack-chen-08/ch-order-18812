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
  const item = String(body.item ?? '').trim();
  const dept = String(body.dept ?? '').trim();
  if (!item || !dept) {
    return json({ error: 'item_dept_required' }, { status: 400 });
  }
  const qty = Number(body.qty);
  if (!Number.isInteger(qty) || qty < QTY_MIN || qty > QTY_MAX) {
    return json({ error: 'qty_invalid', min: QTY_MIN, max: QTY_MAX }, { status: 400 });
  }
  const hasDate = body.date !== undefined && body.date !== null && body.date !== '';
  if (hasDate && (typeof body.date !== 'string' || !DATE_RX.test(body.date))) {
    return json({ error: 'date_invalid' }, { status: 400 });
  }
  const rows = listRequests();
  const row = {
    id: nextId(rows),
    item,
    dept,
    qty,
    status: 'pending',
    date: hasDate ? body.date : new Date().toISOString().slice(0, 10)
  };
  rows.push(row);
  saveRequests(rows);
  return json(row, { status: 201 });
}
