import test from 'node:test';
import assert from 'node:assert/strict';
import { computeStats, transitionAllowed } from '../src/lib/query.js';
import { nextId } from '../src/lib/store.js';

const ROWS = [
  { id: 'R-1001', item: 'A4 复印纸', dept: '研发部', qty: 2, status: 'pending', date: '2026-12-20' },
  { id: 'R-1002', item: '白板笔', dept: '市场部', qty: 5, status: 'approved', date: '2026-12-21' },
  { id: 'R-1003', item: '订书机', dept: '研发部', qty: 1, status: 'rejected', date: '2026-12-22' }
];

test('computeStats 统计条数与数量合计', () => {
  const s = computeStats(ROWS);
  assert.equal(s.total, 3);
  assert.equal(s.pending, 1);
  assert.equal(s.approved, 1);
  assert.equal(s.rejected, 1);
  assert.equal(s.qtyTotal, 8);
});

test('computeStats 空表全 0', () => {
  assert.deepEqual(computeStats([]), { total: 0, pending: 0, approved: 0, rejected: 0, qtyTotal: 0 });
});

test('transitionAllowed 只有 pending 能迁移', () => {
  assert.equal(transitionAllowed('pending', 'approved'), true);
  assert.equal(transitionAllowed('pending', 'rejected'), true);
  assert.equal(transitionAllowed('approved', 'rejected'), false);
  assert.equal(transitionAllowed('rejected', 'approved'), false);
  assert.equal(transitionAllowed('approved', 'approved'), false);
});

test('nextId 按最大序号 +1，空表从 R-1001 起', () => {
  assert.equal(nextId([]), 'R-1001');
  assert.equal(nextId(ROWS), 'R-1004');
  assert.equal(nextId([{ id: 'R-1009' }, { id: 'R-1002' }]), 'R-1010');
});
