(function(){'use strict';
var $=function(id){return document.getElementById(id)}, app=$('app'), sel=['division','industry','product','region','company'], state={data:null,mode:'public',view:'home',customer:null,event:null,tab:'战略与项目',query:'',sort:'name',limit:15,graphBU:'',ledgerMode:'week',ledgerCategory:'',ledgerSearch:'',ledgerScope:'all',ledgerRole:'all',ledgerSegment:'all',ledgerExpandedCustomer:'',ledgerDetailTab:'all',ledgerPageSize:24,sourceGroup:'all',sourceQuery:'',lgOnly:false}, labels={operation:'经营',investment:'投资项目',technology:'产品与技术',supply_chain:'供应链动态',risk:'需求变化'}, projectStatus={announced:'公告',planned:'规划',signed:'签约',construction:'建设中',commissioning:'调试',operating:'投产',ramping:'爬坡',stable:'稳定量产',paused:'暂停',cancelled:'取消',unknown:'待核实'},tabs=['战略与项目','产品与技术','需求与风险','供应链与合作','机会与行动','全部动态'];function phaseOf(p){return p&&p.phase?(String(p.phase).replace(/^前缀|/,'')):(p&&projectStatus[p.status]?projectStatus[p.status]:'')}
function esc(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}function date(s){return s||'未披露'}function asLocal(s){if(!s)return null;if(/^\d{4}-\d{2}-\d{2}$/.test(s))return new Date(s+'T04:00:00.000Z');if(/^\d{4}-\d{2}-\d{2}[T ]/.test(s)&&!/(Z|[+-]\d{2}:?\d{2})$/i.test(s))return new Date(s.replace(' ','T')+'+08:00');return new Date(s)}function reportingWindow(now){var p=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).reduce(function(o,x){o[x.type]=x.value;return o},{}),y=Number(p.year),m=Number(p.month),d=Number(p.day),day=Date.UTC(y,m-1,d),dow=new Date(day).getUTCDay(),back=(dow+1)%7,sat=day-back*86400000,start=new Date(sat-8*3600000),end=new Date(sat+6*86400000+4*3600000),next=new Date(sat+7*86400000-8*3600000),stamp=function(v){var z=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(v).reduce(function(o,x){o[x.type]=x.value;return o},{});return z.year+'-'+z.month+'-'+z.day};return{start:start,end:end,next:next,closed:new Date(now)>=end,stamp:stamp}}function published(e){return e.publishedAt||((e.sourceIds||[]).map(function(id){return state.data.sources.find(function(s){return s.id===id})}).filter(Boolean).map(function(s){return s.publishedAt}).filter(Boolean).sort().pop())||null}function inWindow(e,w){var p=asLocal(published(e));return p&&p>=w.start&&p<=w.end}function sources(ids){var list=(ids||[]).map(function(id){return state.data.sources.find(function(s){return s.id===id})}).filter(Boolean);if(!list.length)return '<div class="sources">来源：尚未提供</div>';return '<div class="sources">'+list.map(function(s){return '<div>'+ (s.url?'<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.title)+'</a>':esc(s.title||'来源未命名'))+' · '+esc(s.publisher||'发布方未填')+' · 发布：'+esc(date(s.publishedAt))+' · 采集：'+esc(date(s.retrievedAt))+'</div>'}).join('')+'</div>'}
function panel(title,body,extra){return '<section class="panel"><div class="head"><h2>'+esc(title)+'</h2>'+(extra||'')+'</div><div class="body">'+body+'</div></section>'}function empty(t){return '<div class="empty">'+esc(t||'暂无公开披露或尚未录入')+'</div>'}function tag(t,cl){return '<span class="tag '+(cl||'')+'">'+esc(t)+'</span>'}function companyName(id){var c=state.data.companies.find(function(x){return x.id===id});return c?c.name:'企业待核'}function sourceState(e){return ({verified:'已核验',partially_verified:'部分核验',pending:'待核验',conflicted:'来源冲突'})[e.evidenceStatus]||'待核验'}
var MD_AXIS={A:{'增长':['↑','up'],'收缩':['↓','down'],'结构转移':['⇄','shift'],'区域迁移':['↗','move'],'暂未见方向性变化':['→','flat'],'证据不足':['?','unk']},B:{'战略':'str','框架':'frm','订单':'ord','项目建设':'con','试产':'trial','量产':'mp','爬坡':'ramp','采购':'proc','发货':'ship','验收':'acc','延期':'delay','取消':'cancel','未知':'unk'},C:{'已供货':'supply','已有长协未兑现':'contract','认证或准入待核':'qual','潜在需求':'potential','暂无可见关联':'none','未知':'unk'}};
function mdAxis(k,label,val){if(!val)return'<span class="mdax md-pend" title="'+label+' 尚未覆盖/信息不足">'+label+' 待核</span>';var m=(MD_AXIS[k]||{});var arr=m[val];var cls=k==='A'?(arr&&arr[1]?'md-dir-'+arr[1]:'md-dir-unk'):(k==='B'?'md-stg':(m[val]?'md-rel-'+m[val]:'md-rel-unk'));return'<span class="mdax '+cls+'" title="'+label+'">'+label+' · '+esc(val)+'</span>'}
function mdBadges(e){var h=mdAxis('A','需求方向',e.demandDirection)+mdAxis('B','兑现阶段',e.realizationStage)+mdAxis('C','龙蟠关联',e.longpanRelation);var ap=e.alertPriority?'<span class="mdax md-ap md-ap-'+esc(e.alertPriority)+'">'+esc(e.alertPriority)+' 预警</span>':'<span class="mdax md-ap md-pend">预警 待核</span>';var evd=e.evidenceStrength?'<span class="mdax md-es">证据强度 '+esc(e.evidenceStrength)+'</span>':'';var chem=e.chemistry?'<span class="mdax md-chem">体系 '+esc(e.chemistry)+'</span>':'';return h+ap+evd+chem}
function mdAxisBadges(dm){var h=mdAxis('A','需求方向',dm.demandDirection)+mdAxis('B','兑现阶段',dm.realizationStage)+mdAxis('C','龙蟠关联',dm.longpanRelation);var ap=dm.alertPriority?'<span class="mdax md-ap md-ap-'+esc(dm.alertPriority)+'">'+esc(dm.alertPriority)+' 预警</span>':'';var evd=dm.evidenceStrength?'<span class="mdax md-es">证据 '+esc(dm.evidenceStrength)+'</span>':'';return h+ap+evd}
function demandAxisBadges(dm){var axes=[['需求',dm.demandDirection],['阶段',dm.realizationStage],['关联',dm.longpanRelation]],hidden=['未知','暂无可见关联','证据不足'];return axes.filter(function(x){return x[1]&&hidden.indexOf(x[1])<0}).map(function(x){return '<span class="demand-chip"><em>'+x[0]+'</em>'+esc(x[1])+'</span>'}).join('')}
function gradeOf(c){if(!window.CUSTOMER_BU_GROUPS)return[];var out=[];Object.keys(window.CUSTOMER_BU_GROUPS).forEach(function(bu){var g=window.CUSTOMER_BU_GROUPS[bu]||{};Object.keys(g).forEach(function(gr){if((g[gr]||[]).indexOf(c.name)>-1)out.push({bu:bu,grade:gr})})});return out}function gradeTags(c,bu){var m=gradeOf(c).filter(function(x){return !bu||x.bu===bu});if(!m.length)return'<span class="tag">暂未分级</span>';return m.map(function(x){var bn=(state.data.divisions.find(function(d){return d.id===x.bu})||{}).name||x.bu;return '<span class="tag g-'+esc(x.bu)+'">'+esc(bn)+' · '+esc(x.grade)+'</span>'}).join(' ')}function relationshipLabel(c,bu){var hasEvidence=(c.sourceIds||[]).length>0,relations=(c.buNatures||[]).filter(function(x){return !bu||x.bu===bu});return hasEvidence&&relations.length?relations.map(function(x){return x.nature}).join('、')+'（待逐项核对）':'观察/规划名单 · 客户关系待核'}
function val(id){return $(id).value}function getFilters(){return {division:val('division'),industry:val('industry'),product:val('product'),region:val('region'),company:val('company'),query:state.query}}
function matches(c,f){return (!f.division||(c.divisions||[]).includes(f.division))&&(!f.industry||c.industry===f.industry)&&(!f.product||(c.products||[]).includes(f.product))&&(!f.region||(c.regions||[]).includes(f.region))&&(!f.company||c.id===f.company)}
function allMatching(except){var f=getFilters();if(except)f[except]='';return state.data.companies.filter(function(c){return matches(c,f)})}
function options(id,values,placeholder){var el=$(id),old=el.value;el.innerHTML='<option value="">'+placeholder+'</option>'+values.map(function(v){return '<option value="'+esc(v[0])+'">'+esc(v[1])+'</option>'}).join('');if(old&&values.some(function(v){return String(v[0])===old}))el.value=old;else if(old)$('messages').textContent='部分筛选条件不适用于当前范围，已清除失效项。'}
function updateOptions(){var ds=state.data;options('division',ds.divisions.map(function(d){return[d.id,d.name]}),'全部事业部');var c=allMatching('industry');options('industry',Array.from(new Set(c.map(function(x){return x.industry}).filter(Boolean))).sort().map(function(x){return[x,x]}),'全部行业');c=allMatching('product');options('product',Array.from(new Set(c.flatMap(function(x){return x.products||[]}))).sort().map(function(x){return[x,x]}),'全部产品');c=allMatching('region');options('region',Array.from(new Set(c.flatMap(function(x){return x.regions||[]}))).sort().map(function(x){return[x,x]}),'全部区域');c=allMatching('company');options('company',c.map(function(x){return[x.id,x.name]}).sort(function(a,b){return a[1].localeCompare(b[1],'zh-CN')}),'全部企业')}
function companyIds(){return new Set(allMatching().map(function(c){return c.id}))}function dateKey(v){if(!v)return null;var d=asLocal(v);if(!d||isNaN(d.getTime()))return String(v).slice(0,10);return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(d).reduce(function(o,x){o[x.type]=x.value;return o},{}).year+'-'+new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',month:'2-digit'}).format(d)+'-'+new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',day:'2-digit'}).format(d)}function within(v,f){if(!f.from&&!f.to)return true;var k=dateKey(v);if(!k)return false;return(!f.from||k>=f.from)&&(!f.to||k<=f.to)}
function queryHit(q,fields){if(!q)return true;q=q.toLowerCase();return fields.some(function(x){return String(x==null?'':x).toLowerCase().indexOf(q)>-1})}
function companyHit(q,c){return queryHit(q,[c.name].concat(c.aliases||[],c.products||[],c.industry||'',(c.regions||[])))}
function eventQueryHit(q,e){if(!q)return true;var co=(e.companyIds||[]).map(function(id){return state.data.companies.find(function(x){return x.id===id})}).filter(Boolean);if(co.some(function(c){return companyHit(q,c)}))return true;return queryHit(q,[e.title,e.factualSummary,e.impactHypothesis,e.eventDate,e.publishedAt,(e.sourceIds||[]).map(function(id){var s=state.data.sources.find(function(x){return x.id===id});return s?s.title:''}).join(' ')])}
function projectQueryHit(q,p){if(!q)return true;var c=state.data.companies.find(function(x){return x.id===p.companyId});if(c&&companyHit(q,c))return true;return queryHit(q,[p.projectName,p.productType,p.region,p.phase,(p.sourceIds||[]).map(function(id){var s=state.data.sources.find(function(x){return x.id===id});return s?s.title:''}).join(' ')])}
function eventList(dateBasis){var f=getFilters(),ids=companyIds(),q=state.query;return state.data.events.filter(function(e){var linked=(e.companyIds||[]).filter(function(id){return ids.has(id)});if(!q&&!linked.length)return false;if(f.division){var divs=e.divisionIds||[];if(divs.length&&!divs.includes(f.division))return false;if(!divs.length&&!linked.some(function(id){var c=state.data.companies.find(function(x){return x.id===id});return c&&(c.divisions||[]).includes(f.division)}))return false}if(q&&!eventQueryHit(q,e))return false;return within(dateBasis==='published'?published(e):(e.eventDate||e.publishedAt),f)}).sort(function(a,b){var av=dateBasis==='published'?published(a):(a.eventDate||a.publishedAt||''),bv=dateBasis==='published'?published(b):(b.eventDate||b.publishedAt||'');return String(bv||'').localeCompare(String(av||''))})}function projectList(){var f=getFilters(),ids=companyIds(),q=state.query;return state.data.projects.filter(function(p){var c=state.data.companies.find(function(x){return x.id===p.companyId});if(!q&&!ids.has(p.companyId))return false;if(q&&!projectQueryHit(q,p))return false;if(f.division&&!((p.divisionIds||[]).length?p.divisionIds.includes(f.division):c&&(c.divisions||[]).includes(f.division)))return false;return within(p.statusAsOf,f)})}
function crumbs(){var x='';if(state.view==='map')x='客户项目地图';if(state.view==='customer')x=esc(companyName(state.customer));if(state.view==='event')x='事件与证据';if(state.view==='manage')x='数据管理';var el=$('breadcrumbs');el.innerHTML=x;el.hidden=!x}
function mapView(){
  var f=getFilters(),qs='customer_integrated_map.html?division='+encodeURIComponent(f.division||'all')+'&amp;data=official&amp;mapRevision=20261129_worldcopyfix';if(f.company)qs+='&amp;company='+encodeURIComponent(f.company);
  app.innerHTML='<iframe class="customer-map-frame" title="客户项目动态地图" loading="lazy" src="'+qs+'"></iframe>';
  var frame=app.querySelector('.customer-map-frame');
  frame.addEventListener('load',function(){try{var doc=frame.contentDocument,main=doc.querySelector('main');function size(){frame.style.height=(main.scrollHeight+2)+'px'}size();if(frame._observer)frame._observer.disconnect();frame._observer=new ResizeObserver(size);frame._observer.observe(main)}catch(e){frame.style.height='652px'}});
}

function render(){document.body.classList.toggle('map-view-active',state.view==='map');document.body.classList.toggle('customer-ledger-active',state.view==='ledger');document.body.classList.toggle('demand-analysis-active',state.view==='demand');crumbs();document.querySelectorAll('.hub-nav [data-view]').forEach(function(b){b.classList.toggle('on',b.dataset.view===state.view)});if(state.view==='home')home();else if(state.view==='ledger')ledger();else if(state.view==='map')mapView();else if(state.view==='demand')CustomerBriefing.render({state:state,app:app,esc:esc,published:published,sources:sources,logo:briefCompanyLogo});else if(state.view==='customer')detail();else if(state.view==='event')eventDetail();else manage()}
  function briefCompanyLogo(c,size){
    var files={'宁德时代':'catl.png','CATL':'catl.png','Stellantis-CATL':'catl.png','比亚迪':'byd.png','BYD':'byd.png','比亚迪电池':'byd.png','弗迪电池':'byd.png','亿纬锂能':'eve.png','瑞浦兰钧':'rept.jpg','蜂巢能源':'svolt.jpg','欣旺达':'sunwoda.png','国轩高科':'gotion.jpg','常州锂源':'assets/czly_logo.png','山东美多':'assets/sdmd_logo.png','龙蟠时代':'assets/lopal-logo.png','戴姆勒':'mercedes_star.svg','华为':'huawei.svg','英伟达':'nvidia.svg','广汽丰田':'gac_toyota.png','上汽通用五菱':'sgmw.png','远程汽车':'farizon_logo.jpg','五菱':'wuling.svg','采埃孚':'zf.svg','长城汽车':'gwm.svg','长城':'gwm.svg','福特':'ford.svg','阳光电源':'sungrow.svg','壳牌':'shell.svg','问界':'aito.svg','中创新航':'calb.png','博世':'bosch.svg','大众':'volkswagen_mark.svg','东方电气':'dongfang.svg','福田':'foton.svg','吉利':'geely.svg','极氪':'zeekr.png','零跑':'leapmotor.svg','奇瑞':'chery.svg','赛力斯':'seres.svg','特斯拉':'tesla.svg','小米':'xiaomi.svg','小鹏':'xpeng.svg','宇通':'yutong.jpg','长安':'changan.svg','中国重汽':'sinotruk.png','字节跳动':'bytedance.svg','LG新能源':'lg_energy.svg','宝马':'bmw.svg','楚能新能源':'cornex.jpg','三星SDI':'samsung_sdi.svg','丰田':'toyota.svg','一汽丰田':'toyota.svg','蔚来':'nio.svg','理想':'li_auto.svg','天合储能':'trina_storage.png','贝特瑞':'btr.png','晶科储能':'jinko.png','上汽':'saic.svg','东风':'dongfeng.png','东风商用车':'dongfeng.png','江淮':'jac.png','徐工':'xcmg.svg','三一':'sany.svg','潍柴':'weichai.svg','赣锋锂电':'ganfeng.jpg','多氟多':'dfd.png','LGC':'lg_chem.svg','POSCO（浦项）':'posco.jpg','PowerCo':'powerco.webp','ACC':'acc.png','ABF':'abf.png','雷克萨斯':'lexus.jpg','途虎':'tuhu.png','陕汽重卡':'shacman.png','中石化':'sinopec.jpg','中石油':'petrochina.webp','中联重科':'zoomlion.jpg','中车':'crrc.png','双登股份':'shuangdeng.jpg','一汽':'faw.png','一汽解放':'faw_jiefang.png','广汽':'gac.webp','三一红象':'sany.svg','奇瑞得壹':'chery.svg','吉曜通行':'geely.svg','邦普':'brunp.svg','锂白（蜂巢）':'svolt.jpg','广汽因湃':'gac.webp','海辰储能':'hithium.png','当升科技':'easpring.png','珠海冠宇':'cosmx.png','星恒电源':'phylion.png','FAAM':'faam.png','SK On':'skon.jpg','Verkor':'verkor.jpg','万向一二三':'a123.svg','昆宇电源':'cospowers.png','NextStar':'nextstar.png','UC':'ultium.jpg','Fixx Energy':'fixx_energy.png','寒武纪':'cambricon_official.svg','申菱环境':'shenling.svg','鹏辉能源':'greatpower.png','正力新能':'zenergy.png','唐锋':'tangfeng.png','云韬':'yuntao_alt.png','厦钨':'xtc.png','五矿':'minmetals_newenergy.png','海四达电源':'highstar.png','远景动力':'aesc.jpg','盛虹动能':'shenghong.png','尚水':'shangshui.png','英维克':'envicool.png','捷氢科技':'shpt_favicon.png','鸿基创能':'sinohykey.svg','重塑':'refire.jpg','法恩莱特':'finelyte.jpg','未势能源':'ftxt_dark.png','氢航':'hydrogencraft.png','锋源':'fenergy.png','清陶':'qingtao.png','清能股份':'qingneng2.jpg','湖南德赛电池':'desaybattery.png','三金锂电':'assets/lopal-logo.png','集瑞':'uniontruck_logo.png','广州现代':'hyundai.svg','巨湾':'gbtrnd_official_1.png','巴莫':'bamo_registered.jpg','瑞翔':'reshine_logo_crop.jpg','中汽新能':'faw.png','国氢':'spic_logo.png','成都轻绿':'hydrogreen_official_logo.png','华鼎国联':'huading_zhaopin.png','理工氢电':'wuthypower_logo.png','盛世盈创':'shengyingchuang_1.jpg','氢澜':'hywave_official_derived.jpg','氢璞':'nowogen_official.jpg'};
    var file=files[c.name]||'';if(file&& !/\.svg$/i.test(file)){file='fitted/'+(file.indexOf('assets/')===0?'root_':'')+file.split('/').pop().replace(/\.[^.]+$/,'.png')}var src=file?(file.indexOf('assets/')===0?file:'customer_intelligence/data/client_logos/'+file):'';
    var mark=file?'<img src="'+src+'" alt="'+esc(c.name)+' Logo" loading="eager" onerror="this.parentNode.classList.add(\'logo-missing\');this.remove()">':'<small class="logo-not-found" aria-label="Logo 待补"></small>';
    return '<span class="ci-company-logo '+(size==='large'?'is-large':'')+' '+(file?'has-image':'is-monogram')+'">'+mark+'</span>';
  }

function ledger(){
  var cats=[
    ['all','全部动态'],
    ['operation','经营动态'],
    ['investment','项目与投资'],
    ['technology','产品与技术'],
    ['demand','需求与市场'],
    ['supply_chain','供应链与合作'],
    ['finance','财务数据'],
    ['other','其他']
  ];
  var filters=getFilters();
  var lopalEntities=new Set(['常州锂源','龙蟠时代','法恩莱特','山东美多','三金锂电','可兰素','润滑油','迪克化学','铂源催化']);
  // Exclude non-customer industry competitors/peers from the customer directory.
  // These records are tagged as upstream/observation candidates and overlap directly
  // with Longpan's battery-material, lithium-resource, or recycling businesses.
  var nonCustomerCompetitors=new Set(['POSCO（浦项）','五矿','厦钨','巴莫','瑞翔','邦普']);
  function isLopalEntity(c){return lopalEntities.has(c.name)||/龙蟠科技|龙蟠控股|Lopal Technology/i.test([c.name].concat(c.aliases||[]).join(' '))||(state.data.divisions||[]).some(function(d){return d.name===c.name})}
  function isNonCustomerCompetitor(c){return nonCustomerCompetitors.has(c.name)&&c.nature!=='真实客户'}
  var companies=allMatching().filter(function(c){return !isLopalEntity(c)&&!isNonCustomerCompetitor(c)});
  var companyIds=new Set(companies.map(function(c){return c.id}));
  var allEvents=eventList('published').filter(function(e){return(e.companyIds||[]).some(function(id){return companyIds.has(id)})});
  var projects=projectList().filter(function(p){return companyIds.has(p.companyId)});
  var demands=(state.data.demand||[]).filter(function(x){return companyIds.has(x.companyId)&&within(x.periodEnd||x.periodStart,filters)});
  var observations=(state.data.observations||[]).filter(function(x){return companyIds.has(x.companyId)&&within(x.periodEnd||x.periodStart,filters)});
  function normalizeSearchText(value){var text=String(value==null?'':value);if(text.normalize)text=text.normalize('NFKC');return text.toLowerCase().replace(/\s+/g,' ').trim()}
  function matchesCompany(c){
    var q=normalizeSearchText(state.ledgerSearch);if(!q)return true;
    var searchable=[c.name,c.industry,c.nature,c.status].concat(c.aliases||[],c.products||[],c.regions||[]).map(normalizeSearchText).join(' ');
    return searchable.indexOf(q)>-1;
  }
  function financialMetric(x){return /营业收入|收入|净利润|利润|现金流|资产|负债|融资|债券|财务/.test(x.metricCode||'')}
  function recordsFor(c){
    var ev=allEvents.filter(function(e){return(e.companyIds||[]).includes(c.id)});
    var pr=projects.filter(function(x){return x.companyId===c.id});
    var dm=demands.filter(function(x){return x.companyId===c.id});
    var ob=observations.filter(function(x){return x.companyId===c.id});
    var opObs=ob.filter(function(x){return !financialMetric(x)});
    var finObs=ob.filter(financialMetric);
    return {events:ev,projects:pr,demand:dm,observations:ob,operationObs:opObs,financeObs:finObs,total:ev.length+pr.length+dm.length+ob.length};
  }
  var dataById={};companies.forEach(function(c){dataById[c.id]=recordsFor(c)});
  var candidates=companies.filter(matchesCompany).map(function(c){return {key:c.id,company:c,records:dataById[c.id]}}).filter(function(x){return state.ledgerScope==='all'||x.records.total>0});
  var roleOrder=['电池产业链','整车厂','储能集成商','其他产业伙伴'];
  var independentEvBrands=new Set(['极氪','蔚来','理想','小鹏','零跑','赛力斯','问界','小米','特斯拉']);
  function customerRole(c){var industry=c.industry||'',products=(c.products||[]).join('、');if(/储能系统/.test(products))return'储能集成商';if(/汽车零部件|汽车后市场/.test(industry))return'其他产业伙伴';if(/汽车|商用车/.test(industry)||/汽车整车|重卡|客车|商用车/.test(products)||(/新能源汽车/.test(products)&&!(/电池/.test(industry))))return'整车厂';if(/电池|正极材料|负极材料|电解液|电池回收|锂资源|锂盐|隔膜|铜箔|铝箔|电池设备/.test(industry)||/动力电池|储能电池|消费电池|固态电池|小动力电池|电池组装|电池包|正极|负极|电解液|隔膜|锂盐|电池设备/.test(products))return'电池产业链';return'其他产业伙伴'}
  function customerSegment(c){var role=customerRole(c),ind=c.industry||'',p=(c.products||[]).join('、'),txt=(c.name+' '+ind+' '+p);
    if(role==='整车厂'){
      if(['上汽','一汽','东风','江淮'].indexOf(c.name)>-1)return'整车集团 · 乘用/商用并营';
      if(/商用车|重卡|客车|卡车/.test(ind+' '+p))return /客车/.test(ind+' '+p)?'商用车厂 · 客车':'商用车厂 · 重卡/商用车';
      if(independentEvBrands.has(c.name))return'新能源品牌 · 单独列示';
      return'乘用车厂';
    }
    if(role==='电池产业链'){
      if(/正极材料/.test(ind+' '+p))return /磷酸铁锂|铁锂|LFP/i.test(txt)?'正极材料 · 磷酸铁锂':/三元|前驱体|NCMA|高镍/.test(txt)?'正极材料 · 三元/前驱体':'正极材料 · 其他体系';
      if(/负极材料/.test(ind))return'负极材料';
      if(/负极材料/.test(p)&&!/正极材料/.test(ind))return'负极材料';
      if(/电解液/.test(ind))return /六氟磷酸锂|LiPF|LiFSI|添加剂/.test(txt)?'电解液 · 锂盐/添加剂':'电解液';
      if(/锂资源|锂盐/.test(ind))return'锂资源 · 矿产/锂盐';
      if(/电解液/.test(p))return /六氟磷酸锂|LiPF|LiFSI|添加剂/.test(txt)?'电解液 · 锂盐/添加剂':'电解液';
      if(/电池回收/.test(ind+' '+p))return'回收 · 再生材料';
      if(/隔膜/.test(ind+' '+p))return'电池隔膜';
      if(/铜箔|铝箔|集流体/.test(ind+' '+p))return'集流体 · 铜箔/铝箔';
      if(/电池设备/.test(ind+' '+p))return'电池设备';
      if(/固态/.test(txt))return'新型电池 · 固态';
      if(/电池组装|电池包|动力总成|PACK/i.test(p))return'电池系统 · PACK/组装';
      var power=/动力电池/.test(p),storage=/储能电池/.test(p),consumer=/消费电池|小动力电池|工业电池|铅酸电池/.test(p);
      if(power&&storage)return'电芯制造 · 动力/储能';
      if(power)return'电芯制造 · 动力电池';
      if(storage)return'电芯制造 · 储能电池';
      if(consumer)return'电芯制造 · 消费/小动力';
      return'电池制造 · 产品线待细分';
    }
    if(role==='储能集成商')return /储能系统/.test(p)?'储能系统 · 集成与方案':'储能系统 · 设备与项目';
    var other={'汽车零部件':'汽车零部件','氢能':'氢能 · 燃料电池/膜电极','动力':'动力系统 · 柴油/氢能','石化':'油品与石化','汽车后市场':'汽车后市场','锂资源':'锂资源与矿产','经销商':'经销与渠道','工程机械':'工程机械','轨道交通':'轨道交通装备','能源装备':'能源装备','温控':'热管理与温控','科技':'算力与科技','半导体':'半导体/AI芯片'};
    return other[ind]||ind||'其他产业';
  }
  // 吉利的公开动态中，极氪作为独立品牌被单独提及；仅将明确提及极氪的记录归到品牌条目。
  var geely=companies.find(function(c){return c.name==='吉利'}),geelyRecords=geely&&dataById[geely.id];
  if(geelyRecords){var brandMatch=function(x){return /极氪|Zeekr/i.test([x.title,x.factualSummary,x.impactHypothesis,x.note].join(' '))};var zeekrEvents=geelyRecords.events.filter(brandMatch),zeekrProjects=geelyRecords.projects.filter(brandMatch),zeekrDemand=geelyRecords.demand.filter(brandMatch),zeekrObs=geelyRecords.observations.filter(brandMatch);if(zeekrEvents.length||zeekrProjects.length||zeekrDemand.length||zeekrObs.length){var zeekr={id:'brand-zeekr-geely',name:'极氪',industry:'汽车',products:['新能源汽车'],regions:geely.regions||[],aliases:['Zeekr','吉利旗下新能源品牌'],nature:'吉利旗下新能源品牌',parentName:'吉利',divisions:geely.divisions||[]},brandRecords={events:zeekrEvents,projects:zeekrProjects,demand:zeekrDemand,observations:zeekrObs,operationObs:zeekrObs.filter(function(o){return !financialMetric(o)}),financeObs:zeekrObs.filter(financialMetric),total:zeekrEvents.length+zeekrProjects.length+zeekrDemand.length+zeekrObs.length};if(matchesCompany(zeekr)&&(state.ledgerScope==='all'||brandRecords.total>0))candidates.push({key:'brand-zeekr-geely',company:zeekr,records:brandRecords})}}
  function latestDate(x){
    var dates=x.records.events.map(function(e){return published(e)}).concat(x.records.projects.map(function(p){return p.statusAsOf}),x.records.demand.map(function(d){return d.periodEnd}),x.records.observations.map(function(o){return o.periodEnd})).filter(Boolean).sort();
    return dates.length?dates[dates.length-1]:'';
  }
  candidates.sort(function(a,b){var ar=roleOrder.indexOf(customerRole(a.company)),br=roleOrder.indexOf(customerRole(b.company));if(ar!==br)return ar-br;var as=customerSegment(a.company),bs=customerSegment(b.company);if(as!==bs)return as.localeCompare(bs,'zh-CN');var ad=latestDate(a),bd=latestDate(b);if(ad!==bd)return bd.localeCompare(ad);if(a.records.total!==b.records.total)return b.records.total-a.records.total;return a.company.name.localeCompare(b.company.name,'zh-CN')});
  var segmentCounts={};candidates.forEach(function(x){var k=customerRole(x.company)+'|'+customerSegment(x.company);segmentCounts[k]=(segmentCounts[k]||0)+1});
  var roleCounts={};roleOrder.forEach(function(role){roleCounts[role]=candidates.filter(function(x){return customerRole(x.company)===role}).length});
  var roleCandidates=state.ledgerRole==='all'?candidates:candidates.filter(function(x){return customerRole(x.company)===state.ledgerRole});
  var segmentOptions=Array.from(new Set(roleCandidates.map(function(x){return customerSegment(x.company)})));
  segmentOptions.sort(function(a,b){return a.localeCompare(b,'zh-CN')});
  if(segmentOptions.indexOf(state.ledgerSegment)<0)state.ledgerSegment='all';
  var roleFiltered=state.ledgerSegment==='all'?roleCandidates:roleCandidates.filter(function(x){return customerSegment(x.company)===state.ledgerSegment});
  var hasZeekr=candidates.some(function(x){return x.key==='brand-zeekr-geely'});
  var availableCount=companies.filter(function(c){return dataById[c.id].total>0&&matchesCompany(c)}).length+(hasZeekr?1:0);
  var allCount=companies.filter(matchesCompany).length+(hasZeekr?1:0);
  var perRolePage=Math.max(6,Math.ceil(state.ledgerPageSize/roleOrder.length));
  var displayed=state.ledgerRole==='all'?roleOrder.reduce(function(list,role){return list.concat(roleFiltered.filter(function(x){return customerRole(x.company)===role}).slice(0,perRolePage))},[]):roleFiltered.slice(0,state.ledgerPageSize);
  var CAT={operation:'经营与产能',investment:'项目与投资',technology:'产品与技术',supply_chain:'供应链与合作',risk:'需求与市场',finance:'财务与资本',other:'其他动态'};
  // 类目优先级：经营/项目/技术/供应链 优先于 财务(回顾/业绩)与其他，用于"同日多条事件"时决定哪条做头条/靠前
  var SPOT_CAT_RANK={operation:0,investment:0,supply_chain:1,technology:1,risk:2,finance:2,other:3};
  function spotRecentOf(r){
    // 返回该客户按"披露日倒序 + 类目优先级"排序的事件；同披露日多条按类目优先排
    if(!r||!r.events||!r.events.length)return[];
    return r.events.slice().sort(function(a,b){
      var da=String(published(a)||''),db=String(published(b)||'');
      if(da!==db)return db.localeCompare(da);
      var ra=(SPOT_CAT_RANK[a.category]!=null?SPOT_CAT_RANK[a.category]:9),rb=(SPOT_CAT_RANK[b.category]!=null?SPOT_CAT_RANK[b.category]:9);
      if(ra!==rb)return ra-rb;
      return String(b.eventDate||'').localeCompare(String(a.eventDate||''));
    });
  }
  function spotTopList(r,limit){
    // 取"最新披露日"这一批(递减类目优先)，最多 limit 条；同日多条并列=头条+并列
    var s=spotRecentOf(r);if(!s.length)return[];
    var top=published(s[0])||'';var same=s.filter(function(e){return String(published(e)||'')===top});
    return same.slice(0,limit||3);
  }
  var friendlyStatus=projectStatus;
  function fmtValue(v,u){if(v==null||v==='')return'未披露';var n=Number(v);return (isNaN(n)?String(v):n.toLocaleString('zh-CN',{maximumFractionDigits:2}))+(u?' '+u:'')}
  function countFor(r,key){
    if(key==='all')return r.total;
    if(key==='operation')return r.events.filter(function(e){return e.category==='operation'}).length+r.operationObs.length;
    if(key==='investment')return r.events.filter(function(e){return e.category==='investment'}).length+r.projects.length;
    if(key==='technology')return r.events.filter(function(e){return e.category==='technology'}).length;
    if(key==='demand')return r.events.filter(function(e){return e.category==='risk'}).length+r.demand.length;
    if(key==='supply_chain')return r.events.filter(function(e){return e.category==='supply_chain'}).length;
    if(key==='finance')return r.events.filter(function(e){return e.category==='finance'}).length+r.financeObs.length;
    return r.events.filter(function(e){return !['operation','investment','technology','risk','supply_chain','finance'].includes(e.category)}).length;
  }
  function eventMarkup(e){
    var cat=CAT[e.category]||'其他动态',axes='';
    if(e.demandDirection)axes+='<span class="mc-axis">需求 · '+esc(e.demandDirection)+'</span>';
    if(e.realizationStage)axes+='<span class="mc-axis">兑现 · '+esc(e.realizationStage)+'</span>';
    if(e.longpanRelation)axes+='<span class="mc-axis mc-rel">关联 · '+esc(e.longpanRelation)+'</span>';
    var priority=e.alertPriority?'<span class="mc-ap mc-ap-'+esc(e.alertPriority)+'">'+esc(e.alertPriority)+'</span>':'';
    return '<article class="customer-info-card customer-event-card"><div class="customer-info-meta"><span class="customer-topic topic-'+esc(e.category||'other')+'">'+esc(cat)+'</span>'+priority+'<time>披露 '+esc(date(published(e)))+'</time></div><h4><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h4><p>'+esc(e.factualSummary||'摘要暂未收录')+'</p>'+(axes?'<div class="mc-axes">'+axes+'</div>':'')+'<details class="customer-source-details"><summary>查看来源与分析</summary>'+sources(e.sourceIds)+(e.impactHypothesis?'<div class="customer-interpretation"><b>分析判断</b>'+esc(e.impactHypothesis)+'</div>':'')+(e.counterEvidence?'<p class="customer-counter"><b>补充说明</b>'+esc(e.counterEvidence)+'</p>':'')+'</details></article>';
  }
  function projectMarkup(p){
    var st=friendlyStatus[p.status]||p.status||'阶段待披露';
    return '<article class="customer-info-card customer-project-card"><div class="customer-info-meta"><span class="customer-topic topic-investment">项目进展</span><time>状态截至 '+esc(date(p.statusAsOf))+'</time></div><h4>'+esc(p.projectName||'项目名称待披露')+'</h4><div class="customer-project-status"><b>'+esc(p.phase||st)+'</b><span>'+esc(st)+'</span></div><div class="customer-project-facts">'+(p.productType?'<span>产品：'+esc(p.productType)+'</span>':'')+(p.capacityValue!=null?'<span>规划规模：'+esc(fmtValue(p.capacityValue,p.capacityUnit))+'</span>':'')+(p.region?'<span>地点：'+esc(p.region)+'</span>':'')+'</div>'+(p.note?'<p>'+esc(p.note)+'</p>':'')+'<details class="customer-source-details"><summary>查看项目来源</summary>'+sources(p.sourceIds)+'</details></article>';
  }
  function demandMarkup(d){
    return '<article class="customer-info-card customer-demand-card"><div class="customer-info-meta"><span class="customer-topic topic-risk">'+esc(d.category||'需求信号')+'</span><time>'+esc(date(d.periodStart))+' — '+esc(date(d.periodEnd))+'</time></div><h4>'+esc(d.valueLabel||fmtValue(d.value,d.unit))+'</h4>'+(d.note?'<p>'+esc(d.note)+'</p>':'')+'<div class="mc-axes">'+mdAxisBadges(d)+'</div><details class="customer-source-details"><summary>查看需求依据</summary>'+sources(d.sourceIds)+'</details></article>';
  }
  function metricMarkup(metricList,cls){
    var byMetric={};metricList.forEach(function(o){var k=o.metricCode||'经营指标';(byMetric[k]=byMetric[k]||[]).push(o)});
    return Object.keys(byMetric).map(function(name){var rows=byMetric[name].sort(function(a,b){return String(a.periodEnd||'').localeCompare(String(b.periodEnd||''))});
      return '<article class="customer-info-card customer-metric-card '+(cls||'')+'"><div class="customer-info-meta"><span class="customer-topic topic-metric">'+(cls==='is-finance'?'财务指标':'经营指标')+'</span><span>'+rows.length+' 期</span></div><h4>'+esc(name)+'</h4><div class="customer-metric-points">'+rows.map(function(o){return '<div><small>'+esc((o.periodEnd||o.periodStart||'').slice(0,4)||'期间未注明')+'</small><b>'+esc(fmtValue(o.value,o.unit))+'</b></div>'}).join('')+'</div>'+ (rows[rows.length-1].reportScope?'<p class="customer-metric-scope">'+esc(rows[rows.length-1].reportScope)+'</p>':'')+'<details class="customer-source-details"><summary>查看指标来源</summary>'+sources(rows[rows.length-1].sourceIds)+'</details></article>';
    }).join('');
  }
  function section(title,items,kind){
    if(!items)return'';
    return '<section class="customer-info-section"><div class="customer-info-section-head"><h4>'+esc(title)+'</h4><span>'+items.length+' 条</span></div><div class="customer-info-grid">'+items.map(function(x){return kind==='event'?eventMarkup(x):kind==='project'?projectMarkup(x):kind==='demand'?demandMarkup(x):x}).join('')+'</div></section>';
  }
  function metricGroupCount(metricList){return new Set(metricList.map(function(o){return o.metricCode||'经营指标'})).size}
  function categoryContent(c,r,key){
    var ev=[],pr=[],dm=[],obs=[];
    if(key==='all'){ev=r.events.slice();pr=r.projects.slice();dm=r.demand.slice();obs=r.observations.slice();var newest=ev.slice().sort(function(a,b){return String(published(b)||'').localeCompare(String(published(a)||''))})[0];if(newest)ev=ev.filter(function(e){return e.id!==newest.id})}
    else if(key==='operation'){ev=r.events.filter(function(e){return e.category==='operation'});obs=r.operationObs}
    else if(key==='investment'){ev=r.events.filter(function(e){return e.category==='investment'});pr=r.projects}
    else if(key==='technology')ev=r.events.filter(function(e){return e.category==='technology'})
    else if(key==='demand'){ev=r.events.filter(function(e){return e.category==='risk'});dm=r.demand}
    else if(key==='supply_chain')ev=r.events.filter(function(e){return e.category==='supply_chain'})
    else if(key==='finance'){ev=r.events.filter(function(e){return e.category==='finance'});obs=r.financeObs}
    else ev=r.events.filter(function(e){return !['operation','investment','technology','risk','supply_chain','finance'].includes(e.category)});
    var out='';
    if(key==='all'){
      var order=['operation','investment','technology','supply_chain','risk','finance','other'];
      order.forEach(function(cat){var subset=ev.filter(function(e){return e.category===cat||(!CAT[e.category]&&cat==='other')});if(subset.length)out+=section(CAT[cat]||'其他动态',subset,'event')});
      if(pr.length)out+=section('项目进展',pr,'project');
      if(dm.length)out+=section('需求信号',dm,'demand');
      if(r.operationObs.length)out+='<section class="customer-info-section"><div class="customer-info-section-head"><h4>经营与行业指标</h4><span>'+metricGroupCount(r.operationObs)+' 项指标</span></div><div class="customer-info-grid">'+metricMarkup(r.operationObs,'')+'</div></section>';
      if(r.financeObs.length)out+='<section class="customer-info-section"><div class="customer-info-section-head"><h4>财务指标</h4><span>'+metricGroupCount(r.financeObs)+' 项指标</span></div><div class="customer-info-grid">'+metricMarkup(r.financeObs,'is-finance')+'</div></section>';
    }else{
      if(ev.length)out+=section(CAT[ev[0].category]||'相关动态',ev,'event');
      if(pr.length)out+=section('项目进展',pr,'project');
      if(dm.length)out+=section('需求信号',dm,'demand');
      if(obs.length)out+='<section class="customer-info-section"><div class="customer-info-section-head"><h4>'+(key==='finance'?'财务指标':'经营指标')+'</h4><span>'+obs.length+' 条指标</span></div><div class="customer-info-grid">'+metricMarkup(obs,key==='finance'?'is-finance':'')+'</div></section>';
    }
    return out||'<div class="customer-category-empty"><span>⌁</span><b>当前底表暂无该类资料</b><small>这里不会用演示内容补位；后续接入真实来源后会显示在此处。</small></div>';
  }
  function companyLogo(c,size){
    var files={'宁德时代':'catl.png','CATL':'catl.png','Stellantis-CATL':'catl.png','比亚迪':'byd.png','BYD':'byd.png','比亚迪电池':'byd.png','弗迪电池':'byd.png','亿纬锂能':'eve.png','瑞浦兰钧':'rept.jpg','蜂巢能源':'svolt.jpg','欣旺达':'sunwoda.png','国轩高科':'gotion.jpg','常州锂源':'assets/czly_logo.png','山东美多':'assets/sdmd_logo.png','龙蟠时代':'assets/lopal-logo.png','戴姆勒':'mercedes_star.svg','华为':'huawei.svg','英伟达':'nvidia.svg','广汽丰田':'gac_toyota.png','上汽通用五菱':'sgmw.png','远程汽车':'farizon_logo.jpg','五菱':'wuling.svg','采埃孚':'zf.svg','长城汽车':'gwm.svg','长城':'gwm.svg','福特':'ford.svg','阳光电源':'sungrow.svg','壳牌':'shell.svg','问界':'aito.svg','中创新航':'calb.png','博世':'bosch.svg','大众':'volkswagen_mark.svg','东方电气':'dongfang.svg','福田':'foton.svg','吉利':'geely.svg','极氪':'zeekr.png','零跑':'leapmotor.svg','奇瑞':'chery.svg','赛力斯':'seres.svg','特斯拉':'tesla.svg','小米':'xiaomi.svg','小鹏':'xpeng.svg','宇通':'yutong.jpg','长安':'changan.svg','中国重汽':'sinotruk.png','字节跳动':'bytedance.svg','LG新能源':'lg_energy.svg','宝马':'bmw.svg','楚能新能源':'cornex.jpg','三星SDI':'samsung_sdi.svg','丰田':'toyota.svg','一汽丰田':'toyota.svg','蔚来':'nio.svg','理想':'li_auto.svg','天合储能':'trina_storage.png','贝特瑞':'btr.png','晶科储能':'jinko.png','上汽':'saic.svg','东风':'dongfeng.png','东风商用车':'dongfeng.png','江淮':'jac.png','徐工':'xcmg.svg','三一':'sany.svg','潍柴':'weichai.svg','赣锋锂电':'ganfeng.jpg','多氟多':'dfd.png','LGC':'lg_chem.svg','POSCO（浦项）':'posco.jpg','PowerCo':'powerco.webp','ACC':'acc.png','ABF':'abf.png','雷克萨斯':'lexus.jpg','途虎':'tuhu.png','陕汽重卡':'shacman.png','中石化':'sinopec.jpg','中石油':'petrochina.webp','中联重科':'zoomlion.jpg','中车':'crrc.png','双登股份':'shuangdeng.jpg','一汽':'faw.png','一汽解放':'faw_jiefang.png','广汽':'gac.webp','三一红象':'sany.svg','奇瑞得壹':'chery.svg','吉曜通行':'geely.svg','邦普':'brunp.svg','锂白（蜂巢）':'svolt.jpg','广汽因湃':'gac.webp','海辰储能':'hithium.png','当升科技':'easpring.png','珠海冠宇':'cosmx.png','星恒电源':'phylion.png','FAAM':'faam.png','SK On':'skon.jpg','Verkor':'verkor.jpg','万向一二三':'a123.svg','昆宇电源':'cospowers.png','NextStar':'nextstar.png','UC':'ultium.jpg','Fixx Energy':'fixx_energy.png','寒武纪':'cambricon_official.svg','申菱环境':'shenling.svg','鹏辉能源':'greatpower.png','正力新能':'zenergy.png','唐锋':'tangfeng.png','云韬':'yuntao_alt.png','厦钨':'xtc.png','五矿':'minmetals_newenergy.png','海四达电源':'highstar.png','远景动力':'aesc.jpg','盛虹动能':'shenghong.png','尚水':'shangshui.png','英维克':'envicool.png','捷氢科技':'shpt_favicon.png','鸿基创能':'sinohykey.svg','重塑':'refire.jpg','法恩莱特':'finelyte.jpg','未势能源':'ftxt_dark.png','氢航':'hydrogencraft.png','锋源':'fenergy.png','清陶':'qingtao.png','清能股份':'qingneng2.jpg','湖南德赛电池':'desaybattery.png','三金锂电':'assets/lopal-logo.png','集瑞':'uniontruck_logo.png','广州现代':'hyundai.svg','巨湾':'gbtrnd_official_1.png','巴莫':'bamo_registered.jpg','瑞翔':'reshine_logo_crop.jpg','中汽新能':'faw.png','国氢':'spic_logo.png','成都轻绿':'hydrogreen_official_logo.png','华鼎国联':'huading_zhaopin.png','理工氢电':'wuthypower_logo.png','盛世盈创':'shengyingchuang_1.jpg','氢澜':'hywave_official_derived.jpg','氢璞':'nowogen_official.jpg'};
    var file=files[c.name]||'';if(file&& !/\.svg$/i.test(file)){file='fitted/'+(file.indexOf('assets/')===0?'root_':'')+file.split('/').pop().replace(/\.[^.]+$/,'.png')}var src=file?(file.indexOf('assets/')===0?file:'customer_intelligence/data/client_logos/'+file):'';
    var mark=file?'<img src="'+src+'" alt="'+esc(c.name)+' Logo" loading="eager" onerror="this.parentNode.classList.add(\'logo-missing\');this.remove()">':'<small class="logo-not-found" aria-label="Logo 待补"></small>';
    return '<span class="ci-company-logo '+(size==='large'?'is-large':'')+' '+(file?'has-image':'is-monogram')+'">'+mark+'</span>';
  }
  var selected=roleFiltered.find(function(x){return x.key===state.ledgerExpandedCustomer})||roleFiltered[0]||null;
  if(selected)state.ledgerExpandedCustomer=selected.key;
  function customerRow(item){var c=item.company,r=item.records,last=spotRecentOf(r)[0],seg=customerSegment(c);return '<button type="button" class="customer-index-row '+(selected&&selected.key===item.key?'is-selected':'')+'" data-ledger-customer="'+esc(item.key)+'" aria-current="'+(selected&&selected.key===item.key?'true':'false')+'">'+companyLogo(c,'small')+'<span class="customer-index-copy"><b>'+esc(c.name)+(c.parentName?'<i class="customer-parent-label">'+esc(c.parentName)+' 旗下</i>':'')+'</b><small>'+esc(seg)+' · '+(r.total?r.total+' 条资料':'档案')+'</small><em>'+(last?esc(date(published(last)))+' · '+esc(last.title):'暂未收录公开动态')+'</em></span><i class="customer-index-arrow">›</i></button>'}
  var directory=roleOrder.filter(function(role){return state.ledgerRole==='all'||state.ledgerRole===role}).map(function(role){var roleItems=displayed.filter(function(item){return customerRole(item.company)===role}),groupTotal=roleCounts[role]||0;if(!roleItems.length)return'';var inner=Array.from(new Set(roleItems.map(function(x){return customerSegment(x.company)}))).sort(function(a,b){return a.localeCompare(b,'zh-CN')}).map(function(seg){var subset=roleItems.filter(function(x){return customerSegment(x.company)===seg}),total=segmentCounts[role+'|'+seg]||subset.length;return '<section class="customer-index-subgroup"><header><b>'+esc(seg)+'</b><span>'+total+' 家</span></header>'+subset.map(customerRow).join('')+'</section>'}).join('');return '<section class="customer-index-group"><header><b>'+role+'</b><span>'+groupTotal+' 家</span></header>'+inner+'</section>'}).join('');
  var c=selected&&selected.company,r=selected&&selected.records,divisions=c?(c.divisions||[]).map(function(id){var x=state.data.divisions.find(function(d){return d.id===id});return x&&x.name}).filter(Boolean):[];
  var tabsHtml=r?cats.map(function(x){return '<button type="button" class="customer-detail-tab '+(state.ledgerDetailTab===x[0]?'on':'')+'" data-ledger-tab="'+x[0]+'">'+esc(x[1])+'<span>'+countFor(r,x[0])+'</span></button>'}).join(''):'';
  var profile=c?'<details class="customer-profile-details"><summary><span>企业资料</span><small>'+esc((c.products||[]).slice(0,2).join('、')||c.industry||'产品与区域信息')+(c.aliases&&c.aliases.length?' · '+c.aliases.length+' 个别名':'')+'</small></summary><div class="customer-profile-columns"><div><small>主要产品</small><div class="customer-chip-row">'+((c.products||[]).map(function(x){return '<span>'+esc(x)+'</span>'}).join('')||'<span>暂未收录</span>')+'</div></div><div><small>覆盖区域</small><div class="customer-chip-row">'+((c.regions||[]).map(function(x){return '<span>'+esc(x)+'</span>'}).join('')||'<span>暂未收录</span>')+'</div></div><div><small>业务关联</small><div class="customer-chip-row">'+(divisions.map(function(x){return '<span>'+esc(x)+'</span>'}).join('')||'<span>暂未关联</span>')+'</div></div>'+(c.aliases&&c.aliases.length?'<div><small>企业名称与别名</small><div class="customer-chip-row">'+c.aliases.map(function(x){return '<span>'+esc(x)+'</span>'}).join('')+'</div></div>':'')+'</div></details>':'';
  var spotList=r?spotTopList(r,4):[],recent=spotList[0]||null;
  var spotlight=state.ledgerDetailTab!=='all'?'':recent?('<section class="customer-spotlight"><div class="customer-spotlight-label"><b>最近公开动态</b><span>'+esc(CAT[recent.category]||'其他动态')+' · '+esc(date(published(recent)))+'</span></div><h3><button class="link" data-event="'+esc(recent.id)+'">'+esc(recent.title)+'</button></h3><p>'+esc(recent.factualSummary||'摘要暂未收录')+'</p></section>'+(spotList.length>1?'<section class="customer-spotlight-more"><b>同日更多动态</b>'+spotList.slice(1).map(function(e){return '<button class="link" data-event="'+esc(e.id)+'">'+esc(date(published(e)))+' · '+(CAT[e.category]||'其他')+' · '+esc((e.title||'').slice(0,40))+'</button>'}).join('')+'</section>':'')):'<section class="customer-spotlight is-empty"><b>最近公开动态</b><p>目前没有收录公开动态，可在下方分类中查看项目、需求或经营数据。</p></section>';
  var detail=r?'<section class="customer-briefing"><header class="customer-dossier-head">'+companyLogo(c,'large')+'<div class="customer-dossier-title"><span class="customer-kicker">客户情报档案</span><h2>'+esc(c.name)+'</h2><p>'+esc(customerSegment(c))+(c.parentName?' <i>·</i> '+esc(c.parentName)+' 旗下品牌':'')+' <i>·</i> '+esc(c.industry||'行业未标注')+' <i>·</i> '+esc(c.nature||'关系类型未标注')+'</p></div></header>'+profile+spotlight+'<nav class="customer-detail-tabs" role="tablist">'+tabsHtml+'</nav><div class="customer-detail-content">'+categoryContent(c,r,state.ledgerDetailTab)+'</div></section>':'<section class="customer-briefing customer-empty-dossier"><span>客户档案</span><h2>没有找到匹配的客户</h2><p>试试客户简称、别名或产品名称，也可以切换到“全部客户”。</p></section>';
  var scopeTabs='<button type="button" class="customer-scope-tab '+(state.ledgerScope==='active'?'on':'')+'" data-ledger-scope="active">有情报 <b>'+availableCount+'</b></button><button type="button" class="customer-scope-tab '+(state.ledgerScope==='all'?'on':'')+'" data-ledger-scope="all">全部客户 <b>'+allCount+'</b></button>';
  var roleTabs='<button type="button" class="customer-role-tab '+(state.ledgerRole==='all'?'on':'')+'" data-ledger-role="all">全部类型 <b>'+candidates.length+'</b></button>'+roleOrder.map(function(role){return '<button type="button" class="customer-role-tab '+(state.ledgerRole===role?'on':'')+'" data-ledger-role="'+role+'">'+role+' <b>'+roleCounts[role]+'</b></button>'}).join('');
  var segmentTabs=state.ledgerRole==='all'?'':'<div class="customer-segment-tabs" role="group" aria-label="产业细分"><span>细分环节</span><button type="button" class="customer-segment-tab '+(state.ledgerSegment==='all'?'on':'')+'" data-ledger-segment="all">全部 <b>'+roleCandidates.length+'</b></button>'+segmentOptions.map(function(seg){var count=segmentCounts[state.ledgerRole+'|'+seg]||0;return '<button type="button" class="customer-segment-tab '+(state.ledgerSegment===seg?'on':'')+'" data-ledger-segment="'+esc(seg)+'">'+esc(seg)+' <b>'+count+'</b></button>'}).join('')+'</div>';
  app.innerHTML='<div class="customer-explorer"><label class="customer-search"><span>⌕</span><input id="ledger-customer-search" type="search" placeholder="搜索客户、别名或产品" value="'+esc(state.ledgerSearch||'')+'"></label><div class="customer-scope-tabs">'+scopeTabs+'</div><div class="customer-role-tabs" role="group" aria-label="客户类型">'+roleTabs+'</div>'+segmentTabs+'<div class="customer-explorer-hint">细分到主营环节与产品类型；新能源品牌独立列示</div></div><div class="customer-research-layout"><aside class="customer-directory"><header><b>客户索引</b><span>'+roleFiltered.length+' 家</span></header><div class="customer-index-list">'+(directory||'<div class="customer-list-empty"><b>没有匹配客户</b></div>')+'</div>'+(roleFiltered.length>displayed.length?'<footer><span>已显示 '+displayed.length+' / '+roleFiltered.length+'</span><button type="button" id="customer-load-more">载入更多客户 ↓</button></footer>':'<footer><span>共 '+roleFiltered.length+' 家客户</span></footer>')+'</aside>'+detail+'</div>';
  var textNodes=Array.prototype.slice.call(app.querySelectorAll('*')).filter(function(el){return Array.prototype.some.call(el.childNodes,function(n){return n.nodeType===3&&n.nodeValue.trim()})||el.matches('input')});
  var originalSizes=textNodes.map(function(el){return parseFloat(window.getComputedStyle(el).fontSize)||12});
  textNodes.forEach(function(el,i){el.style.fontSize=(originalSizes[i]+2)+'px'});
  var search=$('ledger-customer-search'),searchTimer=null;
  if(search){
    function applyCustomerSearch(){if(!search.isConnected)return;var pos=search.selectionStart;state.ledgerSearch=search.value;state.ledgerPageSize=24;ledger();var next=$('ledger-customer-search');if(next){next.focus();next.setSelectionRange(pos,pos)}}
    function scheduleCustomerSearch(){if(searchTimer)window.clearTimeout(searchTimer);searchTimer=window.setTimeout(applyCustomerSearch,140)}
    search.addEventListener('compositionstart',function(){this._ledgerComposing=true;if(searchTimer)window.clearTimeout(searchTimer)});
    search.addEventListener('compositionend',function(){this._ledgerComposing=false;scheduleCustomerSearch()});
    search.addEventListener('input',function(event){if(this._ledgerComposing||event.isComposing)return;scheduleCustomerSearch()});
    search.addEventListener('keydown',function(event){if(event.key==='Enter'&&!this._ledgerComposing){if(searchTimer)window.clearTimeout(searchTimer);applyCustomerSearch()}});
  }
  app.querySelectorAll('[data-ledger-scope]').forEach(function(b){b.addEventListener('click',function(){state.ledgerScope=this.dataset.ledgerScope;state.ledgerPageSize=24;state.ledgerExpandedCustomer='';ledger()})});
  app.querySelectorAll('[data-ledger-role]').forEach(function(b){b.addEventListener('click',function(){state.ledgerRole=this.dataset.ledgerRole;state.ledgerSegment='all';state.ledgerPageSize=24;state.ledgerExpandedCustomer='';ledger()})});
  app.querySelectorAll('[data-ledger-segment]').forEach(function(b){b.addEventListener('click',function(){state.ledgerSegment=this.dataset.ledgerSegment;state.ledgerPageSize=24;state.ledgerExpandedCustomer='';ledger()})});
  app.querySelectorAll('[data-ledger-customer]').forEach(function(b){b.addEventListener('click',function(){state.ledgerExpandedCustomer=this.dataset.ledgerCustomer;state.ledgerDetailTab='all';ledger()})});
  app.querySelectorAll('[data-ledger-tab]').forEach(function(b){b.addEventListener('click',function(){state.ledgerDetailTab=this.dataset.ledgerTab;ledger()})});
  var more=$('customer-load-more');if(more)more.addEventListener('click',function(){state.ledgerPageSize+=24;ledger()});
}
function customerList(){var cs=allMatching().slice().sort(function(a,b){return a.name.localeCompare(b.name,'zh-CN')});function mdAgg(c){var evs=state.data.events.filter(function(e){return(e.companyIds||[]).includes(c.id)});if(!evs.length)return'<span class="mdax md-pend">无事件</span>';var ap=evs.map(function(e){return e.alertPriority}).filter(Boolean);var top=ap.indexOf('P0')>-1?'P0':ap.indexOf('P1')>-1?'P1':ap.length?'P2':'';var dirs=evs.map(function(e){return e.demandDirection}).filter(Boolean);var d=dirs.length?Array.from(new Set(dirs)).slice(0,2).map(function(x){return mdAxis('A','需求',x)}).join(''):'<span class="mdax md-pend">需求待核</span>';var a=top?'<span class="mdax md-ap md-ap-'+top+'">'+top+'</span>':'';return d+a}app.innerHTML='<div class="view-heading"><div><h2>客户专题</h2><p>选择观察对象，查看企业信息、项目进展、产品技术、需求与供应链动态。需求方向/预警为按研究模式聚合，无实证时显示待核。</p></div><span>'+cs.length+' 家</span></div><div class="tablewrap"><table class="table"><thead><tr><th>观察对象</th><th>需求方向/预警</th><th>行业</th><th>产品</th><th>区域</th><th>事业部/规划分级</th><th>主体核验</th></tr></thead><tbody>'+cs.map(function(c){return '<tr><td><button class="link" data-customer="'+esc(c.id)+'">'+esc(c.name)+'</button></td><td>'+mdAgg(c)+'</td><td>'+esc(c.industry||'待核')+'</td><td>'+esc((c.products||[]).join('、')||'待核')+'</td><td>'+esc((c.regions||[]).join('、')||'待核')+'</td><td>'+esc(relationshipLabel(c,getFilters().division))+'</td><td>'+esc(c.status==='verified'?'主体已核验':'主体待核验')+'</td></tr>'}).join('')+'</tbody></table></div>'}
function buildOverviewBrief(events,days,scopeLabel,rangeLabel){
  if(!events.length) return '当前观察周期内暂无可用客户动态，请调整周期或筛选条件。';
  function cocos(e){return(e.companyIds||[]).map(function(id){var c=state.data.companies.find(function(x){return x.id===id});return c?c.name:null}).filter(Boolean)}
  function link(e,text){return '<button class="link" data-event="'+esc(e.id)+'">'+esc(text)+'</button>'}
  // 日期：'x月x日'（观察期范围/单事件均用）
  function mdate(e){var d=asLocal(published(e));if(!d||isNaN(d.getTime()))return'';return(d.getMonth()+1)+'月'+d.getDate()+'日'}
  function fmtRange(rl){if(!rl)return'';return String(rl).split(' 至 ').map(function(s){s=s.trim();var m=s.match(/^(\d{4})-(\d{2})-(\d{2})$/);if(m)return(Number(m[2])+'月'+Number(m[3])+'日');var m2=s.match(/^(\d{1,2})-(\d{1,2})$/);if(m2)return(Number(m2[1])+'月'+Number(m2[2])+'日');return s}).filter(Boolean).join(' 至 ')}
  // 清洗分析文本：去掉「【事业部】：」等内部标签/口径前缀，还原成连贯叙述
  function cleanHyp(h){return String(h||'').replace(/\s*【[^】]*】\s*[:：]?\s*/g,'').replace(/\s+/g,' ').trim()}
  // 取分析文本第一段（首个「【BU】：」之后的内容，不含后续内部分段），避免多段连读成流水账
  function firstSection(h){var p=String(h||'').split(/\s*【[^】]*】\s*[:：]\s*/).filter(Boolean);return cleanHyp(p.length?p[0]:h)}
  // 短研判：只取第一段分析里的"一口气"（到首个逗号/分号为止），一定以句号收尾，杜绝省略号
  function shortClause(h,max){
    var t=cleanHyp(h);if(!t)return'';
    var first=String(t).split(/[，,；;]/)[0].replace(/\s+/g,' ').trim();
    if(!first)return'';
    if(first.length<=max)return first+'。';
    var k=first.lastIndexOf('，',max);if(k>6)return first.slice(0,k+1)+'。';
    return first.slice(0,max)+'。';
  }
  // 从分析句取一个"完整子句"：一定以 。； 收尾（不出现省略号、不中途断开），max 只是下限偏好
  function clause(h,max){
    var t=cleanHyp(h).replace(/[,，\s]+$/,'');if(!t)return'';
    if(t.length<=max){return(t.slice(-1)==='。'||t.slice(-1)==='；')?t:t+'。'}
    var win=t.slice(0,max+1),i=win.lastIndexOf('。');if(i>6)return win.slice(0,i+1);
    var s=win.lastIndexOf('；');if(s>6)return win.slice(0,s+1);
    var e=t.indexOf('。');if(e>0)return t.slice(0,e+1);
    var f=t.indexOf('；');if(f>0)return t.slice(0,f+1);
    var k=win.lastIndexOf('，');if(k>6)return win.slice(0,k+1)+'。';
    return t.slice(0,max);
  }
  // 取研判成句正文：到首个句号/分号为一段完整通顺句（保证句子完整、逻辑通顺、无省略号）
  function takeClause(h){
    var t=cleanHyp(h);if(!t)return'';
    var i=t.search(/[。；]/);
    var c=i>0?t.slice(0,i+1):t;
    return c.replace(/[；;]\s*$/,'。').replace(/[，,]\s*$/,'。');
  }
  // 把通顺句的"句首动作短语"设为链接（不在正文里塞原始标题），其余部分原样保留。
  // 句末句号/分号从链接正文里拆出、统一在句末补一个，避免"。。"重叠（句号落在按钮内再补一个）。
  function proseLink(r,cl){
    var hadTerm=/[。；;]\s*$/.test(cl);
    var body=String(cl||'').replace(/[。；;]\s*$/,'');
    var i=body.search(/[，,]/);
    var head=i>0?body.slice(0,i):body;
    var tail=i>0?body.slice(i):'';
    var out=link(r,head)+tail;
    if(hadTerm&&!/[。；;]\s*$/.test(out))out+='。';
    return out;
  }
  // 标题仅作无研判时的兜底引用·链接正文；外部正文不采用原始标题。做杂质清洗：去股票代码/丨水印/_后缀【N页】等，保证兜底引用也通顺
  function tidyTitle(t){
    var s=String(t||'').trim();
    s=s.replace(/\(\s*\d{6}\.(?:SH|SZ|BJ)\s*\)/g,'');          // (300073.SZ)
    s=s.replace(/\s*丨.+$/,'');                                 // 丨光锥FAMILY
    s=s.replace(/[_.].+$/,'');                                  // _公司新闻 / _基金提醒_雷达
    s=s.replace(/^【[^】]*】\s*/,'');                            // 【31页】
    s=s.replace(/[：:]\s*/,'，').replace(/\s*[＋+]\s*/g,'、').replace(/\s+→\s*/g,'→');
    return s.replace(/\s+/g,' ').trim();
  }
  // —— 相关性优先级评分（替代"按客户事件条数+最新披露"）——
  // 判定"与龙蟠有无关系"分两层：①客户硬关系=buNatures里对龙蟠各BU的关系强度；
  // ②事件落点=研判(impactHypothesis)是否点名龙蟠系内部实体（自家/相关BU）。
  var OPAL=['常州锂源','龙蟠时代','法恩莱特','山东美多','三金锂电','可兰素','润滑油','迪克化学','铂源催化'];
  var NATURE_W={'真实客户':3,'协同/上游':2,'观察客户':1,'集团规划提及':0};
  var CAT_MAG={'supply_chain':1,'technology':0.8,'risk':0.9,'investment':0.5,'finance':0.4,'operation':0.3};
  function isSelfComp(c){return OPAL.indexOf(c.name)>-1||/龙蟠科技|龙蟠控股|Lopal/i.test([c.name].concat(c.aliases||[]).join(' '))||(state.data.divisions||[]).some(function(d){return d.name===c.name})}
  var opalPat=new RegExp(OPAL.join('|'));
  // 事件相关度分：0.5×客户硬关系 + 0.5×事件量级 + (与龙蟠有关：自家参与/研判落点) + 证据加成
  function evScore(e){
    var cs=(e.companyIds||[]).map(function(id){return state.data.companies.find(function(x){return x.id===id})}).filter(Boolean);
    var R=0;cs.forEach(function(c){(c.buNatures||[]).forEach(function(b){var w=NATURE_W[b.nature];if(w!==undefined&&w>R)R=w})});
    var Rnorm=R/3;
    var ctx=(e.title||'')+' '+(e.factualSummary||'')+' '+cleanHyp(e.impactHypothesis);
    var catw=CAT_MAG[e.category]!==undefined?CAT_MAG[e.category]:0.3;
    var hasScale=/万吨|\b\d+\s*GWh|亿(?:元|人民币|美元|欧元)?|\b\d+\s*GW|\d+\s*MWh|长协|订单|供货|协议|签约|中标|合资|入股|投产|出货|扩产|新增/i.test(ctx);
    var MAG=Math.min(1,(catw+(hasScale?0.5:0))/1.5);
    var self=cs.length?cs.some(function(c){return isSelfComp(c)}):false;
    var landed=opalPat.test(cleanHyp(e.impactHypothesis));
    var LAND=(self?0.55:0)+(landed?0.45:0);
    var evid=(e.evidenceStatus==='verified'||e.evidenceStatus==='confirmed')?0.1:0;
    return{score:0.5*Rnorm+0.5*MAG+LAND+evid,R:Rnorm,MAG:MAG,LAND:LAND,self:self,landed:landed};
  }
  // 取一家客户"代表性事件"：在附有研判的事件里选相关度分最高的一条（而非最新），无研判才退回并仍按分
  function repEv(evs){var pool=evs.filter(function(e){return firstSection(e.impactHypothesis)});if(!pool.length)pool=evs;var b=null,bsc=-1;pool.forEach(function(e){var s=evScore(e).score;if(s>bsc){b=e;bsc=s}});return b||evs[0]}
  // 客户动作聚合：同一客户事件归组，客户按"最佳事件相关度"排序（而非按条数）
  var coMap={};
  events.forEach(function(e){cocos(e).forEach(function(n){if(!n)return;(coMap[n]=coMap[n]||[]).push(e)})});
  var coArr=Object.keys(coMap).map(function(k){var rep=repEv(coMap[k]);return{name:k,evs:coMap[k],best:rep?evScore(rep).score:-1}}).sort(function(a,b){return b.best-a.best});
  // 组装（总览性质：一段完整、连贯、可读、可归纳的叙述；链接挂在通顺句内的动作短语上，供下钻；不做条数统计）
  var span=fmtRange(rangeLabel)||(events.length?'近 '+days+' 天':'');
  var segs=[];
  var lead='观察期 '+span+'：';
  // 3) 先定"整体看"重点：全局相关度分最高、且有研判的一条（自家订单/落点BU优先，华天燃机这类客户相关但事不相关的自然沉底）
  var headCand=events.filter(function(e){return firstSection(e.impactHypothesis)});
  var head=null,hsc=-1;
  headCand.forEach(function(e){var s=evScore(e).score;if(s>hsc){hsc=s;head=e}});
  if(!head)head=repEv(events);
  var headName=head&&cocos(head)[0]||'';
  var headFrag=head&&firstSection(head.impactHypothesis)||'';
  // 1) 客户动作：其余重点客户（按最佳事件相关度排序）各成一句通顺话 = "M月D日，<研判正文>"，链接挂在句首动作短语上
  var focus=coArr.filter(function(x){return x.evs.length>=1&&x.name!==headName}).slice(0,2);
  var have=[],miss=[];
  focus.forEach(function(f){var r=repEv(f.evs);var c=takeClause(r.impactHypothesis);if(c)have.push({r:r,c:c});else miss.push({r:r})});
  if(have.length){
    var sts=have.map(function(o){var s=mdate(o.r)+'，'+proseLink(o.r,o.c);if(s.slice(-1)!=='。'&&s.slice(-1)!=='；')s+='。';return s});
    segs.push(lead+sts.join('　'));
  } else if(miss.length){
    var fl=miss.map(function(o){var cn=(o.r.companyIds||[]).map(function(id){var c=state.data.companies.find(function(x){return x.id===id});return c?c.name:''}).filter(Boolean)[0]||'';return mdate(o.r)+'，'+cn+'披露了「'+tidyTitle(o.r.title)+'」'}).join('；');
    segs.push(lead+fl+'。');
  }
  // 2) 联动：写清参与主体与共同动向（标题作「」引用·链接），呈现横向联动
  var linked=events.filter(function(e){return(e.companyIds||[]).length>=2});
  if(linked.length){
    var lp=linked.slice().sort(function(a,b){return String(b.publishedAt||b.eventDate||'').localeCompare(String(a.publishedAt||a.eventDate||''))}).slice(0,2).map(function(e){
      var cs=cocos(e).slice(0,3).join('、');
      return mdate(e)+'，'+cs+'共同参与'+link(e,'「'+tidyTitle(e.title)+'」')+'所涉事项';
    });
    segs.push('此外，'+lp.join('；')+'，呈现产业链主体间的横向联动。');
  }
  // 3) 要点收尾：重点客户的影响分析作归纳（用通顺研判句，链接挂句首短语）
  if(head&&headFrag){
    var hc=takeClause(head.impactHypothesis);
    segs.push('整体看，最值得关注的是'+cocos(head).slice(0,2).join('、')+'（'+mdate(head)+'）——'+proseLink(head,hc));
  } else if(head){
    segs.push('整体看，'+cocos(head).slice(0,2).join('、')+'（'+mdate(head)+'）披露了「'+tidyTitle(head.title)+'」的动态。');
  }
  var joined=segs.join(' ').replace(/[；;]+\s*$/,'。');
  return joined;
}
function isPlanDate(e){var d=asLocal(published(e));if(!d)return false;var t=new Date();t.setHours(23,59,59,999);return d>t}// 超出今日即视为计划/预计日期事项（与窗口上界口径一致）
function demandPriRank(p){return p==='P0'||p==='PP0'?0:(p==='P1'||p==='PP1'?1:2)}
function buildDemandBrief(dem,rangeLabel){
  if(!dem.length) return '当前观察周期内暂无带需求方向/兑现阶段标注的需求信号，请调整周期或筛选范围。';
  var list=dem.slice().sort(function(a,b){
    var ra=demandPriRank(a.alertPriority),rb=demandPriRank(b.alertPriority);
    if(ra!==rb)return ra-rb;
    return String(b.publishedAt||b.eventDate||'').localeCompare(String(a.publishedAt||a.eventDate||''));
  });
  var MAX=8,shown=list.slice(0,MAX);
  var items=shown.map(function(e,i){
    var cn=(e.companyIds||[]).map(function(id){var c=state.data.companies.find(function(x){return x.id===id});return c?c.name:null}).filter(Boolean).join('、');
    var pr=e.alertPriority?'<span class="md-ap md-ap-'+esc(String(e.alertPriority))+'">'+esc(String(e.alertPriority))+'</span>':'';
    var stage=e.realizationStage&&e.realizationStage!=='未知'?' · '+esc(e.realizationStage):'';
    var dir=e.demandDirection&&e.demandDirection!=='未知'?'<i class="demand-brief-dir">'+esc(e.demandDirection)+'</i>':'';
    return '<div class="demand-brief-item">'+pr+'<span class="demand-brief-co">'+esc(cn||'待核客户')+'</span><button class="link" data-event="'+esc(e.id)+'">'+esc((e.title||'').slice(0,44))+'</button><time>'+esc(date(published(e)))+'</time>'+stage+dir+'</div>';
  }).join('');
  var head='<b>'+esc(rangeLabel||'本期')+' · '+dem.length+' 条需求信号</b>：';
  return head+'<div class="demand-brief-list">'+items+'</div>';
}
function home(){
  var catName={operation:'经营与产能',investment:'投资与项目',technology:'技术与产品',supply_chain:'供应链与合作',risk:'市场与需求',finance:'财务与资本',other:'其他动向'};
  var roles=['电池厂','整车厂','储能集成商','其他产业伙伴'];
  function roleOf(c){var ind=c.industry||'',products=(c.products||[]).join('、');if(/储能系统/.test(products))return'储能集成商';if(/汽车|商用车/.test(ind)||/汽车整车/.test(products)||(/新能源汽车/.test(products)&&!/电池/.test(ind)))return'整车厂';if(/电池/.test(ind)||/动力电池|储能电池|消费电池|固态电池|小动力电池|电池组装/.test(products))return'电池厂';return'其他产业伙伴'}
  var base=eventList('published'), now=new Date(), days=Number(state.overviewDays||30), cutoff=new Date(now.getTime()-days*86400000);
  // 上界放宽到今天+2天：兼容采集标注为“计划/预计日期”的未来日期事件（如 publishedAt=次日/次次日），避免最新重大事项被窗口误杀
  var horizon=new Date(now.getTime()+2*86400000);
  var recent=base.filter(function(e){var d=asLocal(published(e));return d&&d>=cutoff&&d<=horizon});
  var fallback=false;if(!recent.length&&base.length){recent=base.slice(0,30);fallback=true}
  var role=state.overviewRole||'全部客户',topic=state.overviewTopic||'全部主题';
  function matchesView(e){var linked=(e.companyIds||[]).map(function(id){return state.data.companies.find(function(c){return c.id===id})}).filter(Boolean);return (!role||role==='全部客户'||linked.some(function(c){return roleOf(c)===role}))&&(!topic||topic==='全部主题'||(catName[e.category]||'其他动向')===topic)}
  var shown=recent.filter(matchesView), unique={};shown.forEach(function(e){(e.companyIds||[]).forEach(function(id){var c=state.data.companies.find(function(x){return x.id===id});if(c&&(!role||role==='全部客户'||roleOf(c)===role))unique[id]=c})});
  var urgent=shown.filter(function(e){return e.alertPriority==='P0'||e.alertPriority==='P1'}).length;
  var pending=shown.filter(function(e){return e.evidenceStatus!=='verified'}).length;
  var topics=['经营与产能','投资与项目','技术与产品','供应链与合作','市场与需求','财务与资本','其他动向'];
  var roleButtons=['全部客户'].concat(roles).map(function(r){var n=recent.filter(function(e){return(e.companyIds||[]).some(function(id){var c=state.data.companies.find(function(x){return x.id===id});return c&&roleOf(c)===r})}).length;return '<button class="ov-filter '+(role===r?'on':'')+'" data-overview-role="'+esc(r)+'"><span>'+esc(r)+'</span><b>'+(r==='全部客户'?recent.length:n)+'</b></button>'}).join('');
  var topicButtons=['全部主题'].concat(topics).map(function(t){var n=recent.filter(function(e){return t==='全部主题'||(catName[e.category]||'其他动向')===t}).length;return '<button class="ov-topic '+(topic===t?'on':'')+'" data-overview-topic="'+esc(t)+'"><i></i>'+esc(t)+'<b>'+n+'</b></button>'}).join('');
  // ---- 客户粒度：本周期各客户事件聚合 + 点开叙事摘要（复用 buildOverviewBrief） ----
  var coMap={};
  shown.forEach(function(e){(e.companyIds||[]).forEach(function(id){var c=state.data.companies.find(function(x){return x.id===id});if(c){coMap[id]=coMap[id]||{name:c.name,events:[]};if(coMap[id].events.indexOf(e)<0)coMap[id].events.push(e)}})});
  function fillCustBrief(cid,el){var cc=coMap[cid];if(!cc)return;var b=buildOverviewBrief(cc.events,days,cc.name,rangeLabel);var tl=cc.events.slice().sort(function(a,bb){return String(bb.publishedAt||bb.eventDate||'').localeCompare(String(a.publishedAt||a.eventDate||''))}).map(function(e){return '<li><button class="link" data-event="'+esc(e.id)+'">'+esc(date(published(e)))+' · '+esc((e.title||'').slice(0,42))+'</button>'+(e.alertPriority?' <span class="md-ap md-ap-'+esc(String(e.alertPriority))+'">'+esc(e.alertPriority)+'</span>':'')+'</li>'}).join('');el.innerHTML='<div class="ov-cust-brief-h"><b>'+esc(cc.name)+' · 本期叙事摘要</b><span>'+cc.events.length+' 条事件</span></div><p class="ov-cust-brief-txt">'+b+'</p>'+(tl?'<ul class="ov-cust-tl">'+tl+'</ul>':'')}
  var cards=shown.slice(0,12).map(function(e){var cs=(e.companyIds||[]).map(function(id){return state.data.companies.find(function(c){return c.id===id})}).filter(function(c){return c&&(!role||role==='全部客户'||roleOf(c)===role)});if(!cs.length)cs=(e.companyIds||[]).map(function(id){return state.data.companies.find(function(c){return c.id===id})}).filter(Boolean);var divs=Array.from(new Set(cs.flatMap(function(c){return(c.divisions||[]).map(function(id){var d=state.data.divisions.find(function(x){return x.id===id});return d?d.name:id})}))).slice(0,3);return '<article class="ov-event"><div class="ov-event-main"><div class="ov-meta"><time class="ov-date">'+esc(date(published(e)))+(isPlanDate(e)?'<b class="ov-plan">计划</b>':'')+'</time>'+tag(catName[e.category]||'其他动向','ov-tag')+tag(Array.from(new Set(cs.map(roleOf))).join(' · ')||'客户待识别','ov-role')+'</div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><div class="ov-companies">'+cs.map(function(c){var cc=coMap[c.id];var multi=cc&&cc.events.length>=2;var interact=multi?' role="button" tabindex="0" aria-expanded="false" data-cust-brief="'+esc(c.id)+'"':'';return '<span class="ov-cust'+(multi?' multi':'')+'"'+interact+'>'+esc(c.name)+(multi?' <em>'+cc.events.length+' ›</em>':'')+'</span>'}).join('')+'</div><div class="ov-cust-brief" data-cust-body=""></div><p>'+esc(e.factualSummary||'事实摘要待补充')+'</p>'+(e.impactHypothesis?'<div class="ov-interpret"><b>观察</b>'+esc(e.impactHypothesis)+'</div>':'')+'<div class="ov-bottom"><span>关联事业部：'+esc(divs.join('、')||'待关联')+'</span><button class="ov-open" data-event="'+esc(e.id)+'">查看事件与来源 →</button></div></div></article>'}).join('');
  var topTopics=topics.map(function(t){return{n:t,v:recent.filter(function(e){return(catName[e.category]||'其他动向')===t}).length}}).filter(function(x){return x.v}).sort(function(a,b){return b.v-a.v}).slice(0,5);
  var topicBars=topTopics.map(function(x,i){return '<div class="ov-bar-row"><span>'+esc(x.n)+'</span><div><i style="width:'+Math.max(7,Math.round(x.v/Math.max(1,topTopics[0].v)*100))+'%"></i></div><b>'+x.v+'</b></div>'}).join('')||empty('当前周期暂无分类数据');
  var rStart=dateKey(cutoff)||'',rEnd=dateKey(now)||'',rangeLabel=(rStart&&rEnd)?(rStart.slice(5)+' 至 '+rEnd.slice(5)):'';
  app.innerHTML='<section class="ov-hero"><div><span class="ov-kicker">CUSTOMER INTELLIGENCE / 情报总览</span><p class="ov-brief">'+buildOverviewBrief(shown,days,role==='全部客户'?'内':role+'类',rangeLabel)+'</p></div><label class="ov-period">观察周期<select id="ov-days"><option value="7" '+(days===7?'selected':'')+'>近 7 天</option><option value="30" '+(days===30?'selected':'')+'>近 30 天</option><option value="90" '+(days===90?'selected':'')+'>近 90 天</option></select></label></section>'+
  '<div class="ov-layout"><section class="ov-main"><div class="ov-section-head"><div><span>01 / CUSTOMER TYPE</span><h3>按客户类型浏览</h3></div><small>'+(fallback?'近期无披露，当前展示最近已录入的30条动态':'按披露日期统计')+'</small></div><div class="ov-role-filters">'+roleButtons+'</div><div class="ov-section-head ov-stream-head"><div><span>02 / EVENT STREAM</span><h3>最新客户动态</h3></div><small>'+shown.length+' 条匹配</small></div><div class="ov-event-list">'+(cards||empty('当前筛选下暂无客户动态'))+'</div><button class="ov-all" data-view="ledger">查看全部客户动态 →</button></section></div>';
  var daySelect=$('ov-days');if(daySelect)daySelect.addEventListener('change',function(){state.overviewDays=Number(this.value);home()});
  app.querySelectorAll('[data-overview-role]').forEach(function(b){b.addEventListener('click',function(){state.overviewRole=this.dataset.overviewRole;home()})});
  app.querySelectorAll('[data-overview-topic]').forEach(function(b){b.addEventListener('click',function(){state.overviewTopic=this.dataset.overviewTopic;home()})});
  function toggleCustBrief(b){var wrap=b.closest('.ov-event'),body=wrap&&wrap.querySelector('.ov-cust-brief'),cid=b.dataset.custBrief;if(!body)return;if(body.dataset.cid===cid){body.innerHTML='';body.removeAttribute('data-cid');b.setAttribute('aria-expanded','false');return}wrap.querySelectorAll('[data-cust-brief]').forEach(function(x){x.setAttribute('aria-expanded','false')});fillCustBrief(cid,body);body.dataset.cid=cid;b.setAttribute('aria-expanded','true')}
  app.querySelectorAll('[data-cust-brief]').forEach(function(b){b.addEventListener('click',function(){toggleCustBrief(b)});b.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();toggleCustBrief(b)}})});
}

function sourceNetwork(){
  var groups=window.CUSTOMER_SOURCE_GROUPS||[],known=state.data.sources||[],q=(state.sourceQuery||'').trim().toLowerCase(),selected=state.sourceGroup||'all';
  var total=groups.reduce(function(n,g){return n+g.items.length},0), groupButtons='<button class="source-filter '+(selected==='all'?'on':'')+'" data-sgroup="all">全部 <b>'+total+'</b></button>'+groups.map(function(g){return '<button class="source-filter '+(selected===g.id?'on':'')+'" data-sgroup="'+esc(g.id)+'">'+esc(g.title)+' <b>'+g.items.length+'</b></button>'}).join('');
  var rows=groups.filter(function(g){return selected==='all'||selected===g.id}).map(function(g){var items=g.items.filter(function(x){return !q||(x.name+' '+x.publisher+' '+x.purpose+' '+x.mode).toLowerCase().indexOf(q)>-1});if(!items.length)return '';return '<section class="source-group"><div class="source-group-head"><div><span>'+esc(g.title)+'</span><p>'+esc(g.desc)+'</p></div><b>'+items.length+' 个入口</b></div><div class="source-cards">'+items.map(function(x){return '<article class="source-card"><div class="source-card-top">'+tag(x.tier,'')+'<span>'+esc(x.freq)+'</span></div><h3>'+(x.href?'<a href="'+esc(x.href)+'" target="_blank" rel="noopener noreferrer">'+esc(x.name)+' ↗</a>':esc(x.name))+'</h3><small>'+esc(x.publisher)+'</small><p>'+esc(x.purpose)+'</p><div class="source-mode"><b>接入建议</b>'+esc(x.mode)+'</div></article>'}).join('')+'</div></section>'}).join('');
  app.innerHTML='<div class="view-heading"><div><h2>信源覆盖</h2><p>将事件发现与事实核验拆开：官方披露和监管文件定事实，行业统计解释需求，专业媒体与间接信号只负责找线索。</p></div><span>'+known.length+' 条当前来源记录 · '+total+' 个监测入口</span></div><div class="source-disclaimer"><b>覆盖口径</b><span>下方是建议纳入的公开信源目录，不代表全部已经接入或自动更新。页面现有 '+known.length+' 条来源记录；目前前端数据为静态 JSON，未配置自动采集、许可审核或来源可用性监控。</span></div><div class="source-tools"><div class="source-filters">'+groupButtons+'</div><input id="source-search" type="search" placeholder="搜索信源、用途或接入方式" value="'+esc(state.sourceQuery||'')+'"></div>'+rows+'<div class="source-footnote">重要项目进度至少回查企业披露与属地政府文件；需求判断至少核对客户披露与行业统计；供应关系需优先找交易双方证据。媒体、招聘、会议演讲和未授权商业数据库只作为线索，不直接写成已确认事实。</div>';
  var search=document.getElementById('source-search');if(search)search.addEventListener('input',function(){state.sourceQuery=this.value;var p=this.selectionStart;sourceNetwork();var next=document.getElementById('source-search');next.focus();next.setSelectionRange(p,p)});
}
function matRef(e){
  var txt=((e.title||'')+' '+(e.factualSummary||'')).replace(/\s+/g,' ');
  if(/锂辉石|锂精矿|云母|精矿|原矿|碳酸锂|氢氧化锂|锂盐/.test(txt))return'';
  if(!/磷酸铁锂|铁锂|LFP|三元|高镍|正极|电解液|电芯|储能|电池|pack|产能|订单|供货|协议|装机/.test(txt))return'';
  var re=/\b(\d+(?:\.\d+)?)\s*(GWh|GW|MWh|万吨|万t)\b/g,m,gwh=0,mwh=0,gw=0,wt=0,seen={};
  while((m=re.exec(txt))){var n=parseFloat(m[1]),u=m[2],key=n+'|'+u;if(seen[key])continue;seen[key]=1;if(u==='GWh')gwh+=n;else if(u==='GW')gw+=n;else if(u==='MWh')mwh+=n;else if(u==='万吨'||u==='万t')wt+=n}
  var elec=gwh+mwh/1000;
  if(elec===0&&gw===0&&wt===0)return'';
  var lfp=/磷酸铁锂|铁锂|L F P|LFP/i.test(txt),ncm=/三元|高镍|NCM/i.test(txt),na=/钠电|钠离|钠离子/i.test(txt),ely=/电解液/i.test(txt);
  var rows=[];
  if(elec>0){
    if(lfp||(!ncm&&!na)){rows.push(['磷酸铁锂正极',(0.22*elec).toFixed(1)+' ~ '+(0.24*elec).toFixed(1)+' 万吨','按铁锂电芯估算，客户/项目用量'])}
    else if(ncm){rows.push(['三元正极',(0.15*elec).toFixed(1)+' ~ '+(0.18*elec).toFixed(1)+' 万吨','按三元电芯估算，客户/项目用量'])}
    if(na){rows.push(['钠电','铁锂正极不适用','钠电正极不含铁锂'])}
    rows.push(['电解液',(0.08*elec).toFixed(1)+' ~ '+(0.10*elec).toFixed(1)+' 万吨','电芯配套估算'])}
  if(gw>0){rows.push(['功率口径 '+gw.toFixed(1)+' GW','需能量(GWh)数据折算','GW为功率，不直接换吨'])}
  if(wt>0&&/正极|磷酸铁锂|铁锂|LFP|三元|电解液|前驱体/.test(txt)){rows.push(['材料端(直读)',wt.toFixed(1)+' 万吨','事件自带材料规模'])}
  if(!rows.length)return'';
  return '<section class="event-sec event-mat"><div class="event-section-head"><h3>② 材料需求量级参考</h3><small>规则估算 · 需人工核验口径</small></div>'+rows.map(function(r){return '<div class="mat-row"><b>'+esc(r[0])+'</b><span class="mat-v">'+esc(r[1])+'</span><small>'+esc(r[2])+'</small></div>'}).join('')+'</section>';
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
    body=(techBar?techBar:'')+(items.length?items.map(function(e){var summary=state.tab==='机会与行动'?(e.nextAction||e.impactHypothesis||'跟进事项已登记，具体动作待补充'):(e.factualSummary||'事实摘要待补充');return '<article class="customer-event"><div class="ledger-top">'+tag(labels[e.category]||'其他')+'<span class="ledger-date">披露 '+esc(date(published(e)))+' · 发生 '+esc(date(e.eventDate))+'</span></div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3><p>'+esc(summary)+'</p></article>'}).join(''):'<div class="empty"><b>暂无该类已登记信息</b><br>不从其他类别的事件推断或补造内容。可切换“全部动态”查看该客户已录入的其他情报。</div>')
  }
  var counts={'战略与项目':projects.length,'产品与技术':ev.filter(function(e){return e.category==='technology'}).length,'需求与风险':ev.filter(function(e){return e.category==='risk'}).length,'供应链与合作':ev.filter(function(e){return e.category==='supply_chain'}).length,'机会与行动':ev.filter(function(e){return e.followUpStatus==='tracking'||(e.actionStatus&&e.actionStatus!=='closed')||e.nextAction||e.actionOwner||e.dueAt}).length,'全部动态':ev.length};
  var nav='<div class="tabs">'+tabs.map(function(t){return '<button class="'+(t===state.tab?'on':'')+'" data-tab="'+esc(t)+'">'+esc(t)+' <span class="tab-count">'+counts[t]+'</span></button>'}).join('')+'</div>';
  var basics='<div class="customer-summary"><span>'+esc(c.industry||'行业待核')+'</span><span>产品：'+esc((c.products||[]).join('、')||'待补')+'</span><span>区域：'+esc((c.regions||[]).join('、')||'待补')+'</span>'+gradeTags(c,getFilters().division)+'<span>'+esc(c.status==='verified'?'主体已核验':'主体待核验')+'</span></div>';
  app.innerHTML='<section class="panel detail"><div class="head customer-head"><div><h2>'+esc(c.name)+'</h2><div class="meta">'+esc(relationshipLabel(c,getFilters().division))+' · 名单/主体核验不等于已确认采购或供货关系</div></div><button class="secondary" data-view="ledger">查看全局动态</button></div>'+basics+nav+'<div class="body customer-section">'+body+'</div></section>'
}
function eventDetail(){var e=state.data.events.find(function(x){return x.id===state.event});if(!e){state.view='home';render();return}
  var cnames=Array.from(new Set((e.companyIds||[]).map(companyName)));
  var meta=[],pub=published(e);if(e.eventDate&&pub&&dateKey(e.eventDate)===dateKey(pub))meta.push('<span><i>发生 / 披露</i><b>'+esc(date(e.eventDate))+'</b></span>');else{if(e.eventDate)meta.push('<span><i>发生时间</i><b>'+esc(date(e.eventDate))+'</b></span>');if(pub)meta.push('<span><i>披露时间</i><b>'+esc(date(pub))+'</b></span>')}if(e.periodEnd&&dateKey(e.periodEnd)!==dateKey(e.eventDate)&&dateKey(e.periodEnd)!==dateKey(pub))meta.push('<span><i>统计截至</i><b>'+esc(date(e.periodEnd))+'</b></span>');
  var axes=demandAxisBadges(e),facts=e.factualSummary?'<section class="event-sec event-facts"><h3>关键信息</h3><p>'+esc(e.factualSummary)+'</p></section>':'';
  var analysis=e.impactHypothesis?'<section class="event-insight"><div class="event-insight-mark">判断</div><div><h3>对龙蟠的意义</h3><p>'+esc(e.impactHypothesis)+'</p></div></section>':'';
  var history=e.historicalChange?'<section class="event-sec event-change"><h3>相较此前的变化</h3><p>'+esc(e.historicalChange)+'</p></section>':'';
  var watch=e.nextAction?'<section class="event-sec event-watch"><h3>后续观察</h3><p>'+esc(e.nextAction)+'</p>'+(e.dueAt?'<time>关注时间：'+esc(date(e.dueAt))+'</time>':'')+'</section>':'';
  var sourceList=(e.sourceIds||[]).map(function(id){return state.data.sources.find(function(s){return s.id===id})}).filter(Boolean);
  var sourceBlock=sourceList.length?'<section class="event-sources"><div class="event-section-head"><h3>信息来源</h3><b>'+sourceList.length+' 条</b></div><div class="event-source-list">'+sourceList.map(function(s){var details=[];if(s.publisher)details.push(esc(s.publisher));if(s.publishedAt&&dateKey(s.publishedAt)!==dateKey(pub))details.push(esc(date(s.publishedAt)));return '<div class="event-source-item">'+(s.url?'<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.title||'查看原文')+'</a>':'<strong>'+esc(s.title||'来源未命名')+'</strong>')+(details.length?'<small>'+details.join(' · ')+'</small>':'')+'</div>'}).join('')+'</div></section>':'';
  var rel='';
  var cid=(e.companyIds||[])[0];
  var co=state.data.companies.find(function(x){return x.id===cid});
  if(co){
    var divs=(co.divisions||[]).map(function(id){var d=state.data.divisions.find(function(x){return x.id===id});return d?d.name:''}).filter(Boolean);
    var re=state.data.events.filter(function(x){return(x.companyIds||[]).includes(cid)&&x.id!==e.id}).slice().sort(function(a,b){return String(published(b)||'').localeCompare(String(published(a)||''))}).slice(0,7);
    var rp=state.data.projects.filter(function(x){return x.companyId===cid}).slice(0,4);
    var relEventsHtml=re.length?re.map(function(x){return '<button type="button" class="rel-row" data-event="'+esc(x.id)+'"><span class="rel-date">'+esc(date(published(x)))+'</span><span class="rel-cat">'+esc(({operation:'经营',investment:'项目',technology:'产品与技术',supply_chain:'供应链',risk:'需求',finance:'财务',other:'其他'}[x.category]||'其他'))+'</span><span class="rel-tit">'+esc(x.title)+'</span></button>'}).join(''):'<div class="rel-empty">暂无该客户其他已录动态</div>';
    var relProjHtml=rp.length?rp.map(function(x){return '<div class="rel-row rel-proj"><span class="rel-date">'+esc(date(x.statusAsOf))+'</span><span class="rel-tit">'+esc(x.projectName)+'</span><em>'+esc(x.region||'地点待核')+'</em></div>'}).join(''):'';
    var relBlocks='<div class="event-rel-block"><small>客户画像</small><p>'+esc(co.industry||'行业待核')+(co.products&&co.products.length?' · '+esc(co.products.join('、')):'')+'</p>'+(divs.length?'<p class="rel-bu">归属：'+esc(divs.join(' / '))+'</p>':'')+'</div><div class="event-rel-block"><small>该客户近期动态 · '+re.length+' 条</small>'+relEventsHtml+'</div>'+(rp.length?'<div class="event-rel-block"><small>关联项目 · '+rp.length+'</small>'+relProjHtml+'</div>':'');
    rel='<section class="event-sec event-rel"><div class="event-section-head"><h3>客户关联信息 · '+esc(co.name)+'</h3></div><div class="event-rel-grid">'+relBlocks+'</div></section>';
  }
  var body='<div class="event-detail"><div class="event-identity"><div class="event-identity-top"><div class="event-customer-list">'+cnames.map(function(n){return '<span>'+esc(n)+'</span>'}).join('')+'</div>'+tag(labels[e.category]||'其他动向','event-category')+'</div>'+(axes?'<div class="event-axes">'+axes+'</div>':'')+(meta.length?'<div class="event-dates">'+meta.join('')+'</div>':'')+'</div>'+analysis+facts+matRef(e)+((history||watch)?'<div class="event-reading">'+history+watch+'</div>':'')+rel+sourceBlock+'</div>';
  app.innerHTML=panel(e.title,body,'<button class="secondary" data-event-close>← 返回</button>')
  var close=app.querySelector('[data-event-close]');if(close)close.addEventListener('click',function(){state.view=state.sourceReturn||'ledger';state.sourceReturn='';render()})}
function demandView(){
  var f=getFilters(),ids=companyIds();
  var evs=state.data.events.filter(function(e){return(e.companyIds||[]).some(function(id){return ids.has(id)})&&(!state.query||eventQueryHit(state.query,e))});
  if(f.division&&evs.length)evs=evs.filter(function(e){var linked=(e.companyIds||[]).map(function(id){return state.data.companies.find(function(x){return x.id===id})}).filter(Boolean);return linked.every(function(c){return!((c.divisions||[]).length)||(c.divisions||[]).indexOf(f.division)>-1})});
  var dem=evs.filter(function(e){return e.demandDirection||e.realizationStage||e.longpanRelation});
  // ---- 周期摘要：需求监控按近N天窗口聚合（与情报总览口径一致） ----
  var demandDays=Number(state.demandDays||30),ddNow=new Date(),ddCut=new Date(ddNow.getTime()-demandDays*86400000);
  function demInWin(e){var p=asLocal(published(e));return p?p>=ddCut:false}
  var demWin=dem.filter(demInWin);
  var ddRange=function(){var s=dateKey(ddCut)||'',en=dateKey(ddNow)||'';return(s&&en)?(s.slice(5)+' 至 '+en.slice(5)):''}();
  // ---- 由内向外通道：集团督办任务（PMO，dataKind=internal） ----
  var pmoAll=state.data.pmoTasks||[];
  var pmo=pmoAll.slice();
  if(f.division)pmo=pmo.filter(function(t){return!t.divisionIds||!t.divisionIds.length||t.divisionIds.indexOf(f.division)>-1});
  // ---- PMO 与外部情报库按客户名/别名匹配（内外交融的数据纽带） ----
  function pmoCompanyOf(t){
    if(t._co!==undefined)return t._co;
    var c=null;
    if(t.companyId)c=state.data.companies.find(function(x){return x.id===t.companyId})||null;
    if(!c&&t.companyName){var n=String(t.companyName).trim();c=state.data.companies.find(function(x){return x.name===n||(x.aliases||[]).indexOf(n)>-1})||null;}
    t._co=c;return c;
  }
  // ---- 内部督办内容相关度：客户/市场相关展开 vs 纯内部管理与制度折叠 ----
  var STRONG_KEYS=['客户','订单','供货','中标','招标','放量','定点','车厂','长约','长协','代理','客诉','拜访','供应商','销售额','销售目标','商务谈判','合作对接'];
  var HYPER_KEYS=['飞书','信息系统','信息化','数字化','数据系统','一码到底','SaaS','AI系统','档案系统','数字化营销','系统'];
  var MGMT_KEYS=['组织架构','精简','部门设置','权责','劳动争议','官司','应诉','招聘','书籍','编写','安环','安全环保','整改','审计','周会','知识库','办公','会议纪要','复盘','制度体系','考勤','薪酬','福利','绿电','光伏建设','家具','装修','绿化','物流核查','拟定制度','流程','搬迁','退租','作战室','办公家具','考核','奖惩','指标'];
  var CORE_BIZ_KEYS=['市场','销售','产品','电池','项目','产能','订单','客户','料'];
  var BIZ_KEYS=['市场','销售','营销','采购','产能','项目','基地','成本','质量','产品','原料','电解液','磷酸铁锂','三元','碳酸锂','锂','电池','出口','海外','毛利','增量','落地','突破','投产','产线','尿素','润滑油','冷却液','六氟','份额','装机','供应链','价格','定价','合作','布局','商务','网点','渠道'];
  function hasAny(s,arr){for(var i=0;i<arr.length;i++)if(s.indexOf(arr[i])>-1)return true;return false}
  function pmoRelevant(t){if(pmoCompanyOf(t))return true;var tx=String(t.title||'')+' '+(t.category||'');if(hasAny(tx,STRONG_KEYS))return true;if(hasAny(tx,HYPER_KEYS))return false;if(hasAny(tx,MGMT_KEYS)&&!hasAny(tx,CORE_BIZ_KEYS))return false;if(hasAny(tx,BIZ_KEYS))return true;return false}
  if(state.query)pmo=pmo.filter(function(t){var c=pmoCompanyOf(t);return queryHit(state.query,[c&&c.name,t.title,t.category,t.pmoTaskId,t.id,t.dueDate,t.taskMonth,t.pmoStatus])});
  var pmoRel=pmo.filter(pmoRelevant);
  var pmoMgmt=pmo.filter(function(t){return !pmoRelevant(t)});
  // ---- 来源筛选：all / external / internal ----
  var src=state.demandSrc||'all';
  var showExt=(src==='all'||src==='external'),showInt=(src==='all'||src==='internal');
  // ---- 交融客户集合：内外同时有数据者（含内部督办锚定 或 有外部需求信号） ----
  var fusedIds=new Set();
  pmoRel.forEach(function(t){var c=pmoCompanyOf(t);if(c)fusedIds.add(c.id)});
  dem.forEach(function(e){(e.companyIds||[]).forEach(function(id){if(ids.has(id))fusedIds.add(id)})});
  var fused=Array.from(fusedIds).map(function(cid){var c=state.data.companies.find(function(x){return x.id===cid})||{};var ins=pmoRel.filter(function(t){var cc=pmoCompanyOf(t);return cc&&cc.id===cid});var ext=dem.filter(function(e){return(e.companyIds||[]).indexOf(cid)>-1});var ev=evs.filter(function(e){return(e.companyIds||[]).indexOf(cid)>-1});return{c:c,ins:ins,ext:ext,ev:ev,both:!!(ins.length&&(ext.length||ev.length))}});
  fused.sort(function(a,b){if(a.both!==b.both)return a.both?-1:1;return String(a.c.name||'').localeCompare(String(b.c.name||''),'zh-CN')});
  var fusedCount=fused.filter(function(x){return x.both}).length;
  // ---- 指标卡 ----
  var stat=[['内外交融客户',fusedCount,'同一客户同时有外部与内部记录'],['需求信号',dem.length,'外部公开信息'],['内部督办·相关',pmoRel.length,'客户/订单/供货/市场相关']];
  var mt='<div class="metrics">'+stat.map(function(x){return '<div class="panel metric"><span>'+esc(x[0])+'</span><strong>'+esc(x[1])+'</strong><small>'+esc(x[2])+'</small></div>'}).join('')+'</div>';
  function axisCell(dm){return demandAxisBadges(dm)}
  var psrc=state.data.sources||[];
  function srcLinks(ids){return (ids||[]).map(function(id){var s=psrc.find(function(x){return x.id===id});if(!s)return'';return s.url?'<a class="demand-source-link" href="'+esc(s.url)+'" target="_blank" rel="noopener">'+esc(s.name||s.title||s.publisher||'来源')+'</a>':'<span class="demand-source-name">'+esc(s.name||s.title||s.publisher||'来源')+'</span>'}).filter(Boolean).join('<span class="demand-source-sep">·</span>')}
  // ---- 主视图：客户内外对照·融合卡 ----
  // ---- 主视图：客户内外对照·交融密集表格（一行一客户） ----
  function fusionRow(x){
    var c=x.c,ins=x.ins,ext=x.ext,ev=x.ev;
    var badge=x.both?'内外均有记录':(ins.length?'仅内部记录':'仅外部记录');
    var extIt=ext.length?ext:ev.slice();
    var le=extIt[0];
    var extCell=(showExt)?(le?'<button class="link" data-event="'+esc(le.id)+'" title="'+esc(le.title)+'">'+esc(le.title.length>26?le.title.slice(0,26)+'…':le.title)+'</button>':'<span class="mdax md-pend">—</span>'):'<span class="mdax md-pend">—</span>';
    var li=ins[0];
    var insCell=(showInt)?(li?'<span class="fusion-int-t">'+esc(li.title.length>22?li.title.slice(0,22)+'…':li.title)+'</span>':'<span class="mdax md-pend">—</span>'):'<span class="mdax md-pend">—</span>';
    var pmoTg=(li&&showInt)?'<span class="pmo-st pmo-st-'+esc(String(li.pmoStatus||'未知').replace(/[^\w\u4e00-\u9fa5]/g,''))+'">'+esc(li.pmoStatus||'未知')+'</span>':'';
    return '<tr><td class="fusion-t-co"><button class="link" data-customer="'+esc(c.id)+'">'+esc(c.name)+'</button>'+(c.industry?'<i>'+esc(c.industry)+'</i>':'')+'</td><td>'+esc(badge)+'</td><td class="num">'+ext.length+'</td><td class="num">'+ins.length+'</td><td class="fusion-t-ext">'+extCell+'</td><td class="fusion-t-int">'+insCell+pmoTg+'</td></tr>';
  }
  function fusionTable(list){var head='<thead><tr><th>客户</th><th>数据覆盖</th><th>外部</th><th>内部</th><th>最新外部动态</th><th>最近内部督办</th></tr></thead>';return '<div class="tablewrap"><table class="table fusion-tbl">'+head+'<tbody>'+list.map(fusionRow).join('')+'</tbody></table></div>'}

  // ---- 板块收纳容器（details 手风琴）：tab 各板块默认折叠，点击标题展开 ----
  function navFold(title,tag,note,inner,open){return '<details class="tab-panel"'+(open?' open':'')+' data-fold="'+title+'"><summary><span class="tp-tit">'+esc(title)+'</span><span class="tp-tag">'+tag+'</span></summary><div class="tp-body">'+(note?'<div class="demand-note">'+note+'</div>':'')+inner+'</div></details>'}
  // ---- 主视图：客户内外对照·融合卡（双源锚定展开，仅单侧折叠） ----
  var bothCards=fused.filter(function(x){return x.both});
  var oneCards=fused.filter(function(x){return !x.both});
  var shown=bothCards.length?bothCards:fused;
  var fusionMarkup='';
  if(showExt||showInt){
    if(shown.length){
      fusionMarkup=fusionTable(shown);
      if(bothCards.length&&oneCards.length)fusionMarkup+='<details class="fusion-fold"><summary>仅单侧数据的客户（'+oneCards.length+' 家 · 数据待核补）</summary>'+fusionTable(oneCards)+'</details>';
    }else{fusionMarkup=empty('当前筛选下无客户内外对照（切换到全部查看）。')}
  }
  var fusion=(fused.length&&(showExt||showInt))?navFold('客户内外对照',fusedCount+' 家客户内外均有记录 · 共 '+fused.length+' 家','按客户名称归并外部公开动态、需求信号与集团督办事项，便于对照查看；同名归并仅用于线索比对，不代表供货或合作关系已确认。',fusionMarkup,true):'';
  // ---- 辅视图：需求信号矩阵（外部） ----
  function pmoRow(t){var c=pmoCompanyOf(t);var n=t.divisionNames&&t.divisionNames.length?t.divisionNames.join('/'):'未标明';var st='<span class="pmo-st pmo-st-'+esc(String(t.pmoStatus||'未知').replace(/[^\w\u4e00-\u9fa5]/g,''))+'">'+esc(t.pmoStatus||'未知')+'</span>';var rel=c?'<span class="pmo-company-name">'+esc(c.name)+'</span>':'';return '<tr><td><b>'+esc(t.pmoTaskId||t.id||'')+'</b></td><td><div class="pmo-title">'+esc(t.title||'')+'</div>'+(t.dueDate?'<small class="pmo-due">要求 '+esc(t.dueDate)+'</small>':'')+'</td><td>'+rel+' '+esc(t.category||'')+'</td><td>'+esc(n)+'</td><td>'+st+'</td><td>'+esc(t.taskMonth||'')+'</td></tr>'}
  var signalCards=dem.map(function(dm,index){var c=state.data.companies.find(function(x){return x.id===(dm.companyIds||[])[0]})||{};var title=dm.title||dm.category||'待核';var when=date(dm.publishedAt)||'披露日期待核';var axes=axisCell(dm);return '<article class="demand-signal-card"><div class="demand-signal-index"><span>'+String(index+1).padStart(2,'0')+'</span></div><div class="demand-signal-body"><div class="demand-signal-meta"><strong>'+esc(c.name||'待核')+'</strong><span>'+esc(labels[dm.category]||'需求信号')+'</span><time>'+esc(when)+'</time></div><h3><button class="link" data-event="'+esc(dm.id)+'">'+esc(title)+'</button></h3>'+(axes?'<div class="demand-signal-axes">'+axes+'</div>':'')+'<div class="demand-signal-sources">'+(dm.sourceIds&&dm.sourceIds.length?srcLinks(dm.sourceIds):'<span class="demand-source-empty">未附来源链接</span>')+'</div></div></article>'}).join('');
  var matrix=dem.length?'<div class="demand-signal-stack">'+signalCards+'</div>':empty('当前筛选下暂无带需求信号的新增动态。');
  // ---- 辅视图：内部督办台账（客户/市场相关展开 + 纯内部管理折叠） ----
  function ledgerRows(list){return list.map(pmoRow).join('')||'<tr><td colspan="6"><div class="empty">暂无内部督办任务。</div></td></tr>'}
  var relRows=ledgerRows(pmoRel);
  var mgmtRows=pmoMgmt.map(pmoRow).join('');
  var intLedger=(showInt)?navFold('内部督办台账（PMO · 由内向外）',pmoRel.length+' 条相关','集团督办任务清单中与客户、订单、供货或市场相关的经营动作。按客户、责任部门、执行状态和下达时间查看；纯内部管理与制度类已折叠。','<div class="tablewrap"><table class="table"><thead><tr><th>督办编号</th><th>任务 / 要求</th><th>关联客户 · 品类</th><th>责任部门</th><th>执行状态</th><th>下达</th></tr></thead><tbody>'+relRows+'</tbody></table></div>'+(pmoMgmt.length?'<details class="fusion-fold"><summary>纯内部管理与制度类（'+pmoMgmt.length+' 条）</summary><div class="tablewrap"><table class="table"><thead><tr><th>督办编号</th><th>任务 / 要求</th><th>关联客户 · 品类</th><th>责任部门</th><th>执行状态</th><th>下达</th></tr></thead><tbody>'+mgmtRows+'</tbody></table></div></details>':''),false):'';
  // ---- 辅视图：事件时间轴（外部） ----
  var tlBody=evs.slice(0,15).map(function(e){return'<div class="project-card"><div class="project-card-top">'+tag(labels[e.category]||'其他')+(e.alertPriority?'<span class="mdax md-ap md-ap-'+e.alertPriority+'">'+e.alertPriority+'</span>':'')+'<span>披露 '+esc(date(e.publishedAt))+'</span></div><h3><button class="link" data-event="'+esc(e.id)+'">'+esc(e.title)+'</button></h3>'+(e.demandDirection||e.realizationStage?mdAxisBadges(e):'')+'</div>'}).join('')||empty('暂无事件');
  var tl=(showExt)?navFold('事件时间轴（外部）','近 '+Math.min(15,evs.length)+' 条','','<div class="project-gap">'+tlBody+'</div>',false):'';
  var srcUI='<div class="demand-src-toggle" role="group" aria-label="数据来源范围">'+[['all','全部'],['external','仅外部'],['internal','仅内部']].map(function(o){return'<button class="demand-src'+(src===o[0]?' on':'')+'" data-demandsrc="'+o[0]+'">'+o[1]+'</button>'}).join('')+'</div>';
  var panes={signals:{title:'需求信号',sub:'外部披露中与客户需求方向、推进阶段或龙蟠业务关联相关的记录。',count:dem.length,content:matrix,visible:showExt},customers:{title:'客户内外对照',sub:'按客户汇总需求信号、客户动态与内部督办记录。',count:fusedCount+' / '+fused.length,content:fusionMarkup,visible:true},internal:{title:'内部督办台账',sub:'集团督办清单中与客户、订单、供货或市场相关的经营动作。',count:pmoRel.length+' 条相关',content:'<div class="demand-note">按客户、责任部门、执行状态和下达时间查看集团督办事项；纯内部管理与制度类已折叠。</div><div class="tablewrap"><table class="table"><thead><tr><th>督办编号</th><th>任务 / 要求</th><th>关联客户 · 品类</th><th>责任部门</th><th>执行状态</th><th>下达</th></tr></thead><tbody>'+relRows+'</tbody></table></div>'+(pmoMgmt.length?'<details class="fusion-fold"><summary>纯内部管理与制度类（'+pmoMgmt.length+' 条）</summary><div class="tablewrap"><table class="table"><thead><tr><th>督办编号</th><th>任务 / 要求</th><th>关联客户 · 品类</th><th>责任部门</th><th>执行状态</th><th>下达</th></tr></thead><tbody>'+mgmtRows+'</tbody></table></div></details>':''),visible:showInt},events:{title:'客户动态依据',sub:'近 15 条客户公开动态；完整动态仍在“客户动态”中查看。',count:'近 '+Math.min(15,evs.length)+' / '+evs.length,content:'<div class="demand-event-flow">'+tlBody+'</div>',visible:showExt}};
  var activePane=state.demandSection||'signals';if(!panes[activePane])activePane='signals';
  var navItems=[['signals','01','需求信号',dem.length],['customers','02','客户内外对照',fusedCount+' / '+fused.length],['internal','03','内部督办',pmoRel.length],['events','04','客户动态依据',Math.min(15,evs.length)]];
  var rail=navItems.map(function(item){return '<button class="demand-rail-item '+(activePane===item[0]?'on':'')+'" data-demand-pane="'+item[0]+'" aria-current="'+(activePane===item[0]?'page':'false')+'"><span class="demand-rail-no">'+item[1]+'</span><span class="demand-rail-label">'+item[2]+'<small>'+item[3]+' '+(item[0]==='customers'?'家客户':'条记录')+'</small></span><span class="demand-rail-arrow">↗</span></button>'}).join('');
  var active=panes[activePane];
  app.innerHTML='<section class="demand-hero"><div class="demand-hero-copy"><div class="demand-kicker"><span>客户需求 · 研判工作台</span><i>DEMAND INTELLIGENCE</i></div><h2>把信号放回客户语境</h2><div class="demand-brief">'+buildDemandBrief(demWin,ddRange)+'</div></div><div class="demand-hero-count"><b>'+dem.length+'</b><span>条需求信号</span><small>'+evs.length+' 条客户动态　·　'+pmoRel.length+' 条相关内部督办</small><label class="demand-period">观察周期<select id="demand-days"><option value="7" '+(demandDays===7?'selected':'')+'>近 7 天</option><option value="30" '+(demandDays===30?'selected':'')+'>近 30 天</option><option value="90" '+(demandDays===90?'selected':'')+'>近 90 天</option></select></label></div></section>'+mt+'<div class="demand-source-row"><span>查看范围</span>'+srcUI+'</div><section class="demand-workbench"><nav class="demand-rail" aria-label="需求监控内容视图">'+rail+'</nav><div class="demand-canvas"><header class="demand-canvas-head"><div><div class="demand-canvas-index">视图 / '+String(navItems.findIndex(function(x){return x[0]===activePane})+1).padStart(2,'0')+'</div><h3>'+active.title+'</h3><p>'+active.sub+'</p></div><strong>'+active.count+'</strong></header><div class="demand-canvas-body">'+(active.visible?active.content:'<div class="empty demand-pane-empty">当前范围下没有可显示的该类内容。</div>')+'</div></div></section>';
  app.querySelectorAll('[data-demand-pane]').forEach(function(b){b.addEventListener('click',function(){state.demandSection=b.dataset.demandPane;render()})});
  var btns=app.querySelectorAll('.demand-src-toggle .demand-src');for(var i=0;i<btns.length;i++){btns[i].addEventListener('click',function(){state.demandSrc=this.getAttribute('data-demandsrc');render()})}
  var ddSel=$('demand-days');if(ddSel)ddSel.addEventListener('change',function(){state.demandDays=Number(this.value);render()});
  app.querySelectorAll('[data-event]').forEach(function(b){b.addEventListener('click',function(){var ev=(state.data.events||[]).find(function(x){return x.id===b.dataset.event});if(ev){state.sourceReturn=state.view;state.event=ev.id;state.view='event';render()}})});
}
function manage(){
  var d=state.data,sourcesList=d.sources||[],events=d.events||[],projects=d.projects||[],pending=events.filter(function(e){return e.evidenceStatus!=='verified'}).length;
  var stats='<div class="data-stats"><div><small>观察对象</small><b>'+d.companies.length+'</b></div><div><small>来源记录</small><b>'+sourcesList.length+'</b></div><div><small>事件记录</small><b>'+events.length+'</b></div><div><small>项目记录</small><b>'+projects.length+'</b></div><div><small>待核验事件</small><b>'+pending+'</b></div></div>';
  app.innerHTML='<div class="view-heading"><div><h2>数据管理</h2><p>数据集、来源规模与本机数据文件维护。</p></div><span>'+esc(d.meta&&d.meta.name||state.mode)+'</span></div>'+stats+'<div class="manage-grid"><section class="panel"><div class="head"><h2>当前数据集</h2></div><div class="body"><p><b>'+esc(d.meta&&d.meta.name||'未命名数据集')+'</b></p><p class="muted">记录更新标记：'+esc(date(d.meta&&d.meta.updatedAt))+' · 数据集类型：'+esc(state.mode)+'</p><p class="muted">当前页面提供静态 JSON 数据切换与本机导入/导出；未配置自动采集、来源可用性监控或多人审核发布。</p><p class="muted">未核实关系不会因主体信息已核验而自动变成采购、供货或合作关系。</p></div></section><section class="panel"><div class="head"><h2>导入与导出</h2></div><div class="body"><p>导入 UTF-8 JSON 前会校验字段、关联、日期、单位和来源。导入数据只保存在当前浏览器，不覆盖项目原始文件。</p><div class="actions"><input id="file" type="file" accept="application/json,.json"><button id="download" class="secondary">导出当前数据 JSON</button><button id="clear" class="secondary">清除本机导入</button></div><p id="import-result" role="status" class="muted"></p></div></section></div>';
  $('file').addEventListener('change',function(e){var file=e.target.files[0];if(!file)return;file.text().then(function(t){var imported=JSON.parse(t),errors=CustomerData.validate(imported);if(errors.length){$('import-result').className='error';$('import-result').textContent='导入失败：\n'+errors.join('\n');return}try{localStorage.setItem('customer-intelligence-import-v1',JSON.stringify(imported))}catch(err){$('import-result').className='error';$('import-result').textContent='无法保存到本机浏览器：'+err.message;return}state.data=imported;state.mode='import';$('dataset').value='import';sel.forEach(function(x){$(x).value=''});$('searchbox').value='';updateOptions();$('import-result').className='success';$('import-result').textContent='导入成功并保存至当前浏览器。';}).catch(function(err){$('import-result').className='error';$('import-result').textContent='导入失败：'+err.message})});
  $('download').addEventListener('click',function(){var blob=new Blob([JSON.stringify(state.data,null,2)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='customer-intelligence-data.json';a.click();URL.revokeObjectURL(a.href)});
  $('clear').addEventListener('click',function(){localStorage.removeItem('customer-intelligence-import-v1');$('dataset').value='public';changeDataset('public')})
}

async function changeDataset(mode){$('messages').textContent='';try{var d;if(mode==='import'){var raw=localStorage.getItem('customer-intelligence-import-v1');if(!raw)throw new Error('尚无本机导入数据，请先打开数据管理导入。');d=JSON.parse(raw);var errors=CustomerData.validate(d);if(errors.length)throw new Error(errors.join('；'))}else if(mode==='official'){var response=await fetch('http://127.0.0.1:8899/api/v1/dataset',{cache:'no-store'});if(!response.ok)throw Error('正式数据接口不可用');d=await response.json();var check=CustomerData.validate(d);if(check.length)throw Error(check.join('；'))}else d=await CustomerData.load('customer_intelligence/data/'+(mode==='demo'?'demo':'public')+'.json');if(!(mode==='demo')){try{var _pr=await fetch('customer_intelligence/data/pmo_tasks.json',{cache:'no-store'});if(_pr.ok){var _pd=await _pr.json();_pd=_pd||{};d.pmoTasks=(Array.isArray(_pd["pmo_tasks"])?_pd["pmo_tasks"]:[]);d.pmoMeta=(_pd.meta||null)}else{d.pmoTasks=[];d.pmoMeta=null}}catch(_e){d.pmoTasks=[];d.pmoMeta=null}}else{d.pmoTasks=[];d.pmoMeta=null}state.data=d;state.mode=mode;state.view='home';state.query='';sel.forEach(function(x){$(x).value=''});$('searchbox').value='';updateOptions();applyUrlParams();render()}catch(e){$('messages').textContent=e.message;if($('dataset'))$('dataset').value=state.mode}}
document.querySelector('.hub-nav').addEventListener('click',function(e){var b=e.target.closest('[data-view]');if(!b)return;state.view=b.dataset.view;render()});
function applyUrlParams(){try{var q=new URLSearchParams(location.search);var co=q.get('company');var wantLG=q.get('lgOnly')==='1'||q.get('lgOnly')==='true';var hit=null;if(co)hit=state.data.companies.find(function(c){return c.id===co||c.name===co||c.name.indexOf(co)===0});if(!hit&&wantLG)hit=state.data.companies.find(function(c){return c.name==='LG新能源'})||state.data.companies.find(function(c){return c.name.indexOf('LG')===0});if(hit&&$('company')){$('company').value=hit.id;updateOptions();state.query='';}var v=q.get('view');if(v&&['home','ledger','demand','map'].indexOf(v)>-1)state.view=v;var cat=q.get('category');if(cat)state.ledgerCategory=cat;if(wantLG)state.lgOnly=true;}catch(e){}}sel.forEach(function(id){$(id).addEventListener('change',function(){updateOptions();state.query='';if($('searchbox'))$('searchbox').value=state.query;render()})});$('searchbox').addEventListener('input',function(){state.query=this.value;$('messages').textContent='';render()});$('reset').addEventListener('click',function(){sel.forEach(function(x){$(x).value=''});state.query='';if($('searchbox'))$('searchbox').value='';$('messages').textContent='';updateOptions();render()});document.addEventListener('click',function(e){var el=e.target.closest('[data-customer],[data-event],[data-tab],[data-act],[data-view],[data-sgroup]');if(!el)return;if(el.dataset.customer){state.customer=el.dataset.customer;state.tab='战略与项目';state.view='customer'}else if(el.dataset.event){state.event=el.dataset.event;state.view='event'}else if(el.dataset.tab)state.tab=el.dataset.tab;else if(el.dataset.view)state.view=el.dataset.view;else if(el.dataset.act==='home')state.view='home';else if(el.dataset.act==='graph'){state.view='graph';state.graphBU=state.graphBU||''}render()});window.addEventListener('message',function(ev){var d=ev.data;if(d&&d.type==='customer-intel-drill'&&d.companyId){state.customer=d.companyId;state.tab='战略与项目';state.view='customer';render()}});changeDataset('public');
})();
