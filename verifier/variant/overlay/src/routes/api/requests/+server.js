/** variant overlay · /api/requests —— 校验拆成独立函数，写法不同但口径一致 */
import { json } from '@sveltejs/kit';
import { listRequests, saveRequests, nextId, QTY_MIN, QTY_MAX } from '$lib/store.js';
import { sortNewestFirst, filterByStatus } from '$lib/query.js';

const isDate = (s) => typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s);

function validate(raw) {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return { error: 'bad_json' };
  const item = String(raw.item ?? '').trim();
  const dept = String(raw.dept ?? '').trim();
  if (item === '' || dept === '') return { error: 'item_dept_required' };
  const qty = Number(raw.qty);
  if (!Number.isInteger(qty) || qty < QTY_MIN || qty > QTY_MAX) return { error: 'qty_invalid' };
  const given = raw.date !== undefined && raw.date !== null && raw.date !== '';
  if (given && !isDate(raw.date)) return { error: 'date_invalid' };
  return {
    value: {
      item,
      dept,
      qty,
      date: given ? raw.date : new Date().toISOString().slice(0, 10)
    }
  };
}

export function GET({ url }) {
  const wanted = url.searchParams.get('status') || 'all';
  return json(filterByStatus(sortNewestFirst(listRequests()), wanted));
}

export async function POST({ request }) {
  let raw = null;
  try {
    raw = await request.json();
  } catch {
    raw = null;
  }
  const checked = validate(raw);
  if (checked.error) return json({ error: checked.error }, { status: 400 });
  const rows = listRequests();
  const row = { id: nextId(rows), ...checked.value, status: 'pending' };
  rows.push(row);
  saveRequests(rows);
  return json(row, { status: 201 });
}
