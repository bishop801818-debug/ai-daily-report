# 发布阻断事故报告 — 2026-10-31

> 结论：**线上版本未变**（仍为 10-30 release `7702396090012994810`），展示正常（HTTP 200，latest_date=2026-10-30）。
> 本轮**未发布**，两轮均被 fail-closed 门禁拦下（这是门禁按设计工作，不是发布链故障）。
> 需人工决策 1 件事（见 §3 修复选项）。

---

## 1. 两轮执行时间线

| 轮次 | 时间 | 拦截步 | 退出码 | 发布 |
|------|------|--------|--------|------|
| 第 1 轮 | 15:51 | 第 0 步 · 工作区完整性 | 1 | 未发布 |
| 第 2 轮（修复空洞后重跑） | 16:00–16:05 | 第 1 步 · 本地真渲染 | 1 | 未发布 |

日志：`publish_logs/auto_run_20261031_1545.log`、`auto_run_20261031_1558_rerun.log`

---

## 2. 第 1 轮：工作区空洞（已修复）

### 现象
```
[严重] 工作区空洞（git 仓库里有、磁盘上缺失）：
  generated-images/hotnews_20261028_1.webp
  ... _2 / _3 / _4 / _5.webp
```

### 根因
`prune_generated_images.py`（每日清理自动化，`--keep 2` 策略）于 **2026-10-31 09:47** 按"保留最近 2 个日期"回收了 10-28 的 5 张热点配图（608,340 B，已入回收站可恢复）。
但这 5 个文件**仍在 git 跟踪中** ⇒ `check_core_assets.py` 检出 5 条"工作区空洞" ⇒ `validate_and_publish.sh` 第 0 步 fail-closed。

### 反查确认零活跃引用
- 顶层 `*.html` / `*.json` / `*.js`、`reports/`、`data/`、`dist-miaoda-test/`：**均无** `hotnews_20261028` 引用
- 当前 `hot_news_data.json` 仅引用 `hotnews_20261030_1..5.webp`（在盘且已跟踪）
- 根目录 `strategy_*.html` 与 `assets/*.js` 同样零引用

### 处置（与仓库既有先例一致）
先例：`839d99342`（2026-10-28，**完全相同的场景**：prune 回收 10-23 的 5 张图）→ 当时也是"登记删除"而非"恢复文件"。

本轮照此执行，**登记删除**：
```
[sprint/default 96f9030] chore(images): 登记 prune 已回收的 10-28 热点配图删除（消除工作区空洞）
 5 files changed, 0 insertions(+), 0 deletions(-)
```
文件仍可从 `04daff222` 恢复。

> 复盘要点：这类空洞**每天都会复现**（prune 每日 09:47 跑，git 跟踪滞后）。
> 根治方向：让 prune 脚本回收后自动 `git rm --cached` + commit，或让热点配图不再进 git 跟踪（改走发布期临时拷贝）。

---

## 3. 第 2 轮：真渲染 98/99（第 1 个真实缺陷）

### 现象
```
[FAIL] /strategy_other_bu_finance.html
  pageerrors: ["Identifier 'allData' has already been declared",
               "Identifier 'BU_META' has already been declared"]
  critical_resource_failures: ['REQFAIL http://localhost:8890/echarts.min.js net::ERR_ABORTED']
  body_text_len: 405
其余 98 页全部 [OK]
```

### 根因（已用 Playwright 直接探针验证，非推测）

`strategy_other_bu_finance.html`（**今日 15:18 新建**，untracked）首行守卫逻辑：

```js
// 第 7 行
(function(){var a=(location.hash||'').replace(/^#/,'').split('&');
  if(['felt','dhx','sjl','sdmd','lhy','kls','bych'].indexOf(a[0])<0 || a.indexOf('_fin=1')<0)
    location.replace('strategy_hub.html');   // ← 哈希不合法就整页跳转
})();
```

**校验器访问该页时不带 hash** ⇒ 守卫触发 `location.replace('strategy_hub.html')` ⇒
浏览器**中止**了跳转前正在加载的 `echarts.min.js` ⇒ 记为 `REQFAIL ... net::ERR_ABORTED`
⇒ `critical_resource_failures` 非空 ⇒ 判定 FAIL。

探针实测（同一 dist 包，本地起服务）：

| 访问方式 | 最终 URL | body_len | pageerrors | js_reqfail |
|---|---|---|---|---|
| `other_bu_finance.html`（**无 hash**，= 校验器行为） | → strategy_hub.html | 405 | allData / BU_META 重复 | echarts.min.js **ABORTED** |
| `other_bu_finance.html#felt&_fin=1`（**生产行为**） | 保持本页 | 609 | 无 | 无 |

**结论**：该页在**生产真实路径下完全正常**。它由 `strategy_dashboard.html:2508` 以 iframe 加载，
src 恒带 `#unit&...&_fin=1` 哈希，守卫不会触发。
是**校验器用"无上下文 URL"探测"哈希门控页"**这一固有错配，导致假阳性 FAIL。

对照：`strategy_czly_finance.html` / `strategy_lpsd_finance.html` 用 `history.replaceState` 补哈希（不跳转）
⇒ 校验器探测通过（`[OK]`）。三兄弟页写法不一致，是本次事故的直接诱因。

### 附带发现（**已在线上生效，非本轮引入**）
`strategy_hub.html` 整个 `<style>` + `<script>` 块**被完整复制了两份**（`<style>`×2、`inline_01.js`×2、
`bu_gate.js`×2、`const BU_META`×2，`initRouter` 出现 2 次，两块内容逐字节相同）。
⇒ 第二份的 `const BU_META` 与 `inline_01.js` 的 `let allData` 触发 *"Identifier has already been declared"*，
**第二份脚本整块不执行**。

- 该缺陷**早于本轮**：`git show HEAD:strategy_hub.html` 同样有 2 份；线上 `strategy_hub.html` 实测同样是 2 个 `<style>`
- 影响面：线上 `strategy_hub.html` 的第二套 `initRouter`（BU 主题路由）不生效
- **本轮不修**：属线上既有页面，改动风险高于收益，需单独评估后走独立发布

---

## 4. 修复选项（需人工决策）

### 选项 A：让 `other_bu` 守卫与两个兄弟页写法对齐（推荐，改动最小）
把 `location.replace('strategy_hub.html')` 改为 `history.replaceState` 补一个合法默认哈希
（如 `#felt&_fin=1`），与 czly/lpsd 两页一致。
- 优点：零新增机制、与兄弟页一致、校验器自然通过、**生产行为不变**（生产恒带合法 hash，补写是幂等的）
- 风险：需确认"默认落到 felt"是否符合产品意图（其余 7 个 BU 共享此页）

### 选项 B：校验器支持"哈希门控页"的探测上下文
在 `validate_publish.py` 增加 per-page URL 上下文映射，让带守卫的页用合法 hash 探测。
- 优点：不改产品页，校验语义更准
- 风险：动校验器（门禁本体），需确认"什么 hash 算合法"不会放松对真实缺损的拦截

### 选项 C：本次先不修，维持现状
- 代价：后续每日发布都会在同一页被拦（**fail-closed 会持续阻断**）
- 建议：仅在短期内选 C，同时**立即**安排 A 或 B

---

## 5. 线上状态核对（24 小时展示约束：✅ 未破）

| 项 | 结果 |
|---|---|
| feishuapp / aiforce.cloud 双域名首页 | HTTP 200 ✅ |
| 线上 `reports/index.json` | `latest_date=2026-10-30`，total_reports=30 ✅ |
| 线上 `reports/2026-10-30.json` | 111,350 B，MD5 `a613f34cf35690d7628ac39821bf9ab7` |
| 本地 `reports/2026-10-30.json` | MD5 `a613f34cf35690d7628ac39821bf9ab7` ⇒ **字节级等价** ✅ |
| 线上 release（最新） | `7702396090012994810` · 10-30 17:53 · `finished` |
| 本轮是否新建 release | **否**（release-list 最近 6 条全是 10-19～10-30，无 10-31 新条目）✅ |

---

## 6. 本轮已提交的变更（git）

| commit | 内容 |
|---|---|
| `96f9030` | 登记 prune 已回收的 10-28 热点配图删除（消除工作区空洞） |
| `f739073` | P0-C 自动 sync baseline：75 → 78 页（新增 3 个财务对标页，删除 0） |

门禁复核：`check_publish_gating.py --reverse-fail` → **78/78 通过** ✅
（3 个新页均带 `bu_gate.js` + `isAllowed`，权限未失效）
