(function () {
  'use strict';
  var report = {
    period: '2026-11-06（周五）12:00 至 2026-11-13（周五）12:00',
    title: '锂盐竞品动态：碳酸锂期货触及年内低点，氢氧化锂期货注册获批，上游远期供给增量凸显',
    overview: '本周碳酸锂价格主线为“反弹后再度回落至年内低点”：11月10日主力合约收于87100元/吨、跌破9万元关口，较5月高点跌去近六成，11月11日现货跌至9万元/吨附近。证监会同意广期所氢氧化锂期货和期权注册，锂盐定价与套保工具扩容。上游端赣锋整合阿根廷盐湖平台、郴州鸡脚山锂矿储量、宜春枧下窝采矿环评获批等信号集中，远期供给增量共识进一步坐实。藏格、芳源、国轩本周未见全新披露，延续上期状态。龙蟠时代本周无新增内部经营数据，10月亏损背景需先核成本与订单。',
    conclusion: '本周锂盐价格触年内低点并伴随定价工具扩容与上游供给远期增量信号，对龙蟠时代构成价格与竞争双重压力。建议先核实10月产量/利用率下滑与亏损的真实归因，建立现货-期货-合同联动预案应对价格触底，跟踪氢氧化锂期货上市与赣锋、鸡脚山、枧下窝等供给兑现节点，并补采11-13行情与11月内部数据缺口。',
    evidence: [
      {label:'本周披露 · 价格行情', title:'碳酸锂期货反弹后回落至年内低点', text:'11月10日碳酸锂主力合约收于87100元/吨，单日跌近3%，跌破9万元关口触及年内低点，较5月中旬209840元/吨高点跌去近六成；11月4日曾触及86360元/吨年内低点。本周价格序列为：11月5日收91580元/吨（涨3.64%）、11月8日周涨4.93%至92900元/吨后，11月9日回落至87480元/吨、11月10日续跌至87100元/吨；11月11日现货跌至9万元/吨附近触年内低点。上海钢联称需求环比边际走弱、供给远期增量明确，11月锂电排产环比下降5%。', note:'各日报的合约（主力/2701）与日期口径存在差异，本周以11月10日收盘87100元/吨为锚；11-13早行情新闻缺失（feed生成于11-12），11月12日午间至11-13的收盘未获确认。', sources:[]},
      {label:'本周节点 · 定价/套保工具', title:'证监会同意广期所氢氧化锂期货和期权注册', text:'11月9日（广期所11月10日披露）证监会同意广期所氢氧化锂期货和期权注册，将与碳酸锂期货期权形成协同，为高镍三元材料行业提供公开透明定价基准，丰富锂产业风险管理工具；我国氢氧化锂产量占全球82%、消费量占全球约60%。', note:'注册获批不等于立即上市，上市时间表与合约细则未披露；对碳酸锂定价与现货传导的直接路径待核。', sources:[]},
      {label:'本周披露 · 直接竞品/盐湖', title:'赣锋锂业整合阿根廷盐湖平台', text:'11月10日金融界报道，赣锋锂业8月公告将阿根廷PPGS三座盐湖整合至统一平台，持股67%，规划碳酸锂当量15万吨LCE，一期5万吨已取得萨尔塔省环评，并计划申请RIGI财税激励，盐湖路线成本优势结构性凸显。', note:'系对赣锋8月公告的跟进解读，非本周新增实施动作；一期投产时间与销售放量时间未披露。', sources:[['金融界','']]},
      {label:'本周节点 · 上游资源', title:'郴州鸡脚山锂矿储量与全产业链配置', text:'11月10日郴州市工信局披露，鸡脚山矿区拥有锂矿资源储量4.9亿吨、氧化锂资源量131万吨、折合碳酸锂当量324万吨，为全国最大单体锂矿；郴州将矿权集中配置给锂电头部联合体，推动采矿—选矿—正极—电芯“五位一体”全产业链闭环。', note:'资源储量不等于可采产量与达产，也未披露受让联合体、建设与投产时间；属远期供给背景。', sources:[['郴州市工业和信息化局','']]},
      {label:'本周节点 · 宜春锂云母供给', title:'枧下窝锂矿采矿环评获批（转载）', text:'通惠期货11月9日转载，宜春时代旗下亚洲最大锂云母矿（宜丰县圳口里—奉新县枧下窝）采矿环评10月30日获批，方正中期同步报道。但获批仅限采矿环节，排污许可、环保验收及选矿厂、尾矿库环评仍待报批，出盐时滞令放量分歧从11月下旬延至2027年。', note:'系对10月30日事项的转载加工，非本周新获批；与上期国轩水南矿（拟受理）为不同项目，不宜合并；开采规模不能直接换算碳酸锂产量。', sources:[['通惠期货',''],['方正中期期货','']]},
      {label:'本周次要 · 供给弹性/成本', title:'氢氧化锂柔性产线与低成本锂矿并存', text:'11月11日广州期货指出，天华新能拥有6万吨电池级氢氧化锂柔性产线、可转化为5.3万吨碳酸锂产能，海南星之海2026年6月完成碳化产线技改实现氢氧化锂/碳酸锂灵活配置；郴州工信局11月12日披露湖南大中赫锂矿回收率达90%、碳酸锂综合成本低至3.5万元/吨。氢氧化锂期货注册叠加柔性产线，说明锂盐企业供给弹性与定价弹性上升。', note:'柔性产线为产能口径，实际转化比例与产品结构随行情取舍；大中赫成本系单一场景，不具普遍可比性。', sources:[['广州期货',''],['郴州市工业和信息化局','']]},
      {label:'10月背景 · 内部摘录', title:'龙蟠时代10月产量与利用率下降、利润承压（口径待核）', text:'上期周报10月经营摘录显示，碳酸锂产量1,564吨（9月2,495.31吨）、产能利用率47.05%（9月83.00%）、10月净利润-4,824万元。本期未获本周新增内部经营数据。', note:'原始月报与口径在11-13截止前可用性待核；为历史背景，不能作为本周竞品或价格变化直接导致的经营结果。', sources:[]}
    ],
    impacts:[
      {title:'价格触底：售价与毛利毛利直接承压', text:'碳酸锂主力合约跌破9万元关口、现货跌至9万元/吨附近并触年内低点，直接压低龙蟠时代的销售价格与毛利。但期货/现货报价不等同于我方结算售价，价格下行对利润的实际影响取决于在手订单的定价周期、原料采购批次与库存成本，需先核清三者再判断。'},
      {title:'定价与套保格局：氢氧化锂期货扩容带来机会与成本', text:'氢氧化锂期货和期权注册获批，将与碳酸锂期货形成协同，丰富锂盐企业的套保与定价工具。对生产氢氧化锂/碳酸锂并可柔性切换的企业是利好，但其对碳酸锂现货定价的传导及上市节奏尚待确认，套保布局应避免在价格下行期单边加码。'},
      {title:'供给远期增量：竞争压力与缺口收窄共识', text:'赣锋整合阿根廷盐湖（规划15万吨LCE）、郴州鸡脚山储量披露、宜春枧下窝采矿环评推进与柔性产线并存，共同强化“远期供给增量明确、缺口收窄”的市场预期并压低远期价格。其中多数为远期/审批阶段供给，短期有效出货未形成，尚不至于立即冲击龙蟠时代的当前订单，需按“审批—建设—达产—销售”节奏跟踪。'},
      {title:'我方经营：10月亏损背景下先归因再决策', text:'10月内部摘录显示产量/利用率下降且月度亏损，叠加本周价格触底，经营压力叠加。下一步应把产量下滑、利用率偏低与亏损的来源拆清（原料成本、生产负荷、订单与结算价），避免将月度亏损简单归因于本周行情或竞品动作。'}
    ],
    actions:[
      {title:'核实10月生产与经营偏差', text:'生产、采购与财务共同复核原始月报，拆解产量及利用率下降的原因；按原料批次、单位成本、产成品库存与结算价格核算利润影响，不将月度亏损直接归因于本周行情或竞品。'},
      {title:'建立现货—期货—合同价格联动与触底预案', text:'销售与经营分析分列期货合约、现货报价、客户定价周期、原料采购价与实际成交价；校准各日报合约与日期口径，针对价格跌破关键位制定在单定价间隔、库存与套保策略，明确触发条件与授权。'},
      {title:'评估氢氧化锂期货上市的套保与定价机会', text:'跟踪氢氧化锂期货上市时间表与合约细则，结合本BU产品结构（含可柔性切换氢氧化锂/碳酸锂的产能）评估套保与定价方案；上市节奏未定前先做静态测算，不提前重仓。'},
      {title:'按兑现节奏跟踪供给增量', text:'分别跟踪赣锋阿根廷盐湖一期投产与销售时间、鸡脚山矿区矿权受让与建设、枧下窝排污水/选矿厂后续环评及出盐时滞、以及柔性产线的实际产品结构切换；只在形成有效销售供给后调整竞争判断，不做远期规划简单加总。'},
      {title:'补采数据缺口并更新内部口径', text:'11-13早新闻缺失系数据缺口，需补采11月12日午间至13日的行情收盘与竞品披露；同时更新10月内部经营口径及11月最新产量/利用率数据，纳入下一期周报。'}
    ]
  };
  function element(tag, cls, txt) {var e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e;}
  function appendText(parent,tag,cls,value){var el=element(tag,cls,value);parent.appendChild(el);return el;}
  function render() {
    var root=document.getElementById('lpsdWeeklyContent');if(!root)return;
    root.textContent='';
    var head=element('header','lpsd-w-head');appendText(head,'span','lpsd-w-kicker','竞品周度总结');appendText(head,'h1','',report.title);appendText(head,'div','lpsd-w-period','统计周期：'+report.period);appendText(head,'p','lpsd-w-overview',report.overview);root.appendChild(head);
    var summary=element('section','lpsd-w-conclusion');appendText(summary,'span','lpsd-w-section-number','01');var sum=element('div');appendText(sum,'h2','','一句话结论');appendText(sum,'p','',report.conclusion);summary.appendChild(sum);root.appendChild(summary);
    function heading(n,title){var h=element('div','lpsd-w-section-head');appendText(h,'span','lpsd-w-section-number',n);appendText(h,'h2','',title);return h;}
    var section=element('section','lpsd-w-section');section.appendChild(heading('02','关键动态与证据'));
    report.evidence.forEach(function(x){var card=element('article','lpsd-w-evidence');appendText(card,'span','lpsd-w-label',x.label);appendText(card,'h3','',x.title);appendText(card,'p','',x.text);appendText(card,'p','lpsd-w-note',x.note);if(x.sources.length){var src=element('div','lpsd-w-sources');appendText(src,'span','','来源：');x.sources.forEach(function(s,i){if(i)appendText(src,'span','',' · ');var a=appendText(src,'a','',s[0]);a.href=s[1];a.target='_blank';a.rel='noopener noreferrer';});card.appendChild(src);}section.appendChild(card);});root.appendChild(section);
    var impact=element('section','lpsd-w-section');impact.appendChild(heading('03','对龙蟠时代的影响'));report.impacts.forEach(function(x){var a=element('article','lpsd-w-insight');appendText(a,'h3','',x.title);appendText(a,'p','',x.text);impact.appendChild(a);});root.appendChild(impact);
    var actions=element('section','lpsd-w-section');actions.appendChild(heading('04','建议与跟踪'));report.actions.forEach(function(x,i){var a=element('article','lpsd-w-action');appendText(a,'span','lpsd-w-action-no',String(i+1).padStart(2,'0'));var d=element('div');appendText(d,'h3','',x.title);appendText(d,'p','',x.text);a.appendChild(d);actions.appendChild(a);});root.appendChild(actions);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',render); else render();
})();
