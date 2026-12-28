import { listRequests } from '$lib/store.js';
import { sortNewestFirst, filterByStatus, computeStats } from '$lib/query.js';

/** 初始态（D5）：统计只算「待审批」行 —— 口径错 */
export function load({ url }) {
  const status = url.searchParams.get('status') || 'all';
  const all = sortNewestFirst(listRequests());
  const rows = filterByStatus(all, status);
  const pendingOnly = all.filter((r) => r.status === 'pending');
  return {
    status,
    rows,
    stats: computeStats(pendingOnly)
  };
}
