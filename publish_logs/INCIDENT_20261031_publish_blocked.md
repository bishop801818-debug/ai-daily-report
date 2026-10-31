# 发布阻断事故报告 — 2026-10-31

> **✅ 结论：已于 17:09 修复并发布成功。**
> release_id **`7702756089877417152`**（平台侧 `finished` / `error_logs=[]`），真渲染 **99/99**，
> 门禁 **78/78**，BU 口径 **P0 0 / P1 0**。线上版本戳 `20261031_1705`，三域名 HTTP 200。
> 本报告保留完整根因与修复过程（附录 A 为事故原始记录，附录 B 为处置记录）。

---

## 0. 处置结果速览

| 项 | 事故时 | 修复后 |
|---|---|---|
| 真渲染 | 98/99（1 页假阳性 FAIL） | **99/99** ✅ |
| 发布 | 未发布 | **成功**（release `7702756089877417152`，平台侧 `finished`） |
| 线上版本戳 | `20261030_1750` | **`20261031_1705`** ✅ |
| 3 个财务对标新页 | 线上仅妙搭外壳回退（288 KB） | **真实内容上线**（12.8–12.9 KB）✅ |
| `strategy_hub.html` | 整块脚本重复 2 份，2 条 pageerror | **去重，pageerror 归零**，体积 -38.7% ✅ |
| 门禁 | 78/78 | **78/78** ✅（权限未失效） |
| 数据层 | 线上=本地 MD5 一致 | 线上=本地 MD5 一致（`a613f34c…`）✅ |

提交：
- `96f9030` 登记 prune 已回收的 10-28 热点配图删除（消除工作区空洞）
- `f739073` P0-C 自动 sync baseline（75 → 78 页）
- `63c4dd3` **校验器支持哈希门控页探测上下文 + strategy_hub.html 去重**
- `e518cb2` 本报告

---

# 附录 A — 事故原始记录

## 1. 两轮执行时间线

| 轮次 | 时间 | 拦截步 | 退出码 | 发布 |
|------|------|--------|--------|------|
| 第 1 轮 | 15:51 | 第 0 步 · 工作区完整性 | 1 | 未发布 |
| 第 2 轮（修复空洞后重跑） | 16:00–16:05 | 第 1 步 · 本地真渲染 | 1 | 未发布 |
| 第 3 轮（修复假阳性 + 去重后） | 17:05–17:09 | — | **0** | **✅ 发布成功** |

日志：`publish_logs/auto_run_20261031_1545.log`、`auto_run_20261031_1558_rerun.log`、`auto_run_20261031_1710_fixed.log`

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

## 4. 修复选项（已于 17:05 采用选项 B 实施）

### 选项 A：让 `other_bu` 守卫与两个兄弟页写法对齐
把 `location.replace('strategy_hub.html')` 改为 `history.replaceState` 补一个合法默认哈希。
- 优点：零新增机制、校验器自然通过
- 风险：`other_bu` 是 **7 个 BU 共用页**，"无 hash 时跳回 hub"是刻意语义（兄弟页是单 BU 才敢默认补 hash）；
  改成默认落到某个 BU 会让"直接访问"静默落到该 BU，属 UX 倒退。**故未采用。**

### ✅ 选项 B（已采用）：校验器支持"哈希门控页"的探测上下文
在 `validate_publish.py` 增加 per-page 探测上下文映射，让带守卫的页用生产同款 hash 探测。
- 优点：不改产品页、校验语义更准、**判定阈值完全不变**
- 已额外加固：新增 `redirected_away` 检测 —— 若守卫仍把页面带走则判 FAIL，
  杜绝"跳到别的能渲染的页就蒙混过关"

### 选项 C：暂不修 — 未采用（会让后续每日发布持续被拦）

---

# 附录 B — 处置记录（17:05–17:09）

## B1. 校验器改动（commit `63c4dd3`）

`validate_publish.py` 新增 `PROBE_CONTEXT`：

```python
PROBE_CONTEXT = {
    "/strategy_other_bu_finance.html": "felt&_fin=1",
}
```

探测 URL 由 `QA_URL + path` 改为 `QA_URL + path + ("#" + probe_hash if probe_hash else "")`。
判定逻辑（`nav_ok` / `no_crit` / `no_local_img_404` / `content_ok`）**一行未动**；
仅新增 `redirected_away` 作为一道**更严**的闸。

**三用例 Playwright 直连验证（证明"修好了"且"没放松"）：**

| 用例 | 上下文 | 结果 | 说明 |
|---|---|---|---|
| 1 | 正确 `felt&_fin=1` | **PASS** | `final_path` 保持本页，body 609，零 pageerror、零 reqfail |
| 2 | 错误 `bogus&_fin=9` | **FAIL** | `redirected_away=True` ⇒ 拦下 |
| 3 | 无上下文 | **FAIL** | 复现原缺陷（跳转 + REQFAIL） |

## B2. `strategy_hub.html` 整块脚本去重（同一 commit）

删除第二份完全重复的 `<head>`（第 563–1058 行，`<!DOCTYPE html>` 到 `<body>`）。

**DOM 快照对比（改前/改后，含无 hash 与 `#czly` 两种入口）：**
- `bodyText` / `bodyLen` / `nav` / `cards` / `mainContainer` / `title` —— **逐字节一致**
- `meta` / `styleTexts` / `scripts` / `links` 去端口归一后 —— **恰为"改后 × 2"= 纯去重，无新增**
- `pageerrors` **2 → 0**
- 文件 56,659 → 34,747 字节（**-21,912，-38.7%**），CRLF 行尾逐字节保留

## B3. 线上验证（四重闭环）

| 项 | 结果 |
|---|---|
| 平台 release 状态 | `7702756089877417152` · **finished** · `error_logs=[]`（轮询确认，非只信 CLI ok）✅ |
| 线上版本戳 | `HTML_VERSION="20261031_1705"`（与本地一致）✅ |
| 3 个财务对标新页 | 线上 12,808 / 12,945 / 12,945 B，真实内容（此前为 288 KB 外壳回退）✅ |
| `strategy_hub.html` 线上 | 34,782 B；`const BU_META`/`initRouter`/`<style>`/`inline_01.js` **各 1 次** ✅ |
| Q3 面板 | 线上 `czly-q3-panel` 1 次、`resolveDashboardBu` 5 次 ✅ |
| 三域名首页 | feishuapp / aiforce.cloud / feishu.link 均 **HTTP 200** ✅ |
| 数据层 | 线上 `reports/2026-10-30.json` MD5 `a613f34cf35690d7628ac39821bf9ab7` = 本地，**字节级等价**，9 BU 齐全 ✅ |
| 门禁终检 | `check_publish_gating.py --reverse-fail` → **78/78**；线上新页 `isAllowed` 标记在位 ✅ |

## B4. 遗留待办（不影响本次发布）

1. **`validate_and_publish.sh` 遗留调试噪声**：164–184 行有 7 组 `[TEST]` 块、130/146 行 `ts: command not found`
   （`ts()` 定义在 148 行、晚于首次调用）。已实测该调试块被引号吞并成单条 echo，**不中断脚本**，
   仅污染日志 + 前两行时间戳为空。**非本轮引入**（HEAD 已有 7 组），清理需单独确认。
2. **`_notify_publish_failure.py` 参数缺陷**：构建期调用传 `--exit None`（非 int）→ argparse 报错，
   失败通知在该路径下静默失效。发布失败告警链路依赖 `.LAST_PUBLISH_FAILED` 兜底仍有效。
3. **prune 与 git 跟踪的时序矛盾**（§2 根因）：prune 每日 09:47 回收，git 跟踪滞后 ⇒ 空洞每日复现。
   根治方向：prune 回收后自动 `git rm --cached` + commit，或热点配图不再进 git 跟踪。
