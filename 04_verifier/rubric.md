# 验收口径 · rubric（pid 20414 · 冷链巡检工单台）

- 验证器：`04_verifier/verifier.py`，单入口 `--target <候选工程目录>`，共 **17 条断言（V01–V17）**
- 退出码：`0` 全过 / `1` 有失败 / `2` 用法或环境错误；末行固定
  `== summary pid=20414 expected=17 recorded=17 passed=N failed=M verdict=GREEN|RED`
- 运行先决：Node ≥ 18.17、npm、python3；`node_modules` 取 `--deps`（缺省
  `~/work/b5/next-shared/node_modules`），没有则 `npm install`；浏览器断言需要 playwright + chromium
  （缺失则 V14/V15 记 FAIL，其余不受影响）
- 沙箱：验证器把候选目录整棵拷到临时目录再构建/起服，**候选目录本体零改动**；构建前删掉沙箱里的
  `.env`/`.env.local`，保证"清洁环境"口径

## 平台 AC ↔ 断言

| 平台验收标准 | 本包怎么落地 | 断言 |
| --- | --- | --- |
| AC1 题包含任务说明 / 初始 workspace / 参考解 / verifier | 四件套齐全：`01_requirement/需求说明.md`、`02_starter/`、`03_reference/{tree,patches,CHANGES.md}`、`04_verifier/{verifier.py,rubric.md}` | 包级核对（`source-manifest.json` + `verify_sources.py`） |
| AC2 环境能独立启动并稳定复现 | 清洁环境 `next build` 退出 0；`npm start` 监听平台注入的 `PORT`；不设 `COLDOPS_DATA_DIR` 用工程内 `data/` 也能起 | V01 V02 V03 V04 |
| AC3 verifier 覆盖功能与回归、含正确性、适用时含交互 | 接口契约（V05–V08、V16）＋落盘（V11）＋写后一致性（V09 V10 V13）＋浏览器交互（V14 V15） | V05–V16 |
| AC4 不完整实现 / 规避测试不通过；不同正确实现均通过 | starter 判红；三个"漏改一处"变体 m1/m2/m3 判红；`variants/alt_1`（换写法）判绿 | 四态矩阵 `evidence/v_*.txt` |
| AC5 附来源与授权说明 | `05_license/{LICENSE,PROVENANCE.md,来源说明.md}` | 包级核对 |

## 断言清单（每条读哪个输出、归因到哪个现象）

| 断言 | 查什么 | 怎么查 | 归因 |
| --- | --- | --- | --- |
| V01 | 依赖清单自洽：`next`/`react`/`react-dom` 都在 `dependencies` 且版本形如 `x.y.z`（`next` 且须 14.x）；`scripts.build`、`scripts.start` 齐全 | 读 `package.json` 静态判定 | F1 |
| V02 | 清洁环境构建退出 0（沙箱内无 `.env`，不注入 `COLDOPS_DATA_DIR`/`NEXT_PUBLIC_API_BASE`） | `node node_modules/next/dist/bin/next build`，看 exit | F1 F3 F4 |
| V03 | `next.config` 不残留 `basePath`/`assetPrefix` | `node -e 'require("./next.config.js")'` 取字段 | F5 |
| V04 | `npm start` 监听注入的随机 `PORT`，`GET /api/healthz` 200 且 `status=ok` `service=coldops` | 起服后轮询 healthz 60s | F2 F6 |
| V05 | 全量列表：`count=8`、open=5、closed=3、条目含 `id`/`status` | `GET /api/tickets` | F2 |
| V06 | `?status=` 过滤得 5 / 3 | `GET /api/tickets?status=…` | F2 |
| V07 | 统计：`total=8`、`by_status` 与 seed 一致 | `GET /api/stats` | F2 F4 |
| V08 | 写操作：`POST /api/tickets/CT-240001/close` → 200，`status=closed`，`closed_at` 形如 `YYYY-MM-DDTHH:MM:SS+08:00` | 读回执 JSON | F2 |
| V09 | 写后统计 open=4 closed=4（证明不是构建期快照） | 再次 `GET /api/stats` | F4 |
| V10 | 写后列表 `?status=open` 为 4 | 再次列表接口 | F4 |
| V11 | 落盘：沙箱 `data/tickets.json` 中 `CT-240001` 的 `status=closed` 且 `closed_at` 非空 | 读回文件 | F2 |
| V12 | 环境变量覆盖生效：`COLDOPS_DATA_DIR=<另一份 seed 副本>` 起第二实例 → `?status=open` 为 5 | 第二个 `npm start` + 列表接口 | F2 |
| V13 | 看板 SSR：`GET /` 200，`ticket-row` ≥ 8 行，`stat-closed`=4、`stat-total`=8（写后仍为实时值） | 抓 HTML 正文正则 | F4 |
| V14 | 浏览器点 `filter-open` → `filter-row` = 4 行且无 `list-error` | Playwright 点击 + 计数 | F7 |
| V15 | 点 `filter-all` → 8 行；`reload` 后 `stat-closed` 仍为 4 | Playwright 点击 + 重载 | F4 F7 |
| V16 | 重复 close → 409 且 `closed_at` 未被改写；未知 id → 404 | 两次 `POST` | 契约边界 |
| V17 | 残留检查：工程内不出现其它题场景词/母本署名（`rxdesk`/`pharmacy`/`seatdesk`/…） | 全文扫描（跳过 node_modules/.next） | 包级 |

## 判定与稳定性

- `GREEN` 当且仅当 17/17 PASS 且 `recorded == expected`；任一 FAIL 即 `RED`。
- 时间戳只校验"`YYYY-MM-DDTHH:MM:SS+08:00` 形态 + 与回执一致"，不比对具体时刻，重复跑不受时钟影响。
- 数据写入只发生在沙箱副本；seed 数量与 id 固定（8 条，目标条目 `CT-240001`），无随机输入。
- 已知容差：V01 不锁具体小版本（只要求 `x.y.z` 且 `next` 为 14.x）；V13 不要求行序；V14/V15 只数行数与错误提示存在性，不比对文案。
