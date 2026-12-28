import { json } from '@sveltejs/kit';
import { listRequests } from '$lib/store.js';
import { computeStats } from '$lib/query.js';

export function GET() {
  return json(computeStats(listRequests()));
}
