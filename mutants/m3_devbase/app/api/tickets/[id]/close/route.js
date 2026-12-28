import { NextResponse } from "next/server";
import { readItems, writeItems, nowIso } from "../../../../../lib/store";

export const dynamic = "force-dynamic";

export async function POST(_request, { params }) {
  const items = readItems();
  const idx = items.findIndex((it) => it.id === params.id);
  if (idx === -1) {
    return NextResponse.json({ error: "not_found", id: params.id }, { status: 404 });
  }
  const item = items[idx];
  if (item.status === "closed") {
    return NextResponse.json(
      {
        error: "already_done",
        id: item.id,
        status: item.status,
        closed_at: item.closed_at,
      },
      { status: 409 }
    );
  }
  item.status = "closed";
  item.closed_at = nowIso();
  items[idx] = item;
  writeItems(items);
  return NextResponse.json({
    id: item.id,
    status: item.status,
    closed_at: item.closed_at,
  });
}
