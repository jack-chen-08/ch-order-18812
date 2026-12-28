import fs from 'node:fs';
import path from 'node:path';

/** 状态枚举（唯一真源） */
export const STATUSES = ['pending', 'approved', 'rejected'];

/** 数量口径：整数，1..50 */
export const QTY_MIN = 1;
export const QTY_MAX = 50;

/** 数据目录：优先 DATA_DIR（挂载卷），缺省才落 process.cwd()/data */
export function dataDir() {
  const env = process.env.DATA_DIR;
  return env && env.trim() ? env.trim() : path.join(process.cwd(), 'data');
}

export function dataFile() {
  return path.join(dataDir(), 'requests.json');
}

export function listRequests() {
  const file = dataFile();
  if (!fs.existsSync(file)) return [];
  const raw = fs.readFileSync(file, 'utf8').trim();
  if (!raw) return [];
  const parsed = JSON.parse(raw);
  return Array.isArray(parsed) ? parsed : [];
}

/** 整表写回（保留原有条目，调用方负责把新行放进数组） */
export function saveRequests(rows) {
  const file = dataFile();
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(rows, null, 2) + '\n', 'utf8');
}

/** 追加一条：读出 → 压入 → 写回（不是整表覆写） */
export function appendRequest(row) {
  const rows = listRequests();
  rows.push(row);
  saveRequests(rows);
  return row;
}

/** 下一个 id：按现有 R-NNNN 的最大序号 +1（空表从 R-1001 起） */
export function nextId(rows) {
  let max = 1000;
  for (const r of rows) {
    const m = /^R-(\d+)$/.exec(String(r.id ?? ''));
    if (m) max = Math.max(max, Number(m[1]));
  }
  return 'R-' + String(max + 1);
}
