# 冷链巡检工单台（参考解·修复版）

## 启动
```bash
npm install
npm run build
PORT=3000 npm start        # 平台注入的 PORT 直接生效
# 默认读 ./data/tickets.json；可用 COLDOPS_DATA_DIR 指向别的目录：
# COLDOPS_DATA_DIR=/tmp/coldops-data PORT=3000 npm start
```

## 目录
| 路径 | 作用 |
| --- | --- |
| `app/page.js` | 看板页（服务端渲染，动态渲染 `dynamic = "force-dynamic"`） |
| `components/FilterBar.js` | 客户端筛选，走同源相对基址 |
| `app/api/healthz/route.js` | 健康检查 |
| `app/api/tickets/route.js` | 列表接口，`?status=` 过滤，动态渲染 |
| `app/api/tickets/[id]/close/route.js` | 写操作，落盘 JSON |
| `app/api/stats/route.js` | 聚合统计，动态渲染 |
| `lib/store.js` | JSON 文件读写 + 北京时间戳 |
| `data/tickets.json` | 业务数据（8 条） |

## 接口
| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/healthz` | `{"status":"ok","service":"coldops"}` |
| GET | `/api/tickets` | `{"count":n,"items":[...]}`，支持 `?status=` |
| GET | `/api/stats` | `{"total":n,"by_status":{...}}` |
| POST | `/api/tickets/<id>/close` | 置 `closed` 并写 `closed_at`；重复 409，未知 id 404 |
