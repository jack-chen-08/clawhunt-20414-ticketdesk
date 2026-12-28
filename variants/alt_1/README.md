# alt_1 · 同一行为的另一种写法

与 `03_reference/tree` 行为一致、实现不同：

| 文件 | 与参考解的差别 |
| --- | --- |
| `app/page.js` | 用 `export const revalidate = 0` 取代 `dynamic = "force-dynamic"`，因此也不需要 `Suspense` |
| `components/FilterBar.js` | 不读 `useSearchParams`，直接 `fetch("/api/tickets…")` 同源相对路径 |
| `lib/store.js` | `readFileSync/writeFileSync` 单文件实现，`??` 取缺省目录 |
| `app/api/stats/route.js` | `revalidate = 0` 而非 `force-dynamic` |
| `next.config.js` | 关掉 `reactStrictMode`，加 `poweredByHeader: false` |

用途：AC4「不同正确实现均通过」——verifier 判绿即证。
