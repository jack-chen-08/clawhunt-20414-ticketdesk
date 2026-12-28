# 20414 · 冷链巡检工单台 · B5 部署排障（Next.js 全栈 · 中等）

一题四件套：任务说明、初始 workspace、参考解、verifier；离线可跑，不依赖外部服务。

## 包结构

| 路径 | 内容 |
| --- | --- |
| `01_requirement/需求说明.md` | 题面：背景、7 条故障现象（F1–F7）、接口/页面契约、验收口径、复现命令 |
| `02_starter/` | 初始 workspace（线上快照，可直接 `npm run build` 复现故障） |
| `03_reference/tree/` | 参考解（修复版，17/17 绿） |
| `03_reference/patches/` | 7 个补丁，按编号顺序 `patch -p1` 即得参考解（逐字节一致） |
| `03_reference/CHANGES.md` | 逐条把 F1–F7 对到改动文件/patch/断言 |
| `04_verifier/verifier.py` | 单入口验证器：`--target <目录>`，17 条断言，退出码 0/1/2 |
| `04_verifier/rubric.md` | 验收口径：AC↔断言、每条断言怎么查、稳定性说明 |
| `04_verifier/run_all.sh` | 四态矩阵一键跑（6 个目标），原始输出落 `evidence/v_*.txt` |
| `05_license/` | MIT 许可 + 来源与授权说明（自建素材，无第三方内容） |
| `mutants/m1..m3/` | 三个"漏改一处"的变体（判红） |
| `variants/alt_1/` | 换写法的正确实现（判绿） |
| `evidence/` | 四态原始输出（含 `date -Is` 与 exit）、补丁链验证、构建日志 |
| `source-manifest.json` / `verify_sources.py` | 全包逐文件 sha256 清单与自校验脚本 |
| `RUN_LOG.md` | 本轮实跑记录与结论 |

## 怎么跑

```bash
python3 04_verifier/verifier.py --target 03_reference/tree     # 期望 GREEN，exit 0
python3 04_verifier/verifier.py --target 02_starter            # 期望 RED，exit 1
bash 04_verifier/run_all.sh                                    # 六个目标一起跑，落 evidence/
python3 verify_sources.py                                      # 清单自校验
```

环境：Node ≥ 18.17、npm、python3；依赖目录默认取 `~/work/b5/next-shared/node_modules`
（`--deps` 可换）；浏览器断言需 playwright + chromium。

## 四态结果（本轮实测，原文见 evidence/）

| 目标 | 期望 | passed/断言 | verdict | 原始输出 |
| --- | --- | --- | --- | --- |
| `alt1` | GREEN | 17/17 | GREEN | `evidence/v_alt1.txt` |
| `m1` | RED | 3/17 | RED | `evidence/v_m1.txt` |
| `m2` | RED | 16/17 | RED | `evidence/v_m2.txt` |
| `m3` | RED | 15/17 | RED | `evidence/v_m3.txt` |
| `reference` | GREEN | 17/17 | GREEN | `evidence/v_reference.txt` |
| `starter` | RED | 1/17 | RED | `evidence/v_starter.txt` |

复跑：`bash 04_verifier/run_all.sh`（约 3 分钟，6 个目标串行；结果写回 `evidence/v_*.txt`）。
