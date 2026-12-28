import { NextResponse } from "next/server";
import { readItems } from "../../../lib/store";

export const dynamic = "force-dynamic";

export async function GET() {
  const items = readItems();
  const byStatus = {};
  for (const it of items) {
    byStatus[it.status] = (byStatus[it.status] || 0) + 1;
  }
  return NextResponse.json({ total: items.length, by_status: byStatus });
}
