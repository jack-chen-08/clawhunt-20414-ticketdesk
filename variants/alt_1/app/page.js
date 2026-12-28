import { readItems } from "../lib/store";
import FilterBar from "../components/FilterBar";

// 另一种写法：用 revalidate = 0 让页面每请求重新渲染（等价于 force-dynamic）
export const revalidate = 0;

export default function Home() {
  const items = readItems();
  const openCount = items.filter((it) => it.status === "open").length;
  const doneCount = items.filter((it) => it.status === "closed").length;
  return (
    <main style={{ padding: 24, fontFamily: "system-ui, sans-serif" }}>
      <h1>冷链巡检工单台</h1>
      <p>
        共 <b data-testid="stat-total">{items.length}</b> 条 · 待处理{" "}
        <b data-testid="stat-open">{openCount}</b> · 已归档{" "}
        <b data-testid="stat-closed">{doneCount}</b>
      </p>
      <FilterBar />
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
