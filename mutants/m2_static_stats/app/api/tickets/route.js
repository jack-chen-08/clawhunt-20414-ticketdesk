import { NextResponse } from "next/server";
import { readItems } from "../../../lib/store";

export const dynamic = "force-dynamic";

export async function GET(request) {
  const status = new URL(request.url).searchParams.get("status");
  const items = readItems();
  const rows = status ? items.filter((it) => it.status === status) : items;
  return NextResponse.json({ count: rows.length, items: rows });
}
