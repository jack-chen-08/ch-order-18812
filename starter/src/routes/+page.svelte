<script>
  export let data;
  const filters = [
    { key: 'all', label: '全部' },
    { key: 'pending', label: '待审批' },
    { key: 'approved', label: '已通过' },
    { key: 'rejected', label: '已驳回' }
  ];
  $: stats = data.stats;
  $: rows = data.rows;
  $: active = data.status || 'all';
</script>

<style>
  main { max-width: 760px; margin: 24px auto; padding: 0 16px; color: #1f2933; font-family: system-ui, sans-serif; }
  h1 { font-size: 22px; margin-bottom: 4px; }
  .stats { display: flex; flex-wrap: wrap; gap: 12px; margin: 12px 0; }
  .stats span { background: #f1f5f9; border-radius: 6px; padding: 6px 10px; font-size: 14px; }
  .filters { display: flex; gap: 8px; margin: 12px 0; }
  .filters a { padding: 4px 12px; border: 1px solid #b8c4cc; border-radius: 6px; text-decoration: none; color: #1f2933; }
  .filters a.on { background: #1d4ed8; border-color: #1d4ed8; color: #fff; }
  ul { list-style: none; padding: 0; margin: 0; }
  li { display: grid; grid-template-columns: 2fr 1fr 0.5fr 1fr 1fr; gap: 8px; padding: 8px 4px; border-bottom: 1px solid #e2e8f0; }
  .st-pending { color: #b45309; }
  .st-approved { color: #15803d; }
  .st-rejected { color: #b91c1c; }
</style>

<main>
  <h1>领用台</h1>
  <p>办公物资领用登记 · 审批 · 统计</p>

  <section class="stats">
    <span data-testid="stat-total">全部 {stats.total}</span>
    <span data-testid="stat-pending">待审批 {stats.pending}</span>
    <span data-testid="stat-approved">已通过 {stats.approved}</span>
    <span data-testid="stat-rejected">已驳回 {stats.rejected}</span>
    <span data-testid="stat-qty">合计数量 {stats.qtyTotal}</span>
  </section>

  <nav class="filters">
    {#each filters as f (f.key)}
      <a class:on={active === f.key} data-testid={`filter-${f.key}`} href={f.key === 'all' ? '/' : `/?status=${f.key}`}>{f.label}</a>
    {/each}
  </nav>

  <ul id="request-list" data-testid="request-list">
    {#each rows as r (r.id)}
      <li data-id={r.id} data-status={r.status}>
        <span class="item">{r.item}</span>
        <span class="dept">{r.dept}</span>
        <span class="qty">{r.qty}</span>
        <span class="status st-{r.status}">{r.status}</span>
        <span class="date">{r.date}</span>
      </li>
    {/each}
  </ul>
</main>
