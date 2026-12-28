# RUN_LOG · pid 20414

- 实跑时间：2026-12-28T20:34:38+08:00（本机 WSL，node v22.23.5 / npm 10.9.9）
- 依赖目录：`~/work/b5/next-shared/node_modules`（`--deps` 可换）
- 所有原始输出都带 `date -Is` 与 `exit=`，落 `evidence/`

## 1. 四态矩阵（`bash 04_verifier/run_all.sh`）

| 目标 | 期望 | passed/断言 | verdict | 原始输出 |
| --- | --- | --- | --- | --- |
| `alt1` | GREEN | 17/17 | GREEN | `evidence/v_alt1.txt` |
| `m1` | RED | 3/17 | RED | `evidence/v_m1.txt` |
| `m2` | RED | 16/17 | RED | `evidence/v_m2.txt` |
| `m3` | RED | 15/17 | RED | `evidence/v_m3.txt` |
| `reference` | GREEN | 17/17 | GREEN | `evidence/v_reference.txt` |
| `starter` | RED | 1/17 | RED | `evidence/v_starter.txt` |

## 2. 补丁链（`bash evidence/patch_chain.sh`）

    ### patch_chain start=2026-12-28T20:30:51+08:00
    IDENTICAL

## 3. 构建阶梯（`bash evidence/build_ladder.sh`）

固定依赖目录下逐级打补丁跑 `next build`，观察报错位置：

    ### build_ladder start=2026-12-28T20:30:54+08:00  deps=/home/ubuntuuser/work/b5/next-shared/node_modules
    S0 state=starter build_exit=1  first_hit=Module build failed: UnhandledSchemeError: Reading from "node:fs" is not handled by plugins (Unhandled scheme).
    S1 state=fix01..01 build_exit=1  first_hit=Module build failed: UnhandledSchemeError: Reading from "node:fs" is not handled by plugins (Unhandled scheme).
    S2 state=fix01..02 build_exit=1  first_hit=Module build failed: UnhandledSchemeError: Reading from "node:fs" is not handled by plugins (Unhandled scheme).
    S3 state=fix01..03 build_exit=0  first_hit=<none>
    S4 state=fix01..04 build_exit=0  first_hit=<none>
    S5 state=fix01..05 build_exit=0  first_hit=<none>
    S6 state=fix01..06 build_exit=0  first_hit=<none>
    S7 state=fix01..07 build_exit=0  first_hit=<none>
    ### ladder end=2026-12-28T20:31:42+08:00

## 4. F2 症状取证（`evidence/symptom_f2.txt`）

    ### symptom_probe F2  start=2026-12-28T20:34:14+08:00
    build_exit=0  (reference + starter lib/store.js，不注入 COLDOPS_DATA_DIR)
    GET /api/healthz -> 200
    GET /api/tickets -> 500
    GET / -> 500
    GET /api/stats -> 500
    server_log_hit= ⨯ Error: COLDOPS_DATA_DIR is not set: 请把它指向数据目录（见 .env.example）
    end=2026-12-28T20:34:25+08:00

## 5. 清单自校验

`python3 verify_sources.py` → 输出见 `evidence/verify_sources.txt`

