import { Suspense } from "react";
import { readItems } from "../lib/store";
import FilterBar from "../components/FilterBar";

export const dynamic = "force-dynamic";

export default function Home() {
  const items = readItems();
  const open = items.filter((it) => it.status === "open").length;
  const done = items.filter((it) => it.status === "closed").length;
  return (
    <main style={{ padding: 24, fontFamily: "system-ui, sans-serif" }}>
      <h1>冷链巡检工单台</h1>
      <p>
        数据文件 <code>tickets.json</code>，目录取环境变量 <code>COLDOPS_DATA_DIR</code>，缺省为工程内 <code>data/</code>
      </p>
      <p>
        共 <b data-testid="stat-total">{items.length}</b> 条 ·
        待处理 <b data-testid="stat-open">{open}</b> ·
        已归档 <b data-testid="stat-closed">{done}</b>
      </p>
      <Suspense fallback={<p data-testid="filter-loading">加载筛选项…</p>}>
        <FilterBar />
      </Suspense>
      <ul data-testid="ticket-list">
        {items.map((it) => (
          <li key={it.id} data-testid="ticket-row" data-id={it.id} data-status={it.status}>
            {it.id} · {it.site} · {it.status}
          </li>
        ))}
      </ul>
    </main>
  );
}
