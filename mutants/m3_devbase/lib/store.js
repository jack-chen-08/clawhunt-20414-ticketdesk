import fs from "node:fs";
import path from "node:path";

export function dataDir() {
  return process.env.COLDOPS_DATA_DIR || path.join(process.cwd(), "data");
}

export function dataFile() {
  return path.join(dataDir(), "tickets.json");
}

export function readItems() {
  const raw = fs.readFileSync(dataFile(), "utf8");
  const list = JSON.parse(raw);
  if (!Array.isArray(list)) {
    throw new Error("tickets.json 顶层必须是 JSON 数组");
  }
  return list;
}

export function writeItems(list) {
  fs.writeFileSync(dataFile(), JSON.stringify(list, null, 2) + "\n", "utf8");
}

// 北京时间 ISO-8601 文本，带 +08:00 偏移
export function nowIso() {
  const t = new Date(Date.now() + 8 * 3600 * 1000);
  return t.toISOString().replace(/\.\d{3}Z$/, "+08:00");
}
