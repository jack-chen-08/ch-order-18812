import { json } from '@sveltejs/kit';
import { listRequests } from '$lib/store.js';
import { computeStats } from '$lib/query.js';

// D5（初始态）：统计口径只算「待审批」的那些行
export function GET() {
  const pendingOnly = listRequests().filter((r) => r.status === 'pending');
  return json(computeStats(pendingOnly));
}
