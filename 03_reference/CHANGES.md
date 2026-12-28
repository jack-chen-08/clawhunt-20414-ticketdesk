# CHANGES · 20414 参考解逐条对应现象（F1–F7）

## 怎么从初始工程走到参考解

```bash
cp -r 02_starter /tmp/app_ref && cd /tmp/app_ref
for p in <pkg>/03_reference/patches/*.patch; do patch -p1 < "$p"; done   # 按编号顺序 01→07
```

实测：01→07 依次应用后与 `03_reference/tree` 逐字节一致（`diff -r` 无输出），
见 `evidence/patch_chain.txt`。

## 逐条对应

| 现象 | 改动文件 | 改法 | patch | 回归断言 |
| --- | --- | --- | --- | --- |
| F1 | 依赖清单漂移：缺 `react-dom`、`next: latest`、`react: ^18.2.0`，干净机器 `npm install` 后 `next build` 报 `Can't resolve 'react-dom'` | `package.json` | `next` 锁 14.2.15，`react`/`react-dom` 锁 18.3.1，新增 `engines.node >= 18.17` | `01_package_deps.patch` | V01 V02 |
| F2 | 数据目录无缺省：未注入 `COLDOPS_DATA_DIR` 时接口与页面 500（`COLDOPS_DATA_DIR is not set`） | `lib/store.js` | `dataDir()` 改为 `process.env.COLDOPS_DATA_DIR || path.join(process.cwd(), "data")` | `02_store_data_dir.patch` | V04 V05 V06 V11 V12 |
| F3 | `/api/tickets` 声明 `runtime = "edge"` 却用 `node:fs` → 构建报 Node API 不支持 | `app/api/tickets/route.js` | 删 `runtime = "edge"`，改 `dynamic = "force-dynamic"`（Node runtime） | `03_api_runtime.patch` | V02 V05 |
| F4 | 静态预渲染固化：看板页未声明动态渲染（`useSearchParams` 缺 Suspense 直接构建失败）＋ `/api/stats` 的 GET 被缓存成构建期快照 | `app/page.js`、`app/api/stats/route.js` | 页面 `dynamic = "force-dynamic"` 并用 `<Suspense>` 包住 `FilterBar`；stats route 加 `dynamic = "force-dynamic"` | `04_dynamic_rendering.patch` | V02 V09 V10 V13 V15 |
| F5 | `next.config.js` 残留 `basePath`/`assetPrefix = "/console"` → 根路径 404 | `next.config.js` | 删掉 `basePath`/`assetPrefix`，只留 `reactStrictMode` | `05_next_config.patch` | V03 V04 V13 V14 |
| F6 | `package.json` 的 start 写死 `next start -p 8080`，平台注入的 `PORT` 无效 | `package.json` | `start` 改回 `next start` | `06_start_port.patch` | V04 V05–V16 |
| F7 | 客户端接口基址缺省是开发机地址 `http://localhost:4000`（构建期内联进浏览器包）→ 筛选请求全部不可达 | `components/FilterBar.js`、`.env.example` | 缺省基址改空串（同源相对路径），`.env.example` 注明可留空 | `07_client_api_base.patch` | V14 V15 |
