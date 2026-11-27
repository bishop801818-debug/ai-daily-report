# 第一期实现记录

- 保留既有中台绿色、字体、卡片和局部响应式风格；新增独立测试入口，不覆盖原客户测试页。
- 读取独立 JSON，提供事业部、行业、产品、区域、企业和时间筛选，企业名称搜索、排序及分批显示。
- 客户详情六标签、事件证据详情、项目状态列表；数据缺失时显示待核或暂无。
- 演示、公开候选名单和本机导入数据分开。导入仅接受 JSON，经结构、关联、部分日期/单位/项目重复和来源校验后保存到当前浏览器；可导出数据。
- 当前 116 条名称仅按原始名称精确合并，尚未做集团/子公司与别名去重，不等于 116 家已核验独立企业。两个公开案例的来源及核验状态仍需逐项复核；项目和财务序列缺乏真实结构化数据。
- 标签和数据展示是交互原型，不构成可复核的完整研究成果，也不代表自动扫描或自动更新已开启。
- 已验证：Node 数据校验 9 项；浏览器实测首页、搜索与事件联动、客户详情、来源下钻、演示数据隔离、JSON 导入及清理、行业/产品/区域示例筛选。尚未完成跨设备、所有数据组合及完整安全测试。
- 项目重复检查是相同主体、名称、分期、地区、产品的简单指纹，无法识别更名、集团关联或复杂分期；需人工进一步核验。
- 本期数据录入无后端共享或审查发布，localStorage 有容量和浏览器范围限制；正式上网或上传前须处理数据范围、身份与访问控制。历史项目状态、CSV、地图、趋势、关系网络、采集任务和需求预测留待后续。

## 第二期：分级展示 + 铂源打样（2026-11-12/11-13）
- 直通客户页（customer_hub.html）接入 customer_insight_config.js 的事业部客户分级：首页表格新增"客户分级"列、详情"企业画像"新增分级徽章（钻石/黄金/铁三角/国内头部/储能系等，按五年规划"看客户"口径），同一企业可在多事业部拥有不同分级；新增 g-<bu> 分级配色样。
- 分级来源口径须与 customer_insight_config.js 的 CUSTOMER_BU_GROUPS 保持一致；新增/修改分级时同步该文件并更新页面引用的版本号（app.js?v=5、config?v=20261112-1）。
- 数据真实性打样（A/C 方向模板，铂源为样板）：
  - aliases：为企业补公开可核验的正式全称/别名（如重塑→上海重塑能源集团/REFIRE）。
  - 核验：公开资料可确认主体存在者 status 由 pending→verified 并填 lastVerifiedAt（仅指企业主体，不代表确认供货关系）。
  - 来源：为核验/事件绑定来源（sources 数组新增 src-*，含 url、publisher、retrievedAt）。
  - 事件：新增可核验事件，factualSummary 须为公开披露事实，"潜在影响/反证限制"分开写，供货/采购关系未证实者 evidenceStatus 保持 pending。
  - 本批：companies 133→133（10 家 verified、10 家有 aliases），events 2→5，sources 3→8。
- 打样诚实口径：名单多来自五年规划/公开资料，主体核验≠合作确认；凡未被双方披露证实的采购/供货关系一律保持 pending 并在 counterEvidence 明示。

## 第三期：客户关系图（方向 D 起步）+ 常州锂源铺开（2026-11-12/11-13）
- **客户关系图（方向 D 起步）**：customer_hub.html 引入 echarts.min.js，首页加"◉ 客户关系图"入口按钮（vswitch），新增 graph() 视图：
  - 两种模式：①集团全景：10 个事业部节点 + 客户节点（最多 40 家），连线=客户归属，客户按最高分级（钻石金/黄金橙/其他绿）着色；②单事业部：以该事业部为中心辐射其分级客户，节点大小=已绑别名/来源数。
  - BU 选择 chips（集团全景+10 BU），点击客户节点下钻进详情；each 图表实例 dispose 复用，避免重复 init。
  - 分级颜色与商品标记同源 CUSTOMER_BU_GROUPS；地图类高级能力因 regions 为文本标签（中国/北美/全球）坐标不可信，留待坐标补充后再做。
- **常州锂源（czly）铺开**（照抄铂源样板 A/C）：
  - 权威来源新增 4 条：常州市政府（第五代工厂 24 万吨）、经济参考报（宁德/LG/欣旺达/亿纬合作）、证券时报（宁德 60 亿/亿纬 50 亿/楚能 450 亿）、华夏能源网引动力电池创新联盟（宁德 38.46%/比亚迪 21.92% 装机份额）。
  - aliases 补 11 家正式全称（宁德→CATL、亿纬→EVE、比亚迪→弗迪电池、蜂巢→SVOLT 等），21 家 verified/有别名。
  - 新增 4 条可核验事件：宁德 60 亿/15.75 万吨、亿纬 50 亿/15.2 万吨、楚能 450 亿/130 万吨、第五代工厂 24 万吨，均为 verified（合同为框架性，执行量/价格逐月确定，counterEvidence 已明示）。
  - 加工：事件详情 app.js 详情页企业画像新增"别名/主体全称"行。
  - 本批累计：events 5→9，sources 8→12，verified 10→21，有别名企业 10→21。
- **版本号**：customer_hub.html 中 app.js?v=6（新增关系图+别名行），echarts.min.js 引用；config?v=20261112-1 未变。

## 第四期：其余 BU 铺开 + 关系图交互增强（2026-11-12/11-13）
- **铺开三金锂电(sjld)/迪克化学(dhx)/可兰素(kls)**（照抄铂源样板 A/C）：
  - 权威来源新增 5 条：龙蟠官网三金锂电页、中证网（三金高镍前驱体一期竣工）、每日经济新闻（迪克华为认证）、可兰素官网（AdBlue 认证）、百度百科（可兰素1号）。
  - aliases 补 38 家正式全称（当升→Easpring、贝特瑞→BTR、华为→Huawei、丰田/英伟达/中石化/中石油/壳牌等），verified 21→57、有别名企业 21→57。
  - 新增 4 条可核验事件：三金高镍前驱体一期投产（5万吨/15亿）＋固态 D 系列前驱体、迪克数据中心冷却液获华为认证并列入认证名录、可兰素1号＋AdBlue 认证；累计 events 9→13、sources 12→17。
  - 诚实口径同前：主体/官方披露为 public 来源，供货关系未证实者保持 pending 并在 counterEvidence 明示。
- **关系图交互增强**（app.js?v=7）：
  - 顶部新增搜索框：按企业名或别名实时过滤节点（集团全景/单 BU 均生效，BU 中心节点保留）。
  - 新增分级统计条＋开关：显示当前视图钻石/黄金/其他数量，点击可单独隐藏/显示某分级（off 态划线置灰），节点与连线联动过滤。
  - 集团全景：点击事业部节点 → 联动回主页并自动选中该 BU 事业部筛选；提示文案更新。
  - 分级配色/大小逻辑与 CUSTOMER_BU_GROUPS 同源；页内其余分级标签展示不变。

## 第五期：其余 BU（sdmd/lpsd/felt/lhy）全部铺开（2026-11-12）
- 按铂源/czly/sjld/dhx/kls 样板，补齐剩余 4 事业部（山东美多 sdmd、龙蟠时代 lpsd、法恩莱特 felt、润滑油 lhy）的客户档案铺开：
  - 权威来源新增 7 条：龙蟠官网车用润滑油产业板块（30+国际/50+国内车企 OEM 认证）、龙蟠官网龙蟠×奇瑞合作（SN 级发动机油）、海融网 2026 电解液竞争力榜单（法恩莱特）、法恩莱特官网、龙蟠官网美多科技页（回收）、中国证券报收购山东美多公告、龙蟠官网"非常7+1"战略（龙蟠时代与宁德合资锂冶炼）。
  - aliases 补 56 家正式全称/品牌（ACC→Automotive Cells Company、SK On、三星SDI、Verkor、PowerCo、UC→Ultium Cells、Stellantis-CATL、Fixx Energy、FAAM，及宝马/大众/戴姆勒/一汽/解放/东风/宇通/徐工/吉利/长安等整车厂），有别名企业 57→113。
  - 主体核验：本轮按公开来源新增 26 家 verified（lhy 润滑油 OEM 来源 20 家、felt 电解液客户 6 家），verified 57→83。
  - 新增 4 条真实事件：龙蟠润滑油获国际车企 OEM 认证并配套奇瑞、法恩莱特电解液客户与产能（2026H1 出货约2.9万吨/32万吨产能）、山东美多锂电池回收一期 2.5 万吨达满产、龙蟠时代与宁德合资锂冶炼（战略口径, pending）；sources 17→24、events 13→17。
  - 诚实口径同前：OEM 认证/上榜≠已批量采购供货，供货与采购关系未证实者保持 pending 并在 counterEvidence 明示。
- 数据校验（data_provider.validate）0 错误；真渲染验证：六家详情（瑞浦/鹏辉/蜂巢等）已核验+别名+分级齐全，关系图 canvas/分级统计/搜索过滤正常，lhy/felt/sdmd 三 BU 事件均显示，pageerror=0；dist 副本 md5 一致。
- 提交：`7e4b8e0c0`（仅 customer_intelligence/data/public.json，路径限定）。

## 方向D第一步：市场行情趋势面板（D1 采集 + D2 可视化）（2026-11-12）
- 用户拍板从方向 D 五条子轨优先切入 **D1+D2（采集 → 趋势）**：复用已在定时更新的采集成果，让直通客户页从静态档案变为有时间维度的活数据。
- **架构决策**：`observations` 结构强绑定 `companyId`（单客户专属披露指标），电解液/碳酸锂是**行业级价格**，硬塞会误导，故另设独立「市场行情」视图，不占 observations；observations 留给未来客户专属指标。
- **实现**：
  - customer_hub.html 引入 `electrolyte_data.js`（npm 顶层 `const`，不进 window，须直接引用标识符而不能用 `window.ELECTROLYTE_DATA`），app.js 升到 `v=8`。
  - 首页 vswitch 新增「◉ 市场行情」入口（data-act="market"），新增 `market()` 视图 + crumbs/render/state(`mktKey`)/事件绑定分支。
  - 前端 fetch `carbonate_spot_price_merged.json`，用已引入 echarts 画日频折线：下拉可选 9 条电解液序列（电解液动力/储能/三元、LiFSI、VC/FEC、EC/DMC/EMC）+ 碳酸锂电池级/工业级，默认全部合并。
  - 口径明确：`行业公开现货行情（SMM 电解液 / cngold 碳酸锂），由定时采集自动更新；仅为产业链景气背景，不代表单一客户专属披露指标`。
- **验证**：node --check 语法通过；Playwright 真渲染：入口出现、12 序列选项、canvas 折线绘制、碳酸锂/电解液切换均正常、pageerror=0；ROOT 与 dist 四副本 md5 一致。
- 提交：`8c1a2a004`（仅 customer_hub.html + app.js，路径限定，pre-commit 门禁全过）。

## 方向D第二步：项目价值管理（D4 projects）（2026-11-12）
- 用户继续方向 D，拍板做 **D4 项目价值管理**：把现有已披露、带来源的产能/投资/回收/冶炼项目沉淀为 `projects` 结构化记录。
- **架构决策**：`projects` 强绑定项目主体 `companyId`。这些项目主体多为龙蟠旗下运营实体，而观察池 companies 原只有「常州锂源」一家龙蟠实体 → 补 4 家龙蟠运营实体 company：法恩莱特(felt)/山东美多(sdmd)/三金锂电(sjld)/龙蟠时代(lpsd)，再把项目绑定到正确主体（避免绑错外部客户 ID 导致语义失真）；companies 133→137。
- **沉淀 5 条真实项目**（状态管线 announced/planned/signed/construction/commissioning/operating/ramping/stable 已在前端 home「战略与项目」+ detail「战略布局」渲染，第四期已实现只差数据）：
  1. prj-czly-g5-24w 常州锂源第五代LFP工厂 24万吨/年在建（2026-01-01 签约金坛，construction）→ 常州市政府
  2. prj-sjld-g5-5w 三金锂电高镍前驱体一期 5万吨/年投产（2023-07-30，operating，投资15亿）→ 中证网
  3. prj-sdmd-recycle-2.5w 山东美多锂电池回收一期 2.5万吨/年达产（2024-12，stable）→ 中国证券报
  4. prj-felt-electrolyte-32w 法恩莱特电解液多基地 32万吨/年（operating，2026H1出货2.9万吨）→ 法恩莱特官网/海融网
  5. prj-lpsd-lithium-smelt 龙蟠时代锂冶炼（与宁德合资，planned，战略口径 pending，产能未披露 capacityValue=null）→ 龙蟠官网
- **诚实口径**：设计产能与状态以公开来源为准；供货类大单（宁德60亿/亿纬/楚能）本质为供货协议，归 events 不归建设类 projects；达产需爬坡、采购份额未披露等以 note 明示。
- **验证**：data_provider.validate 0 错；Playwright 真渲染 12 项通过（首页项目动态分组/项目名、三金锂电与常州锂源详情战略布局、设计产能、pageerror=0）；dist 副本 md5 一致。
- 提交：`4478dfbc8`（仅 public.json，路径限定，pre-commit 门禁全过）。

## 方向D第三步：客户专属 observations（D2b 趋势指标）（2026-11-12）
- 用户继续方向 D，做 **D2b 客户专属 observations**：为头部客户录入可核验的披露指标（装车量/市占率/销量等随时间序列），前端「经营表现」标签（第四期已实现只差数据）渲染。
- **数据源与口径**（真实、可核验）：
  - 中国汽车动力电池产业创新联盟 2024/2025 年度国内动力电池装车量与市占率两年序列（新增来源 `src-dcb-2025`）。
  - 宁德时代 2025 年年度报告（复用 `src-catl-2025`）7 项深度指标。
- **录入 39 条 observations**：
  - 8 家头部电池厂（宁德/比亚迪/中创新航/国轩/亿纬/欣旺达/蜂巢/瑞浦）× 装车量(GWh) + 市占率(%) × 2024/2025 两年 = 32 条。
  - 宁德时代年报 7 条：锂电池销量 661GWh、动力 541GWh、储能 121GWh、全球动力使用量市占 39.2%(SNE)、储能出货全球市占 30.4%(SNE)、营收 4237 亿、归母净利 722 亿。
- 前端 `metricCode`/`value`/`unit`/`periodStart`/`periodEnd`/`reportScope`/`verifiedAt`/`sourceIds` 结构完整，符合 data_provider 校验（value 数字带 unit、disclosed 必绑 source）。
- **验证**：validate 0 错；Playwright 真渲染 25 项全过（宁德 7 指标+数值、两年序列、比亚迪装车量/市占，pageerror=0）；dist md5 一致。
- 提交：`a70630beb`（仅 public.json，路径限定，pre-commit 全过）。

## 方向D第四步：预警 + 情景测算（D5）（2026-11-12）
- 用户继续方向 D，做 **D5 预警/情景测算**。复用在市场行情页（D1 已接入的实时行情序列），新增两块：
  - **价格预警表**：逐条行情序列（电解液 9 条 + 碳酸锂电池级/工业级 2 条，共 11 序列）计算近 5/20/60 日涨跌幅，红涨绿跌（alert-up 红/al-arm-dn 绿）标记。箭头 ▲红=涨、▼绿=跌（中国口径）。用于快速扫出近期异动序列，非投资建议。
  - **情景测算**：碳酸锂 → 磷酸铁锂正极成本敏感性。假设 1 吨 LFP 正极约耗 0.24 吨碳酸锂（单耗取行业经验区间 0.22~0.25 中值，非企业披露），列出低位（现价×0.8）/当前/高位（现价×1.2）三情景下碳酸锂价、单耗对应正极原料成本（万元/吨）、较当前变动。
- **口径**：预警为价格走势提示、情景为单耗假设下的敏感性参考，均非企业披露数据、非价格预测；hint 已明示。
- 版本：customer_hub.html app.js?v=8→v=9；style.css 新增 .mkt-scen/.alert-up/.alert-dn。
- **验证**：node --check 语法通过；Playwright 真渲染 17 项全过（预警表 11 序列/红涨绿跌标记 up=7+dn=21/情景三行/切换序列后驻留，pageerror=0）；ROOT 与 dist 三副本 md5 一致。
- 提交：`986002879`（customer_hub.html + app.js + style.css，路径限定，pre-commit 全过）。

## 未实现（后续路线）
- 高级能力（方向 D）：地图（项目/客户地理分布，已有 customer_map_live_demo 可复用，但 regions 为文本标签坐标不可信需先补坐标）、定时自动采集与抓取（当前依赖人工录入）、自动预警推送（当前仅站内表，未做阈值持久化/推送/邮件）、项目历史版本与审核发布工作流、CSV 导入，均未实现；需后端共享数据库与身份访问控制后方可支撑。
- 其余铂源/海外观察类客户（ABF 等未补别名、未核验主体者）与各 BU 存量较浅客户，可按样板继续逐家核实铺开，但需公开资料核实，勿批量伪造。


## 2026-11-19：主测试页嵌入客户项目地图演示
- customer_hub_test.html 增加“客户项目地图”视图，嵌入 customer_integrated_map.html；地图演示可查看全部事业部的示例项目。
- 嵌入视图保留独立演示数据和项目筛选，并明确标记与客户情报台账不联动。客户和城市坐标为虚构示例；真实项目地理分布仍需逐项核验坐标后再接入。
- 正式入口 customer_hub.html 未改动。

## 2026-11-23：客户情报 B 财经媒体/韩媒采集器（sourcePlan ⑤）
- 新建 `fetch_customer_media.py`（*.py 在 gitignore 未跟踪，符合惯例）。
- **通道选型**：BusinessKorea / TheElec 站内 sc_word 搜索参数实测不生效（返回全站新闻非过滤结果）；改用 **Google News RSS**（news.google.com/rss/search?q=...&hl=zh-CN/en-US/ko）——无需 token、XML 稳定可解析、三语覆盖财联社/新华社/路透/彭博/韩媒电子新闻/朝鲜日报等全球财经媒体。
- 关键词编码：中文必须 URL 编码（urllib.parse.quote），否则召回乱码无关内容；pubDate 用 `email.utils.parsedate_to_datetime` 解析（strptime 的 %Z 在 Windows 解析 GMT 会抛异常）。
- **采集策略**：客户全名别名单查 + 软信号分类（不硬过滤 OR 信号词，避免当升/贝特瑞等材料企业因新间稀疏漏采）；按窗口(默认30天)过滤+去重+日期倒序，每客户取 top30。
- 信号归类：需求/风险/进展/一般（中文按"订单/中标/签约/供货/出货/装车/投产/量产"→需求，"召回/停产/处罚/整改"→风险；英文对应词）。
- 10 家核心客户全覆盖：宁德25/比亚迪30/亿纬15/LG30/楚能3/瑞浦4/蜂巢2/当升2/贝特瑞1/多氟多1，另含韩系关联 LG化学15/SK On5/POSCO30，窗口30天共 164 条。
- **真实数据稀缺**：当升/贝特瑞/多氟多作为材料/上游企业，财经通讯社直接曝光少（GN RSS 30天内仅1-2条），其主源是互动易/巨潮/垂直媒体而非财经媒体——符合真实，非采集缺失。
- 产出：`data/client_media.json`（独立媒体快照：title/pubdate_iso/source/url/lang/signal/matchedKeywords）；sourcePlan ⑤ 已对核心客户标记"已接入"。
- 海外合资（ABF/ACC/FAAM/Verkor/Fixx/Ultium等）因缩写歧义大、GN RSS 召回大量无关新闻（如 OBITUARY 讣告），**不作主动监控**，从 CLIENTS 剔除。

## 2026-11-23：客户情报 C 政府监管公示（未上市客户环评打样，含受限探测）
- 新建 `fetch_customer_regulatory.py`（*.py 在 gitignore 未跟踪），产出 client_regulatory.json，sourcePlan ② 对楚能/蜂巢标记"已接入(部分受限)"。
- **实测通道矩阵**（诚实口径，不伪造）：✅武汉环保局(hbj.wuhan.gov.cn)详情可抓、列表为 JS 动态渲染需逆向接口、近期环评批复无楚能/锂电命中；⚠️湖北省级 sthjt.hubei.gov.cn=412、孝感 sthjj.xiaogan.gov.cn=000(不可达)、常州 sthjj.changzhou.gov.cn=302、宜昌项目栏目=404；🔴专利 CNIPA pss-system.cponline.cnipa.gov.cn=412(反爬)、全网搜索(Tavily432/博查停用/Bing反爬)不可用。
- **结论**：未上市客户（楚能/蜂巢）的政府环评公示可抓通道大幅受限——省级/多数地市反爬或不可达，能抓的武汉需逆向动态接口且环评属窗口期低频事件。C 已建武汉环保局常驻通道 + 如实记录受限站点，sourcePlan ② 标记部分接入。
- 环评=产能新建领先指标、处罚=风险信号，价值真实；但通道建设投入产出比低，是否继续深挖（逆武汉接口/适配更多县市局/等搜索通道恢复）待与用户定。
- 提交：待（本次 C 打样 + 受限探测结论）。

## 2026-11-23：客户情报 ⑧ 微信公众号源类（新增）
- 用户指定先加入 4 个公众号：车市拾年 / 中国汽车动力电池产业创新联盟 / 高工锂电 / 高工储能。
- 已全部核实存在与定位（WebSearch）：
  - 车市拾年(biz MzkwNjU2OTE3MQ)：汽车产业链深度调研纪要(车企调研/价值链/出海/产能)。
  - 中国汽车动力电池产业创新联盟：动力电池产业官方联盟公众号(周讯精选/行业数据/政策)，与③行业协会统计同源。
  - 高工锂电(MjM5NDIyMTU4NA / MjYzODg5MDQyMQ)：高工产研GGII锂电深度。
  - 高工储能(MjM5NDIyMTU4NA / weixin-gg-ess)：高工咨询储能垂直平台。高工系与⑥垂直媒体重叠。
- config_sources.json：sourceTypes 新增第 8 类 `⑧微信公众号(...)`；sourcePlan.gzhSources 新增 4 公众号详表(wechat_biz/定位/采集通道)；10 家客户适用源全部标注 `⑧=已配置-通道受限`。ver 0.2→0.3。
- **采集通道约束（诚实口径）**：搜狗微信搜索(wechat-article-search，weixin.sogou.com) 无人值守请求持续触发验证码反爬(脚本已带UA轮换+Cookie+验证码检测仍受限)。数据源本身可达(WebSearch 可检索到 4 公众号文章 mp.weixin.qq.com 链接)，但自动采集管线当前无法跑通。待验证码缓解/换通道后建 fetch_customer_gzh.py。

## 2026-11-23：⑧ 公众号源类 → 已接入(半自动) 方案B
- 用户问"是不是不可爬取公众号文章内容"，澄清后选方案B(直接抓公众号文章)。
- **实测结论**：正文抓取 ✅ 直接请求 mp.weixin.qq.com 文章链接 HTTP200 可取完整正文；
  链接发现 ⚠️ 免费自动通道(搜狗验证码/Bing动态JS/360 302)均不稳 → 无法全自动发现新文。
- 落地半自动：新建 `fetch_customer_gzh.py`(正文抓取解析) + `data/gzh_links.json`(发现产物: 公众号→近期文章URL) → 产出 `data/client_gzh.json`。
- 第一轮演示抓到 8 篇真实正文(高工锂电5/高工储能1/车市拾年2)，标题/日期/来源全部解析正确；创新联盟官方号本轮未取得链接待补。
- 运维模式：每轮我(检索)补充 gzh_links.json 新链接 → 跑采集器 → 更新 client_gzh。非全自动，如实标注 sourcePlan ⑧=已接入(半自动)。
- 后续待做：创新联盟公众号补链接；把 client_gzh 接入客户页展示。

## 2026-11-23：⑧公众号 → 全自动「行业门户」通道（方案A落地形态）
- 用户诉求：公众号原文要全自动、不接受半自动。选方案A(镜像站)。
- **实测否决(严格形式)**：①搜狗微信搜索验证码(Playwright有头也过不去)；②无可用同源镜像——高工官网gg-ii.com SSL失败、创新联盟官网globat.com 502、车市拾年付费纪要号无公开镜像；③所谓"镜像"只是雪球/新浪/证券报等零散转载引用高工观点(非连续原文镜像)。
- **结论**：这4个号「原文新文章」全自动获取 技术上不可行。用户经AskUserQuestion选定「行业门户全自动」。
- 新建 `fetch_customer_portal.py`：抓稳定可抓门户(北极星储能网chuneng.bjx.com.cn HTTP200 / 中国储能网escn.com.cn HTTP200)，按客户词(10家+韩系关联)+时间窗口(默认14天)无人值守筛选，产出 `data/client_portal.json`。北极星URL含YYYYMMDD可精确窗口、中国储能标近期。首跑: 108+59条列表→命中5家客户10条(宁德/比亚迪/亿纬储能、多氟多钠电、楚能招标)。
- config_sources ver 0.4→0.5：⑥行业垂直媒体升级为「已接入(全自动)」；⑧公众号标注「原文受限-全自动替代已就位」，保留已抓8篇原文(client_gzh.json)。
- 局限：门户内容是行业新闻(储能/电池)，非公众号深度原文/纪要；材料上游客户(当升贝特瑞等)命中偏少。

## 2026-11-27：客户动态(ledger)真实数据接入 — 采集快照转 events（精选两源）
- 用户选 C.客户动态(ledger) 作为首个真实数据接入 tab；再经 AskUserQuestion 定接入口径为「A. 精选两源」。
- **架构**：ledger 的"有情报"与客户详情由 `events` 数组驱动。新建 `_merge_disc_portal_events.py` 把发现层+门户快照转为 events/sources 追加进 public.json（纯增量，现有人工 28 条保留）。
- **数据**：client_discovery.json(精选28条, 带signal/summary) + client_portal.json(核实,按url聚合多客户,去重后5条,跳过无日期) → **events 28→61、sources 28→61**。
- **口径**：evidenceStatus 一律 pending（财经媒体/全网检索非官方披露，不标 verified）；evidenceStrength=B(发现层)/C(门户)；counterEvidence 明示"供货关系未证实"。每 URL 补建 source（web_search/industry_portal）。
- **category 映射**：需求→supply_chain、进展→operation、风险→risk、财务→finance、调整→operation。
- **验证**：node data_provider.validate 落库后 0 错误；Playwright 真渲染 10 家核心客户目录全在，资料条数上升（瑞浦5→10/LG11→14/宁德25/亿纬12等），最新动态刷新为采集事件（宁德"锂资源双线"/LG"英伟达DSX"），多氟多 3 条采集事件详情渲染齐，pageerror=0。
- 局限（诚实）：28 条发现层均命中已有档案的头部客户 → "有情报"计数保持 48 未增（深度增厚非新增覆盖）；portal APEC 一条因无明确日期保真跳过。
- 提交：本次仅 public.json（路径限定）。

## 2026-11-27：客户情报正式 URL 接入 — customer_hub.html 替换占位页为 overview
- 用户要求把 overview 客户情报测试页接入正式 URL `http://localhost:8888/customer_hub.html`，**沿用原 URL**（原 customer_hub.html 为"模块搭建中"占位页）。
- **做法**：将 customer_hub_overview_test.html 的壳内容写入 customer_hub.html，仅把命名改为正式（title=看客户｜客户战略情报，导航"直通客户"激活）。两页同根目录，相对路径引用（style.css/overview.css/app.js/echarts/各 config）完全一致，无需改路径。
- **验证**：app.js 无文件名依赖（仅读 URL query: company/view/category/lgOnly；无 overviewDemo 时默认 changeDataset('public') → public.json 真实库），customer_hub.html 行为与测试页一致。
- **Playwright 真渲染验证通过**（pageerror=0/consoleerr=0）：home 周期内动态32条(含采集事件：宁德浦项长单/楚能入围甘肃定西800MWh/比亚迪InfoLink排名)、ledger 有情报48/全部137(瑞浦10/宁德25/LG14/亿纬12)、demand 9外部+355内部督办、map 仍为iframe演示(待修，已知)。
- 占位页备份：`_archive/versions/customer_hub_20261127_pre_overview_placeholder.html`（未跟踪，归档策略）。
- customer_hub.html 为 git 跟踪文件，仅提交该文件（路径限定）。原 customer_hub_overview_test.html 保留作测试页。

## 2026-11-27：采集范围扩展 → 全量137家铺满情报（第一阶段：⑥门户全量）
- 用户要求"所有客户都铺满情报"，当前仅10家核心有采集。
- **⑥门户采集器 fetch_customer_portal.py 全量化改造**：CLIENTS 由 hardcode 13 家 → `build_clients()` 从 data/public.json 的 companies 动态构建 **全部137家**（kws=[name]+aliases，aliases 含中英文全称/缩写 FAW/CALB/Sinopec 等；EXTRA_ALIASES 保留核心客户别名强度）。
- 全量跑一轮(window14)落库 client_portal.json：**137家全部入过滤，命中11家25条**（中创新航/亿纬/国轩/宁德/欣旺达/比亚迪/海辰/阳光电源等储能电池头部），其余大量0命中——**门户仅覆盖储能/电池行业**，对整车厂/化工/海外天然0命中。
- **结论（诚实）**：仅门户无法铺满137家；真正能铺满是 **⑦发现层 WebSearch 全网逐家检索**。转换器 _merge_disc_portal_events.py 已通用（遍历快照所有cid，凡在companies即纳入），门户/发现层新增客户无需改转换器。
- 待定：发现层137家逐家检索的执行方式（批次/定时）待用户确认。
