(function(){'use strict';
var $=function(id){return document.getElementById(id)}, app=$('app'), sel=['division','industry','product','region','company'], state={data:null,mode:'public',view:'home',customer:null,event:null,tab:'战略与项目',query:'',sort:'name',limit:15,graphBU:'',ledgerMode:'week',ledgerCategory:'',sourceGroup:'all',sourceQuery:''}, labels={operation:'经营',investment:'投资项目',technology:'产品与技术',supply_chain:'供应链动态',risk:'需求变化'}, projectStatus={announced:'公告',planned:'规划',signed:'签约',construction:'建设中',commissioning:'调试',operating:'投产',ramping:'爬坡',stable:'稳定量产',paused:'暂停',cancelled:'取消',unknown:'待核实'},tabs=['战略与项目','产品与技术','需求与风险','供应链与合作','机会与行动','全部动态'];function phaseOf(p){return p&&p.phase?(String(p.phase).replace(/^前缀|/,'')):(p&&projectStatus[p.status]?projectStatus[p.status]:'')}
function esc(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}function date(s){return s||'未披露'}function asLocal(s){if(!s)return null;if(/^\d{4}-\d{2}-\d{2}$/.test(s))return new Date(s+'T04:00:00.000Z');if(/^\d{4}-\d{2}-\d{2}[T ]/.test(s)&&!/(Z|[+-]\d{2}:?\d{2})$/i.test(s))return new Date(s.replace(' ','T')+'+08:00');return new Date(s)}function reportingWindow(now){var p=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).reduce(function(o,x){o[x.type]=x.value;return o},{}),y=Number(p.year),m=Number(p.month),d=Number(p.day),day=Date.UTC(y,m-1,d),dow=new Date(day).getUTCDay(),back=(dow+1)%7,sat=day-back*86400000,start=new Date(sat-8*3600000),end=new Date(sat+6*86400000+4*3600000),next=new Date(sat+7*86400000-8*3600000),stamp=function(v){var z=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(v).reduce(function(o,x){o[x.type]=x.value;return o},{});return z.year+'-'+z.month+'-'+z.day};return{start:start,end:end,next:next,closed:new Date(now)>=end,stamp:stamp}}function published(e){return e.publishedAt||((e.sourceIds||[]).map(function(id){return state.data.sources.find(function(s){return s.id===id})}).filter(Boolean).map(function(s){return s.publishedAt}).filter(Boolean).sort().pop())||null}function inWindow(e,w){var p=asLocal(published(e));return p&&p>=w.start&&p<=w.end}function sources(ids){var list=(ids||[]).map(function(id){return state.data.sources.find(function(s){return s.id===id})}).filter(Boolean);if(!list.length)return '<div class="sources">来源：尚未提供</div>';return '<div class="sources">'+list.map(function(s){return '<div>'+ (s.url?'<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.title)+'</a>':esc(s.title||'来源未命名'))+' · '+esc(s.publisher||'发布方未填')+' · 发布：'+esc(date(s.publishedAt))+' · 采集：'+esc(date(s.retrievedAt))+'</div>'}).join('')+'</div>'}
function panel(title,body,extra){return '<section class="panel"><div class="head"><h2>'+esc(title)+'</h2>'+(extra||'')+'</div><div class="body">'+body+'</div></section>'}function empty(t){return '<div class="empty">'+esc(t||'暂无公开披露或尚未录入')+'</div>'}function tag(t,cl){return '<span class="tag '+(cl||'')+'">'+esc(t)+'</span>'}function companyName(id){var c=state.data.companies.find(function(x){return x.id===id});return c?c.name:'企业待核'}function sourceState(e){return ({verified:'已核验',partially_verified:'部分核验',pending:'待核验',conflicted:'来源冲突'})[e.evidenceStatus]||'待核验'}
var MD_AXIS={A:{'增长':['↑','up'],'收缩':['↓','down'],'结构转移':['⇄','shift'],'区域迁移':['↗','move'],'暂未见方向性变化':['→','flat'],'证据不足':['?','unk']},B:{'战略':'str','框架':'frm','订单':'ord','项目建设':'con','试产':'trial','量产':'mp','爬坡':'ramp','采购':'proc','发货':'ship','验收':'acc','延期':'delay','取消':'cancel','未知':'unk'},C:{'已供货':'supply','已有长协未兑现':'contract','认证或准入待核':'qual','潜在需求':'potential','暂无可见关联':'none','未知':'unk'}};
function mdAxis(k,label,val){if(!val)return'<span class="mdax md-pend" title="'+label+' 尚未覆盖/信息不足">'+label+' 待核</span>';var m=(MD_AXIS[k]||{});var arr=m[val];var cls=k==='A'?(arr&&arr[1]?'md-dir-'+arr[1]:'md-dir-unk'):(k==='B'?'md-stg':(m[val]?'md-rel-'+m[val]:'md-rel-unk'));return'<span class="mdax '+cls+'" title="'+label+'">'+label+' · '+esc(val)+'</span>'}
function mdBadges(e){var h=mdAxis('A','需求方向',e.demandDirection)+mdAxis('B','兑现阶段',e.realizationStage)+mdAxis('C','龙蟠关联',e.longpanRelation);var ap=e.alertPriority?'<span class="mdax md-ap md-ap-'+esc(e.alertPriority)+'">'+esc(e.alertPriority)+' 预警</span>':'<span class="mdax md-ap md-pend">预警 待核</span>';var evd=e.evidenceStrength?'<span class="mdax md-es">证据强度 '+esc(e.evidenceStrength)+'</span>':'';var chem=e.chemistry?'<span class="mdax md-chem">体系 '+esc(e.chemistry)+'</span>':'';return h+ap+evd+chem}
function mdAxisBadges(dm){var h=mdAxis('A','需求方向',dm.demandDirection)+mdAxis('B','兑现阶段',dm.realizationStage)+mdAxis('C','龙蟠关联',dm.longpanRelation);var ap=dm.alertPriority?'<span class="mdax md-ap md-ap-'+esc(dm.alertPriority)+'">'+esc(dm.alertPriority)+' 预警</span>':'';var evd=dm.evidenceStrength?'<span class="mdax md-es">证据 '+esc(dm.evidenceStrength)+'</span>':'';return h+ap+evd}
function gradeOf(c){if(!window.CUSTOMER_BU_GROUPS)return[];var out=[];Object.keys(window.CUSTOMER_BU_GROUPS).forEach(function(bu){var g=window.CUSTOMER_BU_GROUPS[bu]||{};Object.keys(g).forEach(function(gr){if((g[gr]||[]).indexOf(c.name)>-1)out.push({bu:bu,grade:gr})})});return out}function gradeTags(c,bu){var m=gradeOf(c).filter(function(x){return !bu||x.bu===bu});if(!m.length)return'<span class="tag">暂未分级</span>';return m.map(function(x){var bn=(state.data.divisions.find(function(d){return d.id===x.bu})||{}).name||x.bu;return '<span class="tag g-'+esc(x.bu)+'">'+esc(bn)+' · '+esc(x.grade)+'</span>'}).join(' ')}function relationshipLabel(c,bu){var hasEvidence=(c.sourceIds||[]).length>0,relations=(c.buNatures||[]).filter(function(x){return !bu||x.bu===bu});return hasEvidence&&relations.length?relations.map(function(x){return x.nature}).join('、')+'（待逐项核对）':'观察/规划名单 · 客户关系待核'}
function val(id){return $(id).value}function getFilters(){return {division:val('division'),industry:val('industry'),product:val('product'),region:val('region'),company:val('company'),from:val('from'),to:val('to')}}
function matches(c,f){return (!f.division||(c.divisions||[]).includes(f.division))&&(!f.industry||c.industry===f.industry)&&(!f.product||(c.products||[]).includes(f.product))&&(!f.region||(c.regions||[]).includes(f.region))&&(!f.company||c.id===f.company)}
function allMatching(except){var f=getFilters();if(except)f[except]='';return state.data.companies.filter(function(c){return matches(c,f)})}
function options(id,values,placeholder){var el=$(id),old=el.value;el.innerHTML='<option value="">'+placeholder+'</option>'+values.map(function(v){return '<option value="'+esc(v[0])+'">'+esc(v[1])+'</option>'}).join('');if(old&&values.some(function(v){return String(v[0])===old}))el.value=old;else if(old)$('messages').textContent='部分筛选条件不适用于当前范围，已清除失效项。'}
function updateOptions(){var ds=state.data;options('division',ds.divisions.map(function(d){return[d.id,d.name]}),'全部事业部');var c=allMatching('industry');options('industry',Array.from(new Set(c.map(function(x){return x.industry}).filter(Boolean))).sort().map(function(x){return[x,x]}),'全部行业');c=allMatching('product');options('product',Array.from(new Set(c.flatMap(function(x){return x.products||[]}))).sort().map(function(x){return[x,x]}),'全部产品');c=allMatching('region');options('region',Array.from(new Set(c.flatMap(function(x){return x.regions||[]}))).sort().map(function(x){return[x,x]}),'全部区域');c=allMatching('company');options('company',c.map(function(x){return[x.id,x.name]}).sort(function(a,b){return a[1].localeCompare(b[1],'zh-CN')}),'全部企业')}
function companyIds(){return new Set(allMatching().filter(function(c){return !state.query||c.name.toLowerCase().includes(state.query.toLowerCase())}).map(function(c){return c.id}))}function dateKey(v){if(!v)return null;var d=asLocal(v);if(!d||isNaN(d.getTime()))return String(v).slice(0,10);return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(d).reduce(function(o,x){o[x.type]=x.value;return o},{}).year+'-'+new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',month:'2-digit'}).format(d)+'-'+new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',day:'2-digit'}).format(d)}function within(v,f){if(!f.from&&!f.to)return true;var k=dateKey(v);if(!k)return false;return(!f.from||k>=f.from)&&(!f.to||k<=f.to)}function eventList(dateBasis){var f=getFilters(),ids=companyIds();return state.data.events.filter(function(e){var linked=(e.companyIds||[]).filter(function(id){return ids.has(id)});if(!linked.length)return false;if(f.division){var divs=e.divisionIds||[];if(divs.length&&!divs.includes(f.division))return false;if(!divs.length&&!linked.some(function(id){var c=state.data.companies.find(function(x){return x.id===id});return c&&(c.divisions||[]).includes(f.division)}))return false}return within(dateBasis==='published'?published(e):(e.eventDate||e.publishedAt),f)}).sort(function(a,b){var av=dateBasis==='published'?published(a):(a.eventDate||a.publishedAt||''),bv=dateBasis==='published'?published(b):(b.eventDate||b.publishedAt||'');return String(bv||'').localeCompare(String(av||''))})}function projectList(){var f=getFilters(),ids=companyIds();return state.data.projects.filter(function(p){var c=state.data.companies.find(function(x){return x.id===p.companyId});return ids.has(p.companyId)&&(!f.division||((p.divisionIds||[]).length?p.divisionIds.includes(f.division):c&&(c.divisions||[]).includes(f.division)))&&within(p.statusAsOf,f)})}
function crumbs(){var x='<button data-act="home">综合主页</button>';if(state.view==='graph')x+=' / 客户关系图';if(state.view==='map')x+=' / 客户项目地图';if(state.view==='customer')x+=' / '+esc(companyName(state.customer));if(state.view==='event')x+=' / 事件与证据';if(state.view==='manage')x+=' / 数据管理';$('breadcrumbs').innerHTML=x}
function mapView(){
  app.innerHTML='<div class="map-view-note"><b>地图交互演示</b><span>客户、项目和城市点位为虚构示例，与本页客户情报、筛选条件及真实项目台账未联动。真实地理分布需完成坐标核验后再接入。</span></div><iframe class="customer-map-frame" title="客户项目动态地图演示" loading="lazy" src="customer_integrated_map.html?division=all&amp;data=demo"></iframe>';
  var frame=app.querySelector('.customer-map-frame');
  frame.addEventListener('load',function(){try{var doc=frame.contentDocument;function size(){frame.style.height=(doc.documentElement.scrollHeight+12)+'px'}size();if(frame._observer)frame._observer.disconnect();frame._observer=new ResizeObserver(size);frame._observer.observe(doc.body)}catch(e){frame.style.height='2200px'}});
}

function render(){document.body.classList.toggle('map-view-active',state.view==='map');crumbs();var fLabels=document.querySelectorAll('.filters .primary-filter');if(fLabels[2])fLabels[2].childNodes[0].nodeValue=state.view==='ledger'?'披露日期起':'时间起';if(fLabels[3])fLabels[3].childNodes[0].nodeValue=state.view==='ledger'?'披露日期止':'时间止';document.querySelectorAll('.hub-nav [data-view]').forEach(function(b){b.classList.toggle('on',b.dataset.view===state.view)});if(state.view==='home')home();else if(state.view==='ledger')ledger();else if(state.view==='graph')graph();else if(state.view==='map')mapView();else if(state.view==='demand')demandView();else if(state.view==='customer')detail();else if(state.view==='event')eventDetail();else manage()}
function ledger(){
  var w=reportingWindow(new Date()),es=eventList('published'),pubDate=function(e){return asLocal(published(e))};
  var week=es.filter(function(e){return inWindow(e,w)}).sort(function(a,b){return String(published(b)||'').localeCompare(String(published(a)||''))});
  var archive=es.filter(function(e){var p=pubDate(e);return p&&p<w.start}).sort(function(a,b){return String(published(b)||'').localeCompare(String(published(a)||''))});
  var lateIds=new Set(archive.filter(function(e){return(e.sourceIds||[]).some(function(id){var x=state.data.sources.find(function(s){return s.id===id}),r=asLocal(x&&x.retrievedAt);return r&&r>=w.start&&r<=w.end})}).map(function(e){return e.id}));
  var after=es.filter(function(e){var p=pubDate(e);return p&&p>w.end&&p<w.next}).sort(function(a,b){return String(published(b)||'').localeCompare(String(published(a)||''))});
  var mode=state.ledgerMode==='archive'?'archive':'week',base=mode==='week'?week:archive;
  var categories=[['','全部类型'],['operation','经营'],['investment','投资项目'],['technology','产品与技术'],['supply_chain','供应链动态'],['risk','需求变化']];
  var items=base.filter(function(e){return !state.ledgerCategory||e.category===state.ledgerCategory});
  function eventCard(e,backfilled){
    var names=(e.companyIds||[]).map(companyName).join('、'),ss=(e.sourceIds||[]).map(function(id){return state.data.sources.find(function(x){return x.id===id})}).filter(Boolean),pub=published(e),cutoffDayOnly=pub&&/^\d{4}-\d{2}-\d{2}$/.test(pub)&&pub===w.stamp(w.end);
    var sourceText=ss.length?ss.map(function(x){return x.publisher||x.title||'来源待补'}).filter(Boolean).filter(function(x,i,a){return a.indexOf(x)===i}).join('、')+' · '+ss.length+'条来源':'来源待补';
    var eventDay=e.eventDate?'<span>发生 '+esc(date(e.eventDate))+'</span>':'';
    return '<article class="ledger-item"><div class="ledger-top">'+tag(labels[e.category]||'其他')+(backfilled?tag('本周补录','gray'):'')+(cutoffDayOnly?tag('仅有披露日期','gray'):'')+'</div><div class="ledger-md">'+mdBadges(e)+'</div><div class="ledger-date"><b>公开披露</b> '+esc(date(pub))+' '+eventDay+'</div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><div class="ledger-customer">客户：'+esc(names||'关联客户待核')+'</div><p>'+esc(e.factualSummary||'事实摘要待补充')+'</p><div class="ledger-meta">来源：'+esc(sourceText)+' <button class="source-detail-link" data-event="'+esc(e.id)+'">查看来源与研判 →</button></div></article>'
  }
  function chipList(list,key,selected,counts){return list.map(function(x){var n=counts[x[0]]||0;return '<button class="ledger-chip '+(selected===x[0]?'on':'')+'" data-'+key+'="'+x[0]+'">'+x[1]+' <b>'+n+'</b></button>'}).join('')}
  var categoryCounts={};base.forEach(function(e){categoryCounts[e.category]=(categoryCounts[e.category]||0)+1});categoryCounts['']=base.length;
  var toolbar='<div class="ledger-controls"><div class="ledger-control-group"><span>事件类型</span>'+chipList(categories,'ledger-category',state.ledgerCategory,categoryCounts)+'</div></div>';
  var cards=items.length?items.map(function(e){return eventCard(e,mode==='archive'&&lateIds.has(e.id))}).join(''):'<div class="empty ledger-empty"><b>'+(mode==='week'?'本周暂无符合条件的披露情报':'历史档案中暂无符合条件的情报')+'</b><br>可调整客户、事业部、披露日期或事件类型筛选。</div>';
  var modes=[['week','本周情报',week.length],['archive','历史情报',archive.length]];
  var nav='<div class="time-tabs">'+modes.map(function(x){return '<button class="'+(mode===x[0]?'on':'')+'" data-ledger-mode="'+x[0]+'">'+x[1]+' <b>'+x[2]+'</b></button>'}).join('')+'</div>';
  var scope=mode==='week'?'<div class="period-banner"><div><strong>本周披露窗口</strong><span>'+w.stamp(w.start)+' 00:00 — '+w.stamp(w.end)+' 12:00（北京时间）</span></div><small>周归属按公开披露时间；发生时间仅作补充。</small></div>':'<div class="period-banner"><div><strong>历史归档范围</strong><span>公开披露时间早于 '+w.stamp(w.start)+' 00:00（北京时间）</span></div><small>按披露时间倒序；本周新采集的旧情报标注“本周补录”。</small></div>';
  var next=after.length?'<details class="next-cycle"><summary>下一周期预收集 <b>'+after.length+' 条</b><span>不计入本周</span></summary><div class="ledger-grid">'+after.filter(function(e){return !state.ledgerCategory||e.category===state.ledgerCategory}).map(function(e){return eventCard(e,false)}).join('')+'</div></details>':'';
  app.innerHTML='<div class="view-heading"><div><h2>客户动态台账</h2><p>按披露日期记录客户事件；事实摘要与影响研判分开展示。</p></div><span>当前列表 '+items.length+' / '+base.length+' 条</span></div>'+scope+nav+toolbar+'<div class="ledger-grid">'+cards+'</div>'+(mode==='week'?next:'')+'<p class="archive-note">点击事件可查看原始来源、影响判断和反证限制。历史补录按原披露时间归档，并标注“本周补录”。</p>';
  document.querySelectorAll('[data-ledger-mode]').forEach(function(b){b.addEventListener('click',function(){state.ledgerMode=b.dataset.ledgerMode;render()})});
  document.querySelectorAll('[data-ledger-category]').forEach(function(b){b.addEventListener('click',function(){state.ledgerCategory=b.dataset.ledgerCategory;render()})});
}
function customerList(){var cs=allMatching().slice().sort(function(a,b){return a.name.localeCompare(b.name,'zh-CN')});function mdAgg(c){var evs=state.data.events.filter(function(e){return(e.companyIds||[]).includes(c.id)});if(!evs.length)return'<span class="mdax md-pend">无事件</span>';var ap=evs.map(function(e){return e.alertPriority}).filter(Boolean);var top=ap.indexOf('P0')>-1?'P0':ap.indexOf('P1')>-1?'P1':ap.length?'P2':'';var dirs=evs.map(function(e){return e.demandDirection}).filter(Boolean);var d=dirs.length?Array.from(new Set(dirs)).slice(0,2).map(function(x){return mdAxis('A','需求',x)}).join(''):'<span class="mdax md-pend">需求待核</span>';var a=top?'<span class="mdax md-ap md-ap-'+top+'">'+top+'</span>':'';return d+a}app.innerHTML='<div class="view-heading"><div><h2>客户专题</h2><p>选择观察对象，查看企业信息、项目进展、产品技术、需求与供应链动态。需求方向/预警为按研究模式聚合，无实证时显示待核。</p></div><span>'+cs.length+' 家</span></div><div class="tablewrap"><table class="table"><thead><tr><th>观察对象</th><th>需求方向/预警</th><th>行业</th><th>产品</th><th>区域</th><th>事业部/规划分级</th><th>主体核验</th></tr></thead><tbody>'+cs.map(function(c){return '<tr><td><button class="link" data-customer="'+esc(c.id)+'">'+esc(c.name)+'</button></td><td>'+mdAgg(c)+'</td><td>'+esc(c.industry||'待核')+'</td><td>'+esc((c.products||[]).join('、')||'待核')+'</td><td>'+esc((c.regions||[]).join('、')||'待核')+'</td><td>'+esc(relationshipLabel(c,getFilters().division))+'</td><td>'+esc(c.status==='verified'?'主体已核验':'主体待核验')+'</td></tr>'}).join('')+'</tbody></table></div>'}
function home(){
  var f=getFilters(),events=eventList(),projects=projectList(),w=reportingWindow(new Date());
  var weekly=events.filter(function(e){return inWindow(e,w)}).sort(function(a,b){return String(published(b)||'').localeCompare(String(published(a)||''))});
  var pending=events.filter(function(e){return e.evidenceStatus!=='verified'}).length;
  var active=projects.filter(function(p){return ['announced','planned','signed','construction','commissioning','ramping','paused'].includes(p.status)}).length;
  var actions=events.filter(function(e){return e.followUpStatus==='tracking'||(e.actionStatus&&e.actionStatus!=='closed')||e.nextAction||e.actionOwner||e.dueAt}).length;
  var stat=[['本周披露动态',weekly.length,'按披露日 · 周六至周五中午'],['待核验情报',pending,'证据审核状态'],['推进中项目',active,'项目最新状态'],['已登记跟进行动',actions,'有明确动作或状态的事项']];
  var mt='<div class="metrics">'+stat.map(function(x){return '<div class="panel metric"><span>'+esc(x[0])+'</span><strong>'+esc(x[1])+'</strong><small>'+esc(x[2])+'</small></div>'}).join('')+'</div>';
  var scope='<div class="period-banner"><div><strong>本周观察窗口</strong><span>'+w.stamp(w.start)+' 00:00 — '+w.stamp(w.end)+' 12:00（北京时间）</span></div><small>'+(w.closed?'已到周五中午截点。':'周五 12:00 截点。')+'</small></div>';
  var cards=weekly.slice(0,5).map(function(e){var impact=e.impactHypothesis?'<div class="signal-impact"><b>影响判断</b>'+esc(e.impactHypothesis)+'</div>':'<div class="signal-impact pending-copy">影响判断待补充</div>';return '<article class="signal-card"><div class="ledger-top">'+tag(labels[e.category]||'其他')+' '+tag(sourceState(e),e.evidenceStatus==='verified'?'':'warn')+'<span class="ledger-date">披露 '+esc(date(published(e)))+'</span></div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><div class="signal-company">'+esc((e.companyIds||[]).map(companyName).join('、'))+'</div><p>'+esc(e.factualSummary||'事实摘要待补充')+'</p>'+impact+'</article>'}).join('')||empty('本观察窗口内暂无已录入的披露动态');
  var actionsUI='<div class="home-actions"><button data-view="ledger">查看本周台账 →</button></div>';
  var sourceCount=(state.data.sources||[]).length, catalogCount=(window.CUSTOMER_SOURCE_GROUPS||[]).reduce(function(n,g){return n+g.items.length},0);
  app.innerHTML=scope+mt+actionsUI+panel('本周重点情报','<div class="overview-signals">'+cards+'</div>','<button class="secondary" data-view="ledger">全部动态 →</button>');
}
function sourceNetwork(){
  var groups=window.CUSTOMER_SOURCE_GROUPS||[],known=state.data.sources||[],q=(state.sourceQuery||'').trim().toLowerCase(),selected=state.sourceGroup||'all';
  var total=groups.reduce(function(n,g){return n+g.items.length},0), groupButtons='<button class="source-filter '+(selected==='all'?'on':'')+'" data-sgroup="all">全部 <b>'+total+'</b></button>'+groups.map(function(g){return '<button class="source-filter '+(selected===g.id?'on':'')+'" data-sgroup="'+esc(g.id)+'">'+esc(g.title)+' <b>'+g.items.length+'</b></button>'}).join('');
  var rows=groups.filter(function(g){return selected==='all'||selected===g.id}).map(function(g){var items=g.items.filter(function(x){return !q||(x.name+' '+x.publisher+' '+x.purpose+' '+x.mode).toLowerCase().indexOf(q)>-1});if(!items.length)return '';return '<section class="source-group"><div class="source-group-head"><div><span>'+esc(g.title)+'</span><p>'+esc(g.desc)+'</p></div><b>'+items.length+' 个入口</b></div><div class="source-cards">'+items.map(function(x){return '<article class="source-card"><div class="source-card-top">'+tag(x.tier,'')+'<span>'+esc(x.freq)+'</span></div><h3>'+(x.href?'<a href="'+esc(x.href)+'" target="_blank" rel="noopener noreferrer">'+esc(x.name)+' ↗</a>':esc(x.name))+'</h3><small>'+esc(x.publisher)+'</small><p>'+esc(x.purpose)+'</p><div class="source-mode"><b>接入建议</b>'+esc(x.mode)+'</div></article>'}).join('')+'</div></section>'}).join('');
  app.innerHTML='<div class="view-heading"><div><h2>信源覆盖</h2><p>将事件发现与事实核验拆开：官方披露和监管文件定事实，行业统计解释需求，专业媒体与间接信号只负责找线索。</p></div><span>'+known.length+' 条当前来源记录 · '+total+' 个监测入口</span></div><div class="source-disclaimer"><b>覆盖口径</b><span>下方是建议纳入的公开信源目录，不代表全部已经接入或自动更新。页面现有 '+known.length+' 条来源记录；目前前端数据为静态 JSON，未配置自动采集、许可审核或来源可用性监控。</span></div><div class="source-tools"><div class="source-filters">'+groupButtons+'</div><input id="source-search" type="search" placeholder="搜索信源、用途或接入方式" value="'+esc(state.sourceQuery||'')+'"></div>'+rows+'<div class="source-footnote">重要项目进度至少回查企业披露与属地政府文件；需求判断至少核对客户披露与行业统计；供应关系需优先找交易双方证据。媒体、招聘、会议演讲和未授权商业数据库只作为线索，不直接写成已确认事实。</div>';
  var search=document.getElementById('source-search');if(search)search.addEventListener('input',function(){state.sourceQuery=this.value;var p=this.selectionStart;sourceNetwork();var next=document.getElementById('source-search');next.focus();next.setSelectionRange(p,p)});
}
function detail(){
  var c=state.data.companies.find(function(x){return x.id===state.customer});if(!c){state.view='home';render();return}
  var ev=eventList().filter(function(e){return(e.companyIds||[]).includes(c.id)}),projects=projectList().filter(function(p){return p.companyId===c.id});
  var body='';
  if(state.tab==='战略与项目'){
    var stageBuckets=[['规划/公告',['announced','planned'],'已公告或规划中的项目，尚未签约'],['签约/建设',['signed','construction','commissioning'],'已签约或正在建设的产能项目'],['投产/爬坡',['operating','ramping','stable'],'已投产、爬坡或进入稳定量产'],['延期/终止',['paused','cancelled'],'存在延期、暂停或终止风险']];
    function projectCard(p){return '<div class="cust-stage-card"><b>'+esc(p.projectName)+'</b><small>'+esc(p.region||'地点未披露')+' · '+esc((phaseOf(p)||'')||'')+(p.productType?(' · '+esc(p.productType)):'')+'</small>'+(p.capacityValue!=null?'<span class="cap">'+esc(p.capacityValue+' '+(p.capacityUnit||''))+'</span>':'')+'<small style="margin-top:5px">状态截至 '+esc(date(p.statusAsOf))+'</small>'+sources(p.sourceIds)+'</div>'}
    var cols=stageBuckets.map(function(b){var list=projects.filter(function(p){return b[1].indexOf(p.status)>-1});var cards=list.map(projectCard).join('')||'<div class="cust-stage-empty">暂无该阶段项</div>';return '<div class="cust-stage-col"><h4>'+esc(b[0])+' <em>'+list.length+'</em></h4><p class="cust-stage-note">'+esc(b[2])+'</p><div class="cust-stage-list">'+cards+'</div></div>'}).join('');
    body=projects.length?'<div class="cust-stage-grid">'+cols+'</div><p class="archive-note">项目按生命周期阶段分组展示（借鉴竞品监测台分类组织）。无关联项目时显示待核，不臆造进度。</p>':empty('当前客户暂无已录入项目');
  }
  else {
    var categories=state.tab==='产品与技术'?['technology']:state.tab==='需求与风险'?['risk']:state.tab==='供应链与合作'?['supply_chain']:state.tab==='机会与行动'?['action']:null;
    var items=ev.filter(function(e){if(state.tab==='全部动态')return true;if(state.tab==='机会与行动')return e.followUpStatus==='tracking'||(e.actionStatus&&e.actionStatus!=='closed')||e.nextAction||e.actionOwner||e.dueAt;return categories&&categories.includes(e.category)});
    var techBar='';
    if(state.tab==='产品与技术'){
      var now=new Date(),ym=now.getFullYear()+'-'+String(now.getMonth()+1).padStart(2,'0'),n90={d:new Date(now),n:0};n90.d.setDate(n90.d.getDate()-90);
      var tl=ev.filter(function(e){return e.category==='technology'});
      var total90=tl.filter(function(e){var d=asLocal(published(e)||e.eventDate);return d&&d>=n90.d}).length;
      var month=tl.filter(function(e){return String(published(e)||e.eventDate||'').slice(0,7)===ym}).length;
      var cert=tl.filter(function(e){return /量产|认证|专利|定型|发布/.test((e.title||'')+(e.factualSummary||''))}).length;
      techBar='<div class="cust-tech"><div><small>技术事件 · 近 90 天</small><b>'+total90+'</b></div><div><small>本月</small><b>'+month+'</b></div><div><small>认证/专利/定型/发布</small><b>'+cert+'</b></div></div>';
    }
    body=(techBar?techBar:'')+(items.length?items.map(function(e){var summary=state.tab==='机会与行动'?(e.nextAction||e.impactHypothesis||'跟进事项已登记，具体动作待补充'):(e.factualSummary||'事实摘要待补充');return '<article class="customer-event"><div class="ledger-top">'+tag(labels[e.category]||'其他')+' '+tag(sourceState(e),e.evidenceStatus==='verified'?'':'warn')+'<span class="ledger-date">披露 '+esc(date(published(e)))+' · 发生 '+esc(date(e.eventDate))+'</span></div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><p>'+esc(summary)+'</p></article>'}).join(''):'<div class="empty"><b>暂无该类已登记信息</b><br>不从其他类别的事件推断或补造内容。可切换“全部动态”查看该客户已录入的其他情报。</div>')
  }
  var counts={'战略与项目':projects.length,'产品与技术':ev.filter(function(e){return e.category==='technology'}).length,'需求与风险':ev.filter(function(e){return e.category==='risk'}).length,'供应链与合作':ev.filter(function(e){return e.category==='supply_chain'}).length,'机会与行动':ev.filter(function(e){return e.followUpStatus==='tracking'||(e.actionStatus&&e.actionStatus!=='closed')||e.nextAction||e.actionOwner||e.dueAt}).length,'全部动态':ev.length};
  var nav='<div class="tabs">'+tabs.map(function(t){return '<button class="'+(t===state.tab?'on':'')+'" data-tab="'+esc(t)+'">'+esc(t)+' <span class="tab-count">'+counts[t]+'</span></button>'}).join('')+'</div>';
  var basics='<div class="customer-summary"><span>'+esc(c.industry||'行业待核')+'</span><span>产品：'+esc((c.products||[]).join('、')||'待补')+'</span><span>区域：'+esc((c.regions||[]).join('、')||'待补')+'</span>'+gradeTags(c,getFilters().division)+'<span>'+esc(c.status==='verified'?'主体已核验':'主体待核验')+'</span></div>';
  app.innerHTML='<section class="panel detail"><div class="head customer-head"><div><h2>'+esc(c.name)+'</h2><div class="meta">'+esc(relationshipLabel(c,getFilters().division))+' · 名单/主体核验不等于已确认采购或供货关系</div></div><button class="secondary" data-view="ledger">查看全局动态</button></div>'+basics+nav+'<div class="body customer-section">'+body+'</div></section>'
}
function eventDetail(){var e=state.data.events.find(function(x){return x.id===state.event});if(!e){state.view='home';render();return}
  var cnames=(e.companyIds||[]).map(companyName).join('、');
  var axes='<div class="mdaxes-block">'+mdBadges(e)+'</div>';
  var orig='<div class="event-sec"><h3>① 原始证据</h3><p class="meta">事件发生：'+esc(date(e.eventDate))+' · 公开披露：'+esc(date(e.publishedAt))+' · 统计期间截至：'+esc(date(e.periodEnd))+'</p>'+sources(e.sourceIds)+'</div>';
  var parse='<div class="event-sec"><h3>② 结构化解析（事实）</h3><p>'+esc(e.factualSummary||'事实摘要待补充')+'</p></div>';
  var diff='<div class="event-sec"><h3>③ 历史差异 · 状态变化</h3><p>'+(e.historicalChange||'与既有历史相比的变化待补充（需同一实体、同一口径）')+'</p></div>';
  var inf='<div class="event-sec"><h3>④ 推断（研究判断）</h3><p>'+esc(e.impactHypothesis||'尚未形成判断')+'</p><div class="meta">结论强度：'+esc({direct_fact:'直接事实',supported_inference:'可支持推断',hypothesis:'假设',not_enough_evidence:'证据不足'}[e.claimStrength]||'待核')+'</div></div>';
  var cou='<div class="event-sec"><h3>⑤ 反证与限制</h3><p>'+esc(e.counterEvidence||'待补充')+'</p></div>';
  app.innerHTML=panel(e.title,'<div class="event-company">客户：'+esc(cnames||'关联客户待核')+' '+tag(labels[e.category]||'其他')+'</div>'+axes+orig+parse+diff+inf+cou,'<button class="secondary" data-event-close>← 返回</button>')
  var close=app.querySelector('[data-event-close]');if(close)close.addEventListener('click',function(){if(state.sourceReturn===state.view)state.view=state.sourceReturn;else state.view='ledger';render()})}
function demandView(){
  var f=getFilters(),ids=companyIds(),dem=[]
  ;(state.data.demand||[]).forEach(function(dm){var c=state.data.companies.find(function(x){return x.id===dm.companyId});if(!c||!ids.has(dm.companyId))return;if(f.division&&(c.divisions||[]).length&&!(c.divisions||[]).includes(f.division))return;dem.push(dm)})
  var evs=state.data.events.filter(function(e){return(e.companyIds||[]).some(function(id){return ids.has(id)})})
  function concatEvs(es){return (es||[]).filter(function(e){return e.alertPriority}).map(function(e){return{title:e.title,companyIds:e.companyIds,alertPriority:e.alertPriority,demandDirection:e.demandDirection,realizationStage:e.realizationStage,longpanRelation:e.longpanRelation,evidenceStrength:e.evidenceStrength,date:e.publishedAt,factualSummary:e.factualSummary,impactHypothesis:e.impactHypothesis,counterEvidence:e.counterEvidence,eventId:e.id}})}
  var alerts=dem.filter(function(d){return d.alertPriority}).concat(concatEvs(evs))
  var stat=[['纳入监控需求',dem.length,'demand 记录'],['P0/P1 预警',alerts.filter(function(a){return a.alertPriority==='P0'||a.alertPriority==='P1'}).length,'重要+方向性'],['全部预警',alerts.length,'含观察线索']]
  var mt='<div class="metrics">'+stat.map(function(x){return '<div class="panel metric"><span>'+esc(x[0])+'</span><strong>'+esc(x[1])+'</strong><small>'+esc(x[2])+'</small></div>'}).join('')+'</div>'
  function axisCell(dm){return mdAxisBadges(dm)||'<span class="mdax md-pend">待核</span>'}
  function alertClass(p){return p==='P0'?'md-ap-P0':p==='P1'?'md-ap-P1':'md-ap-P2'}
  // 需求矩阵: 客户 × 龙蟠产品
  var rows=dem.length?dem.map(function(dm){var c=state.data.companies.find(function(x){return x.id===dm.companyId})||{};return '<tr><td>'+esc(c.name||'待核')+'</td><td>'+esc(dm.category||'待核')+'</td><td>'+axisCell(dm)+'</td><td>'+(dm.alertPriority?'<span class="mdax md-ap '+alertClass(dm.alertPriority)+'">'+dm.alertPriority+'</span>':'<span class="mdax md-pend">待核</span>')+'</td><td>'+esc(dm.periodStart||'')+' ~ '+esc(dm.periodEnd||'')+'</td><td>'+(dm.sourceIds&&dm.sourceIds.length?'<a class="tag" href="'+esc((state.data.sources.find(function(s){return s.id===dm.sourceIds[0]})||{}).url||'#')+'" target="_blank" rel="noopener noreferrer">来源 '+dm.sourceIds.length+'</a>':'<span class="mdax md-pend">来源待补</span>')+'</td></tr>'}).join(''):''
  var matrix='<section class="panel"><div class="head"><h2>需求矩阵</h2><span class="tag">客户 × 龙蟠产品</span></div><div class="body"><div class="md-note">每个格子展示三状态轴（需求方向/兑现阶段/龙蟠关联）而非臆造分数；无实证记录时为待核，绝不显示平稳箭头。</div>'+(dem.length?'<div class="tablewrap"><table class="table"><thead><tr><th>客户</th><th>产品/品类</th><th>三状态轴</th><th>预警</th><th>适用期间</th><th>来源</th></tr></thead><tbody>'+rows+'</tbody></table></div>':empty('尚未导入需求档案（demand 为空）。按方法论，应先导入 LGES/亿纬实证底表后再填三状态轴，不凭空生成模拟判断。'))+'</div></section>'
  // 预警卡
  function alertCard(a){var names=(a.companyIds||[]).map(companyName).join('、');return '<article class="signal-card"><div class="ledger-top"><span class="mdax md-ap '+alertClass(a.alertPriority)+'">'+esc(a.alertPriority)+' 预警</span>'+(a.evidenceStrength?'<span class="mdax md-es">证据 '+esc(a.evidenceStrength)+'</span>':'')+'<span class="ledger-date">披露 '+esc(date(a.date))+'</span></div><h3>'+esc(a.title)+'</h3><div class="signal-company">'+esc(names)+'</div><p>'+esc(a.factualSummary||'')+'</p>'+mdAxisBadges(a)+'</article>'}
  var alertsUI=(alerts.length?alerts.map(alertCard).join(''):empty('暂无已触发预警。')) 
  var pane='<section class="panel"><div class="head"><h2>业务预警（R11 分级）</h2></div><div class="body"><div class="sig-list">'+alertsUI+'</div></div></section>'
  // 待确认候选（需求雷达，借鉴竞品台新锐雷达组织）
  var pendEvs=evs.filter(function(e){return e.evidenceStatus==='pending'});
  function pendCard(e){var names=(e.companyIds||[]).map(companyName).join('、');return '<div class="cust-pending-card"><div class="cust-pending-top"><span class="tag warn">待核验</span>'+(e.evidenceStrength?'<span class="mdax md-es">证据 '+esc(e.evidenceStrength)+'</span>':'')+'<span class="ledger-date">披露 '+esc(date(published(e)))+'</span></div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><div class="signal-company">'+esc(names)+'</div><p>'+esc(e.factualSummary||'事实摘要待补充')+'</p><div class="cust-pending-gate">需求方向/兑现阶段/龙蟠关联尚未定档——待核验后补填写，不臆造模拟值。可点击进入来源与研判。</div></div>'}
  var radarUI=(pendEvs.length?'<div class="sig-list">'+pendEvs.map(pendCard).join('')+'</div>':'<div class="empty"><b>暂无待确认候选</b><br>当前筛选下没有未核验事件；新增披露事件将通过人工闸门进入此区。</div>')
  var radar='<section class="panel"><div class="head"><h2>待确认候选（需求雷达）</h2><span class="tag">人工闸门</span></div><div class="body"><p class="muted" style="margin-top:0">识别潜在需求线索但证据未闭合者，须人工确认后方可计入需求矩阵与预警，N 天未确认不自动升级。</p><div class="project-gap">'+radarUI+'</div></div></section>'
  // 事件时间轴
  function tlCard(e){return '<div class="project-card"><div class="project-card-top">'+tag(labels[e.category]||'其他')+'<span>披露 '+esc(date(e.publishedAt))+'</span></div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3>'+(e.demandDirection||e.realizationStage?mdAxisBadges(e):'')+'</div>'}
  var timeline=evs.length?evs.slice(0,20).map(tlCard).join(''):empty('暂无事件')
  var tl='<section class="panel"><div class="head"><h2>事件时间轴</h2></div><div class="body"><div class="project-gap">'+timeline+'</div></div></section>'
  app.innerHTML='<div class="view-heading"><div><h2>需求监控</h2><p>按“实体—事件—时间—证据—需求—反证”研究模式，将客户需求变化识别为可追溯的需求矩阵、预警与时间轴。无实证时显示待核/未覆盖。</p></div><span>'+(state.data.demand||[]).length+' 条需求档案</span></div>'+mt+matrix+pane+radar+tl
}
function manage(){
  var d=state.data,sourcesList=d.sources||[],events=d.events||[],projects=d.projects||[],pending=events.filter(function(e){return e.evidenceStatus!=='verified'}).length;
  var stats='<div class="data-stats"><div><small>观察对象</small><b>'+d.companies.length+'</b></div><div><small>来源记录</small><b>'+sourcesList.length+'</b></div><div><small>事件记录</small><b>'+events.length+'</b></div><div><small>项目记录</small><b>'+projects.length+'</b></div><div><small>待核验事件</small><b>'+pending+'</b></div></div>';
  app.innerHTML='<div class="view-heading"><div><h2>数据管理</h2><p>数据集、来源规模与本机数据文件维护。</p></div><span>'+esc(d.meta&&d.meta.name||state.mode)+'</span></div>'+stats+'<div class="manage-grid"><section class="panel"><div class="head"><h2>当前数据集</h2></div><div class="body"><p><b>'+esc(d.meta&&d.meta.name||'未命名数据集')+'</b></p><p class="muted">记录更新标记：'+esc(date(d.meta&&d.meta.updatedAt))+' · 数据集类型：'+esc(state.mode)+'</p><p class="muted">当前页面提供静态 JSON 数据切换与本机导入/导出；未配置自动采集、来源可用性监控或多人审核发布。</p><p class="muted">未核实关系不会因主体信息已核验而自动变成采购、供货或合作关系。</p></div></section><section class="panel"><div class="head"><h2>导入与导出</h2></div><div class="body"><p>导入 UTF-8 JSON 前会校验字段、关联、日期、单位和来源。导入数据只保存在当前浏览器，不覆盖项目原始文件。</p><div class="actions"><input id="file" type="file" accept="application/json,.json"><button id="download" class="secondary">导出当前数据 JSON</button><button id="clear" class="secondary">清除本机导入</button></div><p id="import-result" role="status" class="muted"></p></div></section></div>';
  $('file').addEventListener('change',function(e){var file=e.target.files[0];if(!file)return;file.text().then(function(t){var imported=JSON.parse(t),errors=CustomerData.validate(imported);if(errors.length){$('import-result').className='error';$('import-result').textContent='导入失败：\n'+errors.join('\n');return}try{localStorage.setItem('customer-intelligence-import-v1',JSON.stringify(imported))}catch(err){$('import-result').className='error';$('import-result').textContent='无法保存到本机浏览器：'+err.message;return}state.data=imported;state.mode='import';$('dataset').value='import';sel.forEach(function(x){$(x).value=''});$('from').value='';$('to').value='';updateOptions();$('import-result').className='success';$('import-result').textContent='导入成功并保存至当前浏览器。';}).catch(function(err){$('import-result').className='error';$('import-result').textContent='导入失败：'+err.message})});
  $('download').addEventListener('click',function(){var blob=new Blob([JSON.stringify(state.data,null,2)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='customer-intelligence-data.json';a.click();URL.revokeObjectURL(a.href)});
  $('clear').addEventListener('click',function(){localStorage.removeItem('customer-intelligence-import-v1');$('dataset').value='public';changeDataset('public')})
}
function graph(){
  if(typeof echarts==='undefined'){app.innerHTML=panel('客户关系图',empty('ECharts 未加载，无法绘制关系图'));return}
  if(window._lastChart){try{window._lastChart.dispose()}catch(e){}window._lastChart=null}
  var f=getFilters(),companies=allMatching();
  var divName={}; (state.data.divisions||[]).forEach(function(d){divName[d.id]=d.name});
  var buSel='<div class="busel"><button data-gbu="" class="'+(state.graphBU===''?'on':'')+'">集团全景</button>'+Object.keys(window.CUSTOMER_BU_GROUPS||{}).map(function(b){var name=divName[b]||b.toUpperCase();return '<button data-gbu="'+esc(b)+'" class="'+(state.graphBU===b?'on':'')+'">'+esc(name)+'</button>'}).join('')+'</div>';
  var q=(state.graphQ||'').trim().toLowerCase();
  function grLabel(gr){return gr.indexOf('钻石')>-1?'钻石':gr.indexOf('黄金')>-1?'黄金':'其他'}
  function grCan(gr){return gr.indexOf('钻石')>-1?0:gr.indexOf('黄金')>-1?1:2}
  function grLine(gr){return gr.indexOf('钻石')>-1?3:gr.indexOf('黄金')>-1?2:1}
  function grColor(gr){return gr.indexOf('钻石')>-1?'#c8a002':gr.indexOf('黄金')>-1?'#d98e2b':'#57a98a'}
  function topGrade(c){var ranks=[];if(window.CUSTOMER_BU_GROUPS)Object.keys(window.CUSTOMER_BU_GROUPS).forEach(function(b){var g=window.CUSTOMER_BU_GROUPS[b]||{};Object.keys(g).forEach(function(gr){if((g[gr]||[]).indexOf(c.name)>-1)ranks.push(gr)})});if(!ranks.length)return '';if(ranks.some(function(r){return r.indexOf('钻石')>-1}))return '钻石';if(ranks.some(function(r){return r.indexOf('黄金')>-1}))return '黄金';return ranks[0]}
  function buColor(bu){var pal={'group':'#b8860b','czly':'#1f8a70','lpsd':'#2f7fc0','felt':'#6a51a3','sdmd':'#c0552f','sjld':'#8a6d3b','kls':'#3b8a5e','lhy':'#a33f7a','dhx':'#2f6fa3','bych':'#c23b4a'};return pal[bu]||'#7a8a99'}
  var data=state.data.companies;
  var nodes=[],links=[],seen={},gcount={'钻石':0,'黄金':0,'其他':0};
  function matchQ(c){if(!q)return true;return c.name.toLowerCase().indexOf(q)>-1||(c.aliases||[]).some(function(a){return (a||'').toLowerCase().indexOf(q)>-1})}
  if(state.graphBU){
    var g=window.CUSTOMER_BU_GROUPS[state.graphBU]||{};
    nodes.push({name:divName[state.graphBU]||state.graphBU.toUpperCase(),symbolSize:42,itemStyle:{color:buColor(state.graphBU)},label:{show:true,fontWeight:'bold'},category:0,isBu:true,bu:state.graphBU,x:0,y:0});
    Object.keys(g).forEach(function(gr){
      (g[gr]||[]).forEach(function(cn){
        var c=data.find(function(x){return x.name===cn});
        if(!c||!matchQ(c))return;
        var key=c.id;if(seen[key])return;seen[key]=1;
        nodes.push({name:c.name,id:c.id,symbolSize:22,itemStyle:{color:grColor(gr)},category:grCan(gr),value:c.aliases&&c.aliases.length?1:0,grade:grLabel(gr)});
        links.push({source:0,target:nodes.length-1,value:1,lineStyle:{width:grLine(gr)}});
      });
    });
    companies.filter(function(c){return (c.divisions||[]).includes(state.graphBU)&&!seen[c.id]&&matchQ(c)}).forEach(function(c){seen[c.id]=1;gcount['其他']=(gcount['其他']||0)+1;nodes.push({name:c.name,id:c.id,symbolSize:16,itemStyle:{color:'#b8c2c9'},category:2,grade:'其他'});links.push({source:0,target:nodes.length-1,value:1,lineStyle:{width:1}})});
  } else {
    var maxNodes=40,cnt=0;
    (state.data.divisions||[]).forEach(function(d){nodes.push({name:d.name,symbolSize:30,itemStyle:{color:buColor(d.id)},category:0,label:{show:true,fontWeight:'bold'},isBu:true,bu:d.id,x:0,y:0})});
    var buIndex={};nodes.forEach(function(n,i){buIndex[n.name]=i});
    companies.forEach(function(c){
      if(cnt>=maxNodes)return;
      if(!matchQ(c))return;
      var bu=(c.divisions||[])[0]||'';var idx=buIndex[divName[bu]||bu.toUpperCase()];
      if(idx==null)return;cnt++;
      var key='c'+c.id;if(seen[key])return;seen[key]=1;
      var gr=topGrade(c);var lbl=grLabel(gr||'其他');gcount[lbl]=(gcount[lbl]||0)+1;
      nodes.push({name:c.name,id:c.id,symbolSize:14+(gr?2:0),itemStyle:{color:gr?grColor(gr):'#b8c2c9'},category:gr?grCan(gr):2,grade:lbl});
      links.push({source:idx,target:nodes.length-1,value:1});
    });
  }
  var gradeHidden=state.graphHide||{};
  function keepNode(n){return n.isBu||!gradeHidden[n.grade]}
  var map={},fData=[],fLinks=[];
  nodes.forEach(function(n,ix){if(keepNode(n)){map[ix]=fData.length;fData.push(n)}});
  links.forEach(function(l){if(l.source in map&&l.target in map)fLinks.push({source:map[l.source],target:map[l.target],value:l.value,lineStyle:l.lineStyle})});
  var gs=[
    '<span class="gs-btn gs-bu">钻石 '+gcount['钻石']+'</span>',
    '<span class="gs-btn gs-gold'+(gradeHidden['黄金']?' off':'')+'" data-gact="toggle" data-gr="黄金">黄金 '+gcount['黄金']+'</span>',
    '<span class="gs-btn gs-oth'+(gradeHidden['其他']?' off':'')+'" data-gact="toggle" data-gr="其他">其他 '+gcount['其他']+'</span>'
  ];
  var stats='<div class="gstat"><span class="gs-t">'+(state.graphBU?esc(divName[state.graphBU]||state.graphBU.toUpperCase()):'集团全景')+'</span>'+gs.join('')+'</div>';
  var searchUI='<div class="gsearch"><input id="gq" placeholder="搜索企业 / 别名（过滤节点）" value="'+esc(state.graphQ||'')+'">'+(q?'<button data-gclear title="清除">×</button>':'')+'</div>';
  var hint='<div class="graph-intro"><strong>关系口径</strong><span>'+(state.graphBU?'连线表示该事业部规划名单中的归属，不代表已核实的采购或供货关系。':'节点代表事业部与规划名单企业，连线仅表示名单归属，不代表已核实的采购或供货关系。')+'</span></div><div class="hint">'+(state.graphBU?'点击企业节点查看客户详情；按规划分级着色。':'点击事业部进入该事业部视图；可搜索企业并筛选分级。')+'</div>';
  app.innerHTML=buSel+searchUI+stats+hint+'<div class="graphbox" id="graphbox"></div>';
  var cats=[{name:'钻石'},{name:'黄金'},{name:'其他'}];
  var chart=echarts.init($('graphbox'));
  chart.setOption({
    tooltip:{formatter:function(p){var d=p.data;return d.name+(d.isBu?'（事业部，点击联动主页）':(d.value?' · 别名/来源已绑定':''))}},
    series:[{type:'graph',layout:'force',roam:true,data:fData,links:fLinks,categories:cats,
      force:{repulsion:160,edgeLength:50,gravity:0.12},
      label:{show:true,position:'right',fontSize:10,color:'#33443c'},
      lineStyle:{color:'#9fb3a8',curveness:0.08},
      emphasis:{focus:'adjacency',lineStyle:{width:2}},
      itemStyle:{borderColor:'#fff',borderWidth:1}
    }]
  },true);
  chart.on('click',function(p){
    if(p.dataType!=='node')return;
    var n=p.data;
    if(n.isBu&&!state.graphBU&&n.bu){var dsel=$('division');if(dsel){dsel.value=n.bu}state.view='home';state.graphBU=n.bu;render();return}
    if(n.id&&!n.isBu){state.customer=n.id;state.tab='战略与项目';state.view='customer';render()}
  });
  window._lastChart=chart;
  var gq=document.getElementById('gq');
  if(gq)gq.addEventListener('input',function(){state.graphQ=this.value;render()});
  document.querySelectorAll('[data-gact="toggle"]').forEach(function(b){b.onclick=function(){var gr=b.dataset.gr;state.graphHide=state.graphHide||{};state.graphHide[gr]=!state.graphHide[gr];render()}});
  document.querySelectorAll('[data-gclear]').forEach(function(b){b.onclick=function(){state.graphQ='';render()}});
  document.querySelectorAll('[data-gbu]').forEach(function(b){b.onclick=function(){state.graphBU=b.dataset.gbu;state.graphHide={};render()}});
}
async function changeDataset(mode){$('messages').textContent='';try{var d;if(mode==='import'){var raw=localStorage.getItem('customer-intelligence-import-v1');if(!raw)throw new Error('尚无本机导入数据，请先打开数据管理导入。');d=JSON.parse(raw);var errors=CustomerData.validate(d);if(errors.length)throw new Error(errors.join('；'))}else if(mode==='official'){var response=await fetch('http://127.0.0.1:8899/api/v1/dataset',{cache:'no-store'});if(!response.ok)throw Error('正式数据接口不可用');d=await response.json();var check=CustomerData.validate(d);if(check.length)throw Error(check.join('；'))}else d=await CustomerData.load('customer_intelligence/data/'+(mode==='demo'?'demo':'public')+'.json');state.data=d;state.mode=mode;state.view='home';state.query='';sel.forEach(function(x){$(x).value=''});$('from').value='';$('to').value='';updateOptions();render()}catch(e){$('messages').textContent=e.message;if($('dataset'))$('dataset').value=state.mode}}
document.querySelector('.hub-nav').addEventListener('click',function(e){var b=e.target.closest('[data-view]');if(!b)return;state.view=b.dataset.view;render()});sel.concat(['from','to']).forEach(function(id){$(id).addEventListener('change',function(){$('messages').textContent='';if($('from').value&&$('to').value&&$('from').value>$('to').value){$('messages').textContent='起始日期不能晚于结束日期。';return}updateOptions();state.query='';render()})});$('reset').addEventListener('click',function(){sel.forEach(function(x){$(x).value=''});$('from').value='';$('to').value='';$('messages').textContent='';state.query='';updateOptions();render()});document.addEventListener('click',function(e){var el=e.target.closest('[data-customer],[data-event],[data-tab],[data-act],[data-view],[data-sgroup]');if(!el)return;if(el.dataset.sgroup){state.sourceGroup=el.dataset.sgroup;state.view='sources'}else if(el.dataset.customer){state.customer=el.dataset.customer;state.tab='战略与项目';state.view='customer'}else if(el.dataset.event){state.event=el.dataset.event;state.view='event'}else if(el.dataset.tab)state.tab=el.dataset.tab;else if(el.dataset.view)state.view=el.dataset.view;else if(el.dataset.act==='home')state.view='home';else if(el.dataset.act==='graph'){state.view='graph';state.graphBU=state.graphBU||''}render()});changeDataset('public');
})();
