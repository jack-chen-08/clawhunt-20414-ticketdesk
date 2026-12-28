# 冷链巡检工单台（线上快照）

## 你怎么拿到这份代码
线上发布失败后，运维把构建机上的工程目录原样导出（含 `data/tickets.json` 业务数据）。

## 约定
- 平台会注入 `PORT`，进程必须监听该端口（`next start` 默认读 `PORT`）。
- 数据目录由 `COLDOPS_DATA_DIR` 指定，缺省应为工程内 `data/`（离线可跑，不依赖外部服务）。
- 客户端请求同源接口，不连开发机端口。

## 常用命令
```bash
npm install
npm run build
PORT=3000 npm start
```
