"use client";

import { useState } from "react";
import { useSearchParams } from "next/navigation";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:4000";

export default function FilterBar() {
  const search = useSearchParams();
  const [rows, setRows] = useState([]);
  const [err, setErr] = useState("");
  const [active, setActive] = useState(search ? search.get("status") || "" : "");

  async function load(status) {
    setActive(status);
    try {
      const qs = status ? "?status=" + status : "";
      const res = await fetch(API_BASE + "/api/tickets" + qs, { cache: "no-store" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      const data = await res.json();
      setRows(data.items || []);
      setErr("");
    } catch (e) {
      setRows([]);
      setErr(e && e.message ? e.message : String(e));
    }
  }

  return (
    <div>
      <button type="button" data-testid="filter-open" onClick={() => load("open")}>
        只看待处理
      </button>
      <button type="button" data-testid="filter-all" onClick={() => load("")}>
        全部
      </button>
      {active ? <span data-testid="filter-active">{active}</span> : null}
      {err ? <p data-testid="list-error">接口不可达：{err}</p> : null}
      <ul data-testid="filter-list">
        {rows.map((it) => (
          <li key={it.id} data-testid="filter-row" data-id={it.id}>
            {it.id} · {it.status}
          </li>
        ))}
      </ul>
    </div>
  );
}
