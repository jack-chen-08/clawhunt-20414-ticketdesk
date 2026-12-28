import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export function dataFile() {
  const dir = process.env.COLDOPS_DATA_DIR ?? join(process.cwd(), "data");
  return join(dir, "tickets.json");
}

export function readItems() {
  const parsed = JSON.parse(readFileSync(dataFile(), "utf8"));
  if (!Array.isArray(parsed)) {
    throw new Error("数据文件顶层必须是数组");
  }
  return parsed;
}

export function writeItems(list) {
  writeFileSync(dataFile(), JSON.stringify(list, null, 2) + "\n");
}

export function nowIso() {
  return new Date(Date.now() + 8 * 3600 * 1000)
    .toISOString()
    .replace(/\.\d{3}Z$/, "+08:00");
}
