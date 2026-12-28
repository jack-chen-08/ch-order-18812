import { listRequests } from '$lib/store.js';
import { sortNewestFirst, filterByStatus, computeStats } from '$lib/query.js';

/** 页面口径：列表按筛选后的行展示；统计恒为全量口径（不随筛选变化） */
export function load({ url }) {
  const status = url.searchParams.get('status') || 'all';
  const all = sortNewestFirst(listRequests());
  return {
    status,
    rows: filterByStatus(all, status),
    stats: computeStats(all)
  };
}
