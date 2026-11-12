# 看客户｜客户战略情报（第一期测试版）

## 启动

在 `D:\trae\AI Daily report` 目录启动已有本地服务：

```powershell
python no_cache_server_gzip.py 8888
```

如果 8888 已有该项目的服务运行，无需重复启动。浏览器打开 `http://localhost:8888/customer_intelligence_mvp.html`。旧测试页保持独立。

## 数据与使用

- `data/public.json`：既有客户候选名单和两条待复核的公开资料。候选名称不证明合作关系，部分名称可能是简称或项目，需进行主体核验。数据中包含从内部规划整理的对象名称；正式发布前应确认数据的展示范围和权限。
- `data/demo.json`：虚构企业、项目和事件，仅用于功能演示；页面会单独标明演示性质。
- 数据集选择“本机导入数据”需要先点击“数据管理”导入 UTF-8 JSON；导入前自动校验，成功后保存在当前浏览器的 localStorage，不会写回服务器或覆盖原始文件。换浏览器、清理站点数据后可能不可用。
- 如需长期保存，可在数据管理中导出 JSON，先做好原文件备份，再由维护人员用校验通过的文件替换 `data/public.json`，并确认真实资料的 `meta.mode`、来源及状态。替换后刷新页面。页面不提供直接写入服务器的权限。
- 该版本不包含 CSV 导入；JSON 是当前支持的手动导入格式。

## 数据格式

顶层需要 `meta` 对象和六个数组：`divisions`、`companies`、`sources`、`observations`、`projects`、`events`。空数据使用空数组及 `null`，不使用零代替未披露。可参考 `data/demo.json` 的结构。

- 企业：`id`、`name`、`divisions`（事业部 ID 数组）、`industry`、`products`、`regions`、`status`。名称和 ID 均需稳定，集团及子公司应分别识别。
- 来源：`id`、`title`、`url`、`publisher`、`publishedAt`、`retrievedAt`。公开链接应使用 HTTP(S)；日期使用 `YYYY-MM-DD`，未知日期用 `null`。
- 事件：`id`、`companyIds`、`divisionIds`、`category`、`title`、`factualSummary`、`eventDate`、`publishedAt`、`periodEnd`、`impactHypothesis`、`counterEvidence`、`evidenceStatus`、`sourceIds`、`lastReviewedAt`。事件日期未知时不填，筛选使用披露日期作为回退，并在页面分列。
- 项目：`id`、`companyId`、`projectName`、`status`、`statusAsOf`、`capacityValue`、`capacityUnit`、`sourceIds`。可用 `phase` 区分不同分期；同名同主体同分期的重复记录会被提示。规划、建设、投产等分别展示，不自动累加为实际产能。
- 指标：`id`、`companyId`、`metricCode`、`value`、`unit`、`periodStart`、`periodEnd`、`reportScope`、`dataKind`、`sourceIds`、`verifiedAt`。数值型指标需单位；披露型指标需来源。

`data_provider.js` 是数据读取和基础校验入口；`app.js` 为页面与交互；`style.css` 为样式。新增客户时需同步确定事业部 ID；新增事件、项目和来源必须使用不同且稳定的 ID 并正确关联。状态为 `verified` 的事件需要来源和核验日期。校验只检查基本结构与部分口径，不替代原始来源及事实的人工核实。

## 筛选口径

事业部、行业、产品、区域和企业作用于企业集合；事件与项目在该集合内再按事业部关联及时间筛选。日期筛选对事件使用发生日期，缺失时使用披露日期；对项目使用状态日期；企业列表不按事件时间筛除。当前区域是企业标签，不是项目地点的独立筛选。未知标签不会被计入所选的确定类别。

## 校验

```powershell
node customer_intelligence/tests/validate.test.js
```

## 未实现

自动抓取和定时任务、后台数据库或多人共享、CSV 导入、关系图、地图、多期趋势图、可解释情景测算、自动预警、项目历史版本和审核发布工作流均未实现。静态服务器不具备本页面的数据写入接口。
