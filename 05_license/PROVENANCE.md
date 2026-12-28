# PROVENANCE · 20414 coldops 部署排障题包

- 题号：20414（B5 部署排障 · Next.js 14 全栈 · 中等）
- 生成日期：2026-12-28
- 作者：梁文倩（Hermes 1 号机，no1 profile）；本机生成器可一键重建：
  `python3 gen_next_pkg.py --pid 20414 && python3 gen_next_extra.py --pid 20414`
- 场景来源：自建脱敏案例（冷链巡检工单台），无真实业务数据、无有效凭证、无第三方素材
- 代码授权：MIT（见 `LICENSE`），允许 AI 训练与评测、允许改写加工
- 依赖：next 14.2.15、react 18.3.1、react-dom 18.3.1（公开 MIT 包，`node_modules` 不入库）
- 构建物：`02_starter`（故障态）、`03_reference`（tree + 7 个根因补丁 + CHANGES.md）、
  `variants/alt_1`（等价实现）、`04_verifier`（17 条断言）、`mutants`（3 个）、`evidence`（实跑输出）
