(function(){'use strict';
var $=function(id){return document.getElementById(id)}, app=$('app'), sel=['division','industry','product','region','company'], state={data:null,mode:'public',view:'home',customer:null,event:null,tab:'企业画像',query:'',sort:'name',limit:15,graphBU:'',mktKey:'',mktCat:''}, labels={operation:'经营',investment:'投资项目',technology:'技术产品',supply_chain:'供应链',risk:'风险'}, projectStatus={announced:'公告',planned:'规划',signed:'签约',construction:'建设中',commissioning:'调试',operating:'投产',ramping:'爬坡',stable:'稳定量产',paused:'暂停',cancelled:'取消',unknown:'未知'},tabs=['企业画像','经营表现','战略布局','技术与需求','供应链','机会研判'];
function esc(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}function date(s){return s||'未披露'}function sources(ids){var list=(ids||[]).map(function(id){return state.data.sources.find(function(s){return s.id===id})}).filter(Boolean);if(!list.length)return '<div class="sources">来源：尚未提供</div>';return '<div class="sources">'+list.map(function(s){return '<div>'+ (s.url?'<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.title)+'</a>':esc(s.title||'来源未命名'))+' · '+esc(s.publisher||'发布方未填')+' · 发布：'+esc(date(s.publishedAt))+' · 采集：'+esc(date(s.retrievedAt))+'</div>'}).join('')+'</div>'}
function panel(title,body,extra){return '<section class="panel"><div class="head"><h2>'+esc(title)+'</h2>'+(extra||'')+'</div><div class="body">'+body+'</div></section>'}function empty(t){return '<div class="empty">'+esc(t||'暂无公开披露或尚未录入')+'</div>'}function tag(t,cl){return '<span class="tag '+(cl||'')+'">'+esc(t)+'</span>'}function companyName(id){var c=state.data.companies.find(function(x){return x.id===id});return c?c.name:'企业待核'}function sourceState(e){return ({verified:'已核验',partially_verified:'部分核验',pending:'待核验',conflicted:'来源冲突'})[e.evidenceStatus]||'待核验'}
function gradeOf(c){if(!window.CUSTOMER_BU_GROUPS)return[];var out=[];Object.keys(window.CUSTOMER_BU_GROUPS).forEach(function(bu){var g=window.CUSTOMER_BU_GROUPS[bu]||{};Object.keys(g).forEach(function(gr){if((g[gr]||[]).indexOf(c.name)>-1)out.push({bu:bu,grade:gr})})});return out}function gradeTags(c,bu){var m=gradeOf(c).filter(function(x){return !bu||x.bu===bu});if(!m.length)return'<span class="tag">暂未分级</span>';return m.map(function(x){return '<span class="tag g-'+esc(x.bu)+'">'+esc(x.grade)+'</span>'}).join(' ')}
function val(id){return $(id).value}function getFilters(){return {division:val('division'),industry:val('industry'),product:val('product'),region:val('region'),company:val('company'),from:val('from'),to:val('to')}}
function matches(c,f){return (!f.division||(c.divisions||[]).includes(f.division))&&(!f.industry||c.industry===f.industry)&&(!f.product||(c.products||[]).includes(f.product))&&(!f.region||(c.regions||[]).includes(f.region))&&(!f.company||c.id===f.company)}
function allMatching(except){var f=getFilters();if(except)f[except]='';return state.data.companies.filter(function(c){return matches(c,f)})}
function options(id,values,placeholder){var el=$(id),old=el.value;el.innerHTML='<option value="">'+placeholder+'</option>'+values.map(function(v){return '<option value="'+esc(v[0])+'">'+esc(v[1])+'</option>'}).join('');if(old&&values.some(function(v){return String(v[0])===old}))el.value=old;else if(old)$('messages').textContent='部分筛选条件不适用于当前范围，已清除失效项。'}
function updateOptions(){var ds=state.data;options('division',ds.divisions.map(function(d){return[d.id,d.name]}),'全部事业部');var c=allMatching('industry');options('industry',Array.from(new Set(c.map(function(x){return x.industry}).filter(Boolean))).sort().map(function(x){return[x,x]}),'全部行业');c=allMatching('product');options('product',Array.from(new Set(c.flatMap(function(x){return x.products||[]}))).sort().map(function(x){return[x,x]}),'全部产品');c=allMatching('region');options('region',Array.from(new Set(c.flatMap(function(x){return x.regions||[]}))).sort().map(function(x){return[x,x]}),'全部区域');c=allMatching('company');options('company',c.map(function(x){return[x.id,x.name]}).sort(function(a,b){return a[1].localeCompare(b[1],'zh-CN')}),'全部企业')}
function companyIds(){return new Set(allMatching().filter(function(c){return !state.query||c.name.toLowerCase().includes(state.query.toLowerCase())}).map(function(c){return c.id}))}function within(v,f){if(!f.from&&!f.to)return true;if(!v)return false;return(!f.from||v>=f.from)&&(!f.to||v<=f.to)}function eventList(){var f=getFilters(),ids=companyIds();return state.data.events.filter(function(e){return (e.companyIds||[]).some(function(id){return ids.has(id)})&&(!f.division||!(e.divisionIds||[]).length||e.divisionIds.includes(f.division))&&within(e.eventDate||e.publishedAt,f)}).sort(function(a,b){return (b.eventDate||b.publishedAt||'').localeCompare(a.eventDate||a.publishedAt||'')})}function projectList(){var f=getFilters(),ids=companyIds();return state.data.projects.filter(function(p){return ids.has(p.companyId)&&(!f.division||!(p.divisionIds||[]).length||p.divisionIds.includes(f.division))&&within(p.statusAsOf,f)})}
function crumbs(){var x='<button data-act="home">综合主页</button>';if(state.view==='graph')x+=' / 客户关系图';if(state.view==='market')x+=' / 市场行情';if(state.view==='customer')x+=' / '+esc(companyName(state.customer));if(state.view==='event')x+=' / 事件与证据';if(state.view==='manage')x+=' / 数据管理';$('breadcrumbs').innerHTML=x}
function render(){crumbs();var m=state.data.meta||{};$('banner').className='notice '+(state.mode==='demo'||m.mode==='demo'?'demo':'');$('banner').textContent=state.mode==='demo'||m.mode==='demo'?'演示数据，非真实研究结论 · 示例企业、项目和事件均为虚构':(m.coverage||'客户覆盖范围待补充')+' '+(m.note||'');if(state.view==='home')home();else if(state.view==='graph')graph();else if(state.view==='market')market();else if(state.view==='customer')detail();else if(state.view==='event')eventDetail();else manage()}
function home(){var f=getFilters(),companies=allMatching(),events=eventList(),projects=projectList();if(state.query)companies=companies.filter(function(c){return c.name.toLowerCase().includes(state.query.toLowerCase())});companies=companies.slice().sort(function(a,b){return state.sort==='reverse'?b.name.localeCompare(a.name,'zh-CN'):a.name.localeCompare(b.name,'zh-CN')});var verified=state.data.companies.filter(function(c){return matches(c,f)&&c.status==='verified'}).length;var pending=events.filter(function(e){return e.evidenceStatus!=='verified'}).length;var metrics=[['观察对象',companies.length,'筛选及搜索结果'],['已核验企业',verified,'依据企业核验状态'],['期间事件',events.length,'事件日期优先；否则披露日期'],['项目动态',projects.length,'按状态日期筛选']];var mt='<div class="metrics">'+metrics.map(function(x){return '<div class="panel metric"><span>'+esc(x[0])+'</span><strong>'+esc(x[1])+'</strong><small>'+esc(x[2])+'</small></div>'}).join('')+'</div>';var vswitch='<div class="vswitch"><button data-act="graph" class="primary">◉ 客户关系图</button><button data-act="market" class="primary">◉ 市场行情</button><span class="muted">行业公开行情 · 由定时采集自动更新</span></div>';var rows=companies.slice(0,state.limit).map(function(c){return '<tr><td><button class="link" data-customer="'+esc(c.id)+'">'+esc(c.name)+'</button></td><td>'+esc(c.industry||'待核验')+'</td><td>'+esc((c.products||[]).join('、')||'待核验')+'</td><td>'+esc((c.regions||[]).join('、')||'待核验')+'</td><td>'+gradeTags(c,f.division)+'</td><td>'+tag(c.status==='verified'?'已核验':'待核验','warn')+'</td></tr>'}).join('');var search='<div class="search"><input id="search" aria-label="搜索企业" placeholder="搜索企业" value="'+esc(state.query)+'"><button id="sort" class="secondary">'+(state.sort==='name'?'名称升序':'名称降序')+'</button></div>';var list=rows?'<div class="tablewrap"><table class="table"><thead><tr><th>企业</th><th>行业</th><th>产品</th><th>区域</th><th>客户分级</th><th>状态</th></tr></thead><tbody>'+rows+'</tbody></table></div>'+(companies.length>state.limit?'<div class="gap"><button id="more" class="secondary">显示更多（'+state.limit+' / '+companies.length+'）</button></div>':''):empty('当前条件下没有企业');var ev=events.length?events.map(function(e){return '<div class="row">'+tag(labels[e.category]||'其他')+' '+tag(sourceState(e),'warn')+'<h3 class="gap"><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><p>'+esc(e.factualSummary||'暂无事实摘要')+'</p><div class="meta">'+esc((e.companyIds||[]).map(companyName).join('、'))+' · 发生：'+esc(date(e.eventDate))+' · 披露：'+esc(date(e.publishedAt))+'</div></div>'}).join(''):empty('当前范围暂无事件');var proj=projects.length?Object.keys(projectStatus).map(function(code){var group=projects.filter(function(p){return p.status===code});if(!group.length)return '';return '<div class="row"><h3>'+esc(projectStatus[code])+' · '+group.length+' 项</h3>'+group.map(function(p){return '<div class="row"><strong>'+esc(p.projectName)+'</strong><p>'+esc(companyName(p.companyId))+' · '+esc(p.region||'区域待核')+'</p><div class="meta">状态日期：'+esc(date(p.statusAsOf))+' · 设计产能：'+(p.capacityValue==null?'未披露':esc(p.capacityValue+' '+(p.capacityUnit||'')))+'</div>'+sources(p.sourceIds)+'</div>'}).join('')+'</div>'}).join(''):empty('当前范围暂无项目资料');app.innerHTML=vswitch+mt+'<div class="grid"><div class="stack">'+panel('客户全景',list,search)+panel('战略与项目',proj)+'</div><div class="stack">'+panel('重大事件',ev,tag('待核验 '+pending,'warn'))+panel('经营、技术与供应链',empty('暂无可比较的结构化指标或公开关系数据'))+'</div></div>';var input=$('search');input.addEventListener('input',function(){state.query=input.value;state.limit=15;var start=input.selectionStart;home();$('search').focus();$('search').setSelectionRange(start,start)});$('sort').addEventListener('click',function(){state.sort=state.sort==='name'?'reverse':'name';home()});if($('more'))$('more').addEventListener('click',function(){state.limit+=15;home()})}
function detail(){var c=state.data.companies.find(function(x){return x.id===state.customer});if(!c){state.view='home';render();return}var ev=eventList().filter(function(e){return(e.companyIds||[]).includes(c.id)}),projects=projectList().filter(function(p){return p.companyId===c.id}),obs=state.data.observations.filter(function(o){return o.companyId===c.id&&within(o.periodEnd,getFilters())}),body='';if(state.tab==='企业画像')body='<div class="facts"><div class="fact"><b>细分行业</b>'+esc(c.industry||'暂无公开披露')+'</div><div class="fact"><b>产品</b>'+esc((c.products||[]).join('、')||'暂无公开披露')+'</div><div class="fact"><b>区域</b>'+esc((c.regions||[]).join('、')||'暂无公开披露')+'</div><div class="fact"><b>客户分级</b>'+gradeTags(c,'')+'<div class="hint">按各事业部五年规划 "看客户" 分层口径；同一企业可在多事业部拥有不同分级。</div></div><div class="fact"><b>别名 / 主体全称</b>'+esc((c.aliases||[]).join('、')||'暂无公开别名')+'</div></div><p class="muted">企业主体及事业部关联：'+(c.status==='verified'?'已核验':'待核验')+'；最近核验：'+esc(date(c.lastVerifiedAt))+'</p>';
else if(state.tab==='经营表现')body=obs.length?obs.map(function(o){return '<div class="row"><h3>'+esc(o.metricCode)+'</h3><p>'+(o.value==null?'未披露':esc(o.value+' '+(o.unit||'')))+'</p><div class="meta">期间：'+esc(date(o.periodStart))+' 至 '+esc(date(o.periodEnd))+' · 口径：'+esc(o.reportScope||'未注明')+' · 最近核验：'+esc(date(o.verifiedAt))+'</div>'+sources(o.sourceIds)+'</div>'}).join(''):empty();
else if(state.tab==='战略布局')body=projects.length?projects.map(function(p){return '<div class="row"><h3>'+esc(p.projectName)+'</h3><p>状态：'+esc(projectStatus[p.status]||'未知')+' · 设计产能：'+(p.capacityValue==null?'未披露':esc(p.capacityValue+' '+(p.capacityUnit||'')))+'</p><div class="meta">状态日期：'+esc(date(p.statusAsOf))+'</div>'+sources(p.sourceIds)+'</div>'}).join(''):empty();
else {var categories=state.tab==='技术与需求'?['technology']:state.tab==='供应链'?['supply_chain']:state.tab==='机会研判'?['operation','investment','technology','supply_chain','risk']:[];var items=ev.filter(function(e){return categories.includes(e.category)});body=items.length?items.map(function(e){return '<div class="row"><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><p>'+esc(state.tab==='机会研判'?(e.impactHypothesis||'暂无研究判断'):(e.factualSummary||'暂无事实摘要'))+'</p><div class="meta">披露：'+esc(date(e.publishedAt))+' · '+esc(sourceState(e))+'</div></div>'}).join(''):empty()}
var nav='<div class="tabs">'+tabs.map(function(t){return '<button class="'+(t===state.tab?'on':'')+'" data-tab="'+esc(t)+'">'+esc(t)+'</button>'}).join('')+'</div>';app.innerHTML='<div class="panel detail"><div class="head"><div><h2>'+esc(c.name)+'</h2><div class="meta">最近核验：'+esc(date(c.lastVerifiedAt))+' · 客户关系待核</div></div>'+tag(c.status==='verified'?'企业已核验':'企业待核验','warn')+'</div>'+nav+'<div class="body">'+body+'</div></div>'+panel('近期事件',ev.length?ev.map(function(e){return '<div class="row"><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button><div class="meta">披露：'+esc(date(e.publishedAt))+' · '+esc(sourceState(e))+'</div></div>'}).join(''):empty())}
function eventDetail(){var e=state.data.events.find(function(x){return x.id===state.event});if(!e){state.view='home';render();return}app.innerHTML=panel(e.title,tag(sourceState(e),'warn')+'<p class="summary">'+esc(e.factualSummary||'事实摘要待补充')+'</p><div class="meta">事件发生：'+esc(date(e.eventDate))+' · 公开披露：'+esc(date(e.publishedAt))+' · 统计期间截至：'+esc(date(e.periodEnd))+' · 最近核验：'+esc(date(e.lastReviewedAt))+'</div><div class="gap">'+sources(e.sourceIds)+'</div><div class="row"><h3>潜在影响 · 研究判断</h3><p>'+esc(e.impactHypothesis||'尚未形成判断')+'</p></div><div class="row"><h3>反证与限制</h3><p>'+esc(e.counterEvidence||'待补充')+'</p></div>')}
function manage(){app.innerHTML='<section class="panel manage"><div class="head"><h2>数据管理</h2></div><div class="body"><p>选择 UTF-8 编码的 JSON 数据文件。导入前校验字段、关联、日期、单位和来源；导入数据单独保存在当前浏览器，不会覆盖原始数据文件。</p><div class="actions"><input id="file" type="file" accept="application/json,.json"><button id="download" class="secondary">导出当前数据 JSON</button><button id="clear" class="secondary">清除本机导入</button></div><p id="import-result" role="status" class="muted"></p><p>要长期使用，可将校验通过并导出的 JSON 保存为项目中的数据文件；原有公开资料和演示数据不会被导入操作覆盖。</p></div></section>'; $('file').addEventListener('change',function(e){var file=e.target.files[0];if(!file)return;file.text().then(function(t){var d=JSON.parse(t),errors=CustomerData.validate(d);if(errors.length){$('import-result').className='error';$('import-result').textContent='导入失败：\n'+errors.join('\n');return}try{localStorage.setItem('customer-intelligence-import-v1',JSON.stringify(d))}catch(err){$('import-result').className='error';$('import-result').textContent='无法保存到本机浏览器：'+err.message;return}state.data=d;state.mode='import';$('dataset').value='import';sel.forEach(function(x){$(x).value=''});$('from').value='';$('to').value='';updateOptions();$('import-result').className='success';$('import-result').textContent='导入成功并保存至当前浏览器。';$('banner').textContent=(d.meta||{}).mode==='demo'?'演示数据，非真实研究结论 · 示例企业、项目和事件均为虚构':'本机导入数据 · '+((d.meta||{}).coverage||'请确认资料来源及适用范围');$('banner').className='notice '+((d.meta||{}).mode==='demo'?'demo':'')}).catch(function(err){$('import-result').className='error';$('import-result').textContent='导入失败：'+err.message})});$('download').addEventListener('click',function(){var blob=new Blob([JSON.stringify(state.data,null,2)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='customer-intelligence-data.json';a.click();URL.revokeObjectURL(a.href)});$('clear').addEventListener('click',function(){localStorage.removeItem('customer-intelligence-import-v1');$('dataset').value='public';changeDataset('public')})}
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
  var hint='<div class="hint">'+(state.graphBU?'节点大小=已绑定来源与别名数量；金黄=钻石/黄金客户；灰=未分级配置企业；点击客户节点下钻详情':'节点=事业部（点击可联动主页该BU筛选），连线代表客户归属；金黄=钻石/黄金分级客户；可搜索/按分级显隐')+'</div>';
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
    if(n.id&&!n.isBu){state.customer=n.id;state.tab='企业画像';state.view='customer';render()}
  });
  window._lastChart=chart;
  var gq=document.getElementById('gq');
  if(gq)gq.addEventListener('input',function(){state.graphQ=this.value;render()});
  document.querySelectorAll('[data-gact="toggle"]').forEach(function(b){b.onclick=function(){var gr=b.dataset.gr;state.graphHide=state.graphHide||{};state.graphHide[gr]=!state.graphHide[gr];render()}});
  document.querySelectorAll('[data-gclear]').forEach(function(b){b.onclick=function(){state.graphQ='';render()}});
  document.querySelectorAll('[data-gbu]').forEach(function(b){b.onclick=function(){state.graphBU=b.dataset.gbu;state.graphHide={};render()}});
}
function market(){
  if(typeof echarts==='undefined'){app.innerHTML=panel('市场行情',empty('ECharts 未加载，无法绘制行情图表'));return}
  if(window._lastChart){try{window._lastChart.dispose()}catch(e){}window._lastChart=null}
  if(typeof ELECTROLYTE_DATA==='undefined'){app.innerHTML=panel('市场行情',empty('电解液行情数据未加载（electrolyte_data.js）'));return}
  var el=ELECTROLYTE_DATA||{};
  var seriesKeys=Object.keys(el).filter(function(k){return Array.isArray(el[k])&&el[k].length});
  var hint='<div class="hint">行业公开现货行情（SMM 电解液 / cngold 碳酸锂），由本地定时采集任务自动更新；仅为产业链景气背景，不代表任何单一客户专属披露指标。预警为价格走势提示，情景测算为基于单耗假设的敏感性参考，非企业披露数据。</div>';
  var chartBox='<div id="mktChart" style="width:100%;height:460px"></div>';
  var alertBox='<div class="gap"><h3>价格预警（近 20 日涨跌 · 红涨绿跌）</h3><div id="mktAlert" class="gap"></div><h3>情景测算 · 碳酸锂 → 磷酸铁锂正极成本敏感性</h3><div id="mktScen" class="mkt-scen"></div></div>';
  app.innerHTML=panel('市场行情（行业现货 · 定时自动更新）',hint+'<div class="mkt-tabs" id="mktTabs"></div>'+chartBox+alertBox);
  var t=document.getElementById('mktTabs');
  t.innerHTML='<select id="mktMetric" class="secondary"><option value="">全部电解液 / 添加剂 / 溶剂 / 碳酸锂</option>'+seriesKeys.map(function(k){return '<option value="'+esc(k)+'">'+esc(k)+'</option>'}).join('')+'<option value="__cbt">碳酸锂·电池级</option><option value="__cind">碳酸锂·工业级</option></select>';
  var s=document.getElementById('mktMetric');
  if(s)s.value=state.mktKey||'';
  if(s)s.addEventListener('change',function(){state.mktKey=this.value;state.view='market';render()});
  function pctChg(cur,prev){return (prev&&prev>0)?((cur/prev-1)*100):null}
  function arrow(p){if(p==null)return '<span class="tag gray">—</span>';var up=p>0.5;var dn=p<-0.5;if(!up&&!dn)return '<span class="tag gray">0%</span>';return '<span class="tag '+(up?'alert-up':'alert-dn')+'">'+(up?'▲':'▼')+Math.abs(p).toFixed(1)+'%</span>'}
  function renderMktAlert(el,carbonate){
    var box=document.getElementById('mktAlert');if(!box)return;
    var cells=[];
    function each(name,arr,priceSel){
      if(!arr||arr.length<25)return;
      var cur=priceSel(arr[arr.length-1]);
      var day5=priceSel(arr[Math.max(0,arr.length-6)]);
      var day20=priceSel(arr[Math.max(0,arr.length-21)]);
      var day60=priceSel(arr[Math.max(0,arr.length-61)]);
      if(cur==null||day20==null)return;
      cells.push('<tr><td>'+esc(name)+'</td><td style="text-align:right">'+esc(Math.round(cur))+'</td><td style="text-align:right">'+arrow(pctChg(cur,day5))+'</td><td style="text-align:right">'+arrow(pctChg(cur,day20))+'</td><td style="text-align:right">'+arrow(pctChg(cur,day60))+'</td></tr>');
    }
    Object.keys(el).forEach(function(k){each(k,el[k],function(r){return r['均价']!=null?parseFloat(r['均价']):null})});
    each('碳酸锂·电池级',Array.isArray(carbonate.battery_grade)?carbonate.battery_grade:null,function(r){return r.price});
    each('碳酸锂·工业级',Array.isArray(carbonate.industrial_grade)?carbonate.industrial_grade:null,function(r){return r.price});
    if(!cells.length){box.innerHTML=empty('暂无可计算的行情序列');return}
    box.innerHTML='<div class="tablewrap"><table class="table"><thead><tr><th>序列</th><th style="text-align:right">最新价</th><th style="text-align:right">5日</th><th style="text-align:right">20日</th><th style="text-align:right">60日</th></tr></thead><tbody>'+cells.join('')+'</tbody></table></div><div class="hint">涨跌幅按可交易近 5/20/60 日对比；▲红=上涨、▼绿=下跌（中国口径红涨绿跌）。仅用于快速扫出近期异动序列，非投资建议。</div>';
  }
  function renderMktScen(carbonate){
    var box=document.getElementById('mktScen');if(!box)return;
    var cur=null;
    if(Array.isArray(carbonate.battery_grade)&&carbonate.battery_grade.length)cur=carbonate.battery_grade[carbonate.battery_grade.length-1].price;
    var curV=cur||90000;
    var unit='元/吨';
    var sens=0.24; // 碳酸锂单耗：生产 1 吨磷酸铁锂正极约耗 0.22~0.25 吨碳酸锂（行业经验假设）
    function cost(v){return (v/10000)*sens} // 单耗对应每吨正极碳酸锂原料成本（万元/吨）
    var scen=[['低位情景',curV*0.80],['当前（电池级现价）',curV],['高位情景',curV*1.20]];
    var rows=scen.map(function(s){return '<tr><td>'+esc(s[0])+'</td><td style="text-align:right">'+esc(Math.round(s[1]))+'</td><td style="text-align:right">'+cost(s[1]).toFixed(1)+' 万元/吨</td><td style="text-align:right">'+(cost(s[1])-cost(curV)>=0?'+':'')+(cost(s[1])-cost(curV)).toFixed(2)+' 万元/吨</td></tr>'}).join('');
    box.innerHTML='<div class="tablewrap"><table class="table"><thead><tr><th>碳酸锂情景</th><th style="text-align:right">碳酸锂价（'+esc(unit)+'）</th><th style="text-align:right">单耗对应正极原料成本</th><th style="text-align:right">较当前变动</th></tr></thead><tbody>'+rows+'</tbody></table></div><div class="hint">测算口径：假设 1 吨磷酸铁锂正极约耗 0.24 吨碳酸锂（单耗为行业经验区间 0.22~0.25 的中间值，非企业披露）。碳酸锂每变动 1 万元/吨，对应正极碳酸锂原料成本约 ±'+ (sens*10000/10000).toFixed(2) +' 万元/吨。仅供成本敏感性参考，非价格预测。</div>';
  }
  function draw(){
    if(window._lastChart){try{window._lastChart.dispose()}catch(e){}window._lastChart=null}
    var chartEl=document.getElementById('mktChart');if(!chartEl)return;
    fetch('carbonate_spot_price_merged.json?_t='+Date.now()).then(function(r){return r.ok?r.json():Promise.reject(new Error('HTTP '+r.status))}).then(function(cb){
      var carbonate=cb&&cb.data||{};
      var unit=(Array.isArray(carbonate.battery_grade)&&carbonate.battery_grade[0])?carbonate.battery_grade[0].unit:'元/吨';
      var series=[],cats=[];
      function pick(row){return row['均价']!=null?parseFloat(row['均价']):null}
      if(state.mktKey==='__cbt'||state.mktKey==='__cind'){
        var gd=state.mktKey==='__cbt'?'battery_grade':'industrial_grade';
        var rows=Array.isArray(carbonate[gd])?carbonate[gd]:[];
        var nm=state.mktKey==='__cbt'?'碳酸锂·电池级':'碳酸锂·工业级';
        series.push({name:nm,type:'line',showSymbol:false,smooth:true,data:rows.map(function(r){return r.price})});
        cats=rows.map(function(r){return String(r.date).slice(0,10)});
      }else if(state.mktKey){
        var rows=el[state.mktKey]||[];
        series.push({name:state.mktKey,type:'line',showSymbol:false,smooth:true,data:rows.map(pick)});
        cats=rows.map(function(r){return r['日期']||''});
      }else{
        seriesKeys.forEach(function(k){var rows=el[k]||[];if(!rows.length)return;series.push({name:k,type:'line',showSymbol:false,smooth:true,data:rows.map(pick)});if(rows.length>cats.length)cats=rows.map(function(r){return r['日期']||''})});
        var bRows=Array.isArray(carbonate.battery_grade)?carbonate.battery_grade:[];
        if(bRows.length){series.push({name:'碳酸锂·电池级',type:'line',showSymbol:false,smooth:true,data:bRows.map(function(r){return r.price})});if(bRows.length>cats.length)cats=bRows.map(function(r){return String(r.date).slice(0,10)})}
      }
      if(!series.length){chartEl.innerHTML=empty('暂无可绘制序列');return}
      var chart=echarts.init(chartEl);window._lastChart=chart;
      var isCarbonate=state.mktKey==='__cbt'||state.mktKey==='__cind';
      chart.setOption({backgroundColor:'transparent',animation:false,tooltip:{trigger:'axis'},legend:{type:'scroll',top:0,data:series.map(function(s){return s.name})},grid:{left:80,right:30,top:40,bottom:70},xAxis:{type:'category',data:cats,axisLabel:{rotate:45}},yAxis:{type:'value',scale:true,name:isCarbonate?unit:'元/吨'},dataZoom:[{type:'inside'},{type:'slider',bottom:8}],series:series});
      renderMktAlert(el,carbonate);
      renderMktScen(carbonate);
    }).catch(function(e){chartEl.innerHTML=empty('行情数据加载失败：'+e.message)});
  }
  draw();
}
async function changeDataset(mode){$('messages').textContent='';try{var d;if(mode==='import'){var raw=localStorage.getItem('customer-intelligence-import-v1');if(!raw)throw new Error('尚无本机导入数据，请先打开数据管理导入。');d=JSON.parse(raw);var errors=CustomerData.validate(d);if(errors.length)throw new Error(errors.join('；'))}else if(mode==='official'){var response=await fetch('http://127.0.0.1:8899/api/v1/dataset',{cache:'no-store'});if(!response.ok)throw Error('正式数据接口不可用');d=await response.json();var check=CustomerData.validate(d);if(check.length)throw Error(check.join('；'))}else d=await CustomerData.load('customer_intelligence/data/'+(mode==='demo'?'demo':'public')+'.json');state.data=d;state.mode=mode;state.view='home';state.query='';sel.forEach(function(x){$(x).value=''});$('from').value='';$('to').value='';updateOptions();render()}catch(e){$('messages').textContent=e.message;$('dataset').value=state.mode}}
$('dataset').addEventListener('change',function(){changeDataset(this.value)});$('management').addEventListener('click',function(){state.view='manage';render()});sel.concat(['from','to']).forEach(function(id){$(id).addEventListener('change',function(){$('messages').textContent='';if($('from').value&&$('to').value&&$('from').value>$('to').value){$('messages').textContent='起始日期不能晚于结束日期。';return}updateOptions();state.view='home';state.query='';render()})});$('reset').addEventListener('click',function(){sel.forEach(function(x){$(x).value=''});$('from').value='';$('to').value='';$('messages').textContent='';state.query='';state.view='home';updateOptions();render()});document.addEventListener('click',function(e){var el=e.target.closest('[data-customer],[data-event],[data-tab],[data-act]');if(!el)return;if(el.dataset.customer){state.customer=el.dataset.customer;state.tab='企业画像';state.view='customer'}else if(el.dataset.event){state.event=el.dataset.event;state.view='event'}else if(el.dataset.tab)state.tab=el.dataset.tab;else if(el.dataset.act==='home')state.view='home';else if(el.dataset.act==='graph'){state.view='graph';state.graphBU=state.graphBU||''}else if(el.dataset.act==='market')state.view='market';render()});changeDataset('public');
})();
