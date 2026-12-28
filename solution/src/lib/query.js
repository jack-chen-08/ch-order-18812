/**
 * 列表口径（纯函数）：
 *  - sortNewestFirst：按 date 倒序（新在前），同一天按 id 倒序
 *  - filterByStatus：status 为 all / 空 时原样返回，否则只留该状态
 *  - computeStats：total / pending / approved / rejected / qtyTotal（全部单据数量合计）
 *  - transitionAllowed：只有 pending 允许变成 approved / rejected，其余一律 409
 */
export const STATUSES = ['pending', 'approved', 'rejected'];

export function sortNewestFirst(rows) {
  return rows.slice().sort((a, b) => {
    if (a.date !== b.date) return a.date < b.date ? 1 : -1;
    if (a.id !== b.id) return a.id < b.id ? 1 : -1;
    return 0;
  });
}

export function filterByStatus(rows, status) {
  if (!status || status === 'all') return rows;
  return rows.filter((r) => r.status === status);
}

export function computeStats(rows) {
  const by = { pending: 0, approved: 0, rejected: 0 };
  let qtyTotal = 0;
  for (const r of rows) {
    if (by[r.status] !== undefined) by[r.status] += 1;
    qtyTotal += Number(r.qty) || 0;
  }
  return { total: rows.length, pending: by.pending, approved: by.approved, rejected: by.rejected, qtyTotal };
}

/** 状态迁移表：只有 pending 允许变成 approved / rejected，其余一律 409 */
export const ALLOWED_TRANSITIONS = {
  pending: ['approved', 'rejected'],
  approved: [],
  rejected: []
};

export function transitionAllowed(from, to) {
  return (ALLOWED_TRANSITIONS[from] || []).includes(to);
}
