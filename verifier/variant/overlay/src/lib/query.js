/** variant overlay · query.js —— 行为等价、写法不同的实现（用于证明验证器不绑实现细节） */
export const STATUSES = ['pending', 'approved', 'rejected'];

const cmp = (x, y) => (x === y ? 0 : x > y ? -1 : 1);

export function sortNewestFirst(rows) {
  return [...rows].sort((a, b) => cmp(String(a.date), String(b.date)) || cmp(String(a.id), String(b.id)));
}

export function filterByStatus(rows, status) {
  return status && status !== 'all' ? rows.filter((r) => r.status === status) : [...rows];
}

export function computeStats(rows) {
  const init = { total: 0, pending: 0, approved: 0, rejected: 0, qtyTotal: 0 };
  return rows.reduce((acc, r) => {
    acc.total += 1;
    if (r.status === 'pending') acc.pending += 1;
    else if (r.status === 'approved') acc.approved += 1;
    else if (r.status === 'rejected') acc.rejected += 1;
    acc.qtyTotal += Number(r.qty) || 0;
    return acc;
  }, init);
}

export const ALLOWED_TRANSITIONS = {
  pending: new Set(['approved', 'rejected']),
  approved: new Set(),
  rejected: new Set()
};

export function transitionAllowed(from, to) {
  const allow = ALLOWED_TRANSITIONS[from];
  return allow ? allow.has(to) : false;
}
