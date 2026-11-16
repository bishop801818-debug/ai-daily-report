
        (function(){
            'use strict';
            var PES_COLOR = {'政治':'#c0392b','经济':'#185fa5','社会':'#1d9e75','技术':'#7d3fbf','环境':'#0f6e56','法律':'#c97a1d'};
            var _mnRaf = null;   // 自动滚动帧句柄（模块级，防 tab 切换叠加）
            // 主题标签词表（按优先级匹配标题/摘要，命中即用，未命中则不显示）
            var MN_TOPICS = [
                ['固态电池',['固态电池','全固态','半固态','固电池']],
                ['国际合作',['签署','备忘录','MOU','战略合作','合作协议','达成合作']],
                ['储能',['储能','抽水蓄能','新型储能','电化学储能','独立储能','储能项目','储能电池','储能市场','电网侧储能']],
                ['锂电材料',['磷酸铁锂','正极材料','负极材料','电解液','隔膜','六氟磷酸锂','正极','负极','锂电材料']],
                ['碳酸锂',['碳酸锂','锂矿','锂盐','锂云母','锂精矿']],
                ['电池排产',['排产','装机量','电池产量','动力电池']],
                ['新能源汽车',['新能源汽车','电动车','乘用车','整车','汽车产量','汽车销量','新能源汽车销量','天神之眼','智驾']],
                ['出口贸易',['出口','出口退税','关税','外贸','进口','海外市场']],
                ['充电设施',['充电桩','充电','换电','超充']],
                ['价格行情',['中间价','报价','均价','价格','现货价']],
                ['项目招标',['招标','中标','EPC','项目','签约','合同','公示期']],
                ['产能投资',['扩产','投产','产能','开工建设','投资','产业基金']],
                ['政策发布',['印发','发布','出台','通知','规划','意见','办法','目录','标准']],
                ['金融环境',['银行','净息差','信贷','贷款利率','融资','货币政策','降准','降息']]
            ];
            function deriveTopic(it){
                var hay = it.title || '';
                for(var i=0;i<MN_TOPICS.length;i++){
                    var ws = MN_TOPICS[i][1];
                    for(var j=0;j<ws.length;j++){
                        if(hay.indexOf(ws[j])>=0) return MN_TOPICS[i][0];
                    }
                }
                return '';
            }
            function esc(s){ return (s||'').replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c];}); }
            // 每条新闻标题的可点搜索链接：以标题为关键词搜索(Bing)，用于无原始落地页的快讯。
            // 去掉末尾标点、压空格，避免搜索串过脏；返回 URL(单引号安全，防注入)。
            function srcHref(t){
                var q = String(t||'').replace(/[。.，,！!？?；;：:\s]+/g,' ').trim();
                return "https://www.bing.com/search?q=" + encodeURIComponent(q) + "&mkt=zh-CN";
            }
            // 来源 URL 渲染为可点击超链接（详情弹窗 mnDSrc）；无 url 时退化纯文本
            function srcHtml(url, label){
                if(!url){ return esc(label || ''); }
                url = String(url).trim();
                var txt = label || url;
                return '<a href="'+esc(url)+'" target="_blank" rel="noopener" style="color:#0f6e56;text-decoration:underline">'+esc(txt)+'</a>';
            }
            // 环评标题瘦身(2026-11-13)：削掉"受理公示：XX局关于2026年X月X日对/作出的"等公文引导，
            // 让"公司+项目+产能"置首、滚动时第一眼看到重点。仅前端展示，不改原始抓取数据。
            function slimMiningTitle(t){
                if(!t) return '';
                var s = String(t).replace(/\s+/g,' ').trim();
                s = s.replace(/^(?:已?批准公告|拟?审查|拟?审批|拟?受理|受理|审批)\s*公示[:：]\s*/, '');
                s = s.replace(/^[\u4e00-\u9fa5]{2,16}(?:州|市|县|区|自治区)?生态环境局\s*关于\s*/, '');
                s = s.replace(/^\d{4}年\d{1,2}月\d{1,2}日\s*/, '');
                s = s.replace(/^作出的?\s*/, '');
                s = s.replace(/^(?:关于\s*)?对?\s*/, '');
                return s.trim();
            }
            // 产业链环节映射（2026-11-13）：把"关键词"翻译成产业链位置。
            // 原关键词(锂矿/碳酸锂…)已完整含于标题，展示层零增量；环节标签提供新信息。
            var _CHAIN_MAP = [
                ['上游采矿', ['锂矿','锂云母','锂辉石','锂精矿','锂渣','锂瓷石','钽铌','铌钽']],
                ['盐湖提锂', ['盐湖','提锂']],
                ['锂盐冶炼', ['碳酸锂','氢氧化锂','锂盐','金属锂','氯化锂']],
                ['正极材料', ['磷酸铁锂','正极材料','三元前驱体','锰酸锂','钴酸锂','高镍','磷酸锰铁锂','负极材料','锂电材料','电解液','六氟磷酸锂','隔膜']],
                ['电池储能', ['锂离子电池','动力电池','储能电池','储能项目','电池生产线','锂电池']],
                ['回收利用', ['锂电回收','电池回收','退役电池','锂渣综合利用','锂云母尾矿']],
                ['关联金属', ['镍钴','钴镍','镍氢','硫酸镍','硫酸钴']],
            ];
            function chainStages(kws){
                var out = [];
                (kws||[]).forEach(function(k){
                    for(var i=0;i<_CHAIN_MAP.length;i++){
                        if(_CHAIN_MAP[i][1].indexOf(k) >= 0){
                            if(out.indexOf(_CHAIN_MAP[i][0]) < 0) out.push(_CHAIN_MAP[i][0]);
                            break;
                        }
                    }
                });
                return out;
            }
            // 2026-11-06 需求：时间统一只显示"几月几日"，不含时分、不含"今天"字样
            function fmtDate(ds){
                var m = /(\d{4})-(\d{1,2})-(\d{1,2})/.exec(ds || '');
                if(!m) return ds || '';
                return (+m[2]) + '月' + (+m[3]) + '日';
            }
            function daysChip(d, date){
                if(typeof d==='undefined'||d===null||d<0) return '<span class="mn-days dn">近期</span>';
                var cls = d===0?'d0' : (d===1?'d1' : (d===2?'d2':'dn'));
                // 当天直接显示具体日期(几月几日)，不再用"今天"（用户觉得哪天对不上号）
                var txt = (d===0 ? fmtDate(date) : (d===1?'1天前' : d+'天前'));
                return '<span class="mn-days '+cls+'">'+txt+'</span>';
            }
            function renderItems(items){
                var el = document.getElementById('mnEventList');
                if(!el) return;
                el.innerHTML = '';
                if(!items.length){
                    el.innerHTML = '<div class="mn-hint" style="padding:22px 16px">本周暂无新事件</div>';
                    return;
                }
                items.forEach(function(it){
                    var row = document.createElement('div');
                    row.className = 'mn-item';
                    var pc = PES_COLOR[it.pestel] || '#0f6e56';
                    var urgTxt = ({high:'高影响',medium:'中影响',low:'低影响'}[it.urgency] || '中影响');
                    // 左下角时间：统一显示日期(几月几日)，快讯不再附带时分
                    var stamp = fmtDate(it.date);
                    var topic = deriveTopic(it);
                    row.innerHTML =
                        '<div class="mn-bar" style="background:'+pc+'"></div>'+
                        '<div class="mn-row1">'+daysChip(it.days, it.date)+
                        '<span class="mn-pestel">'+esc(it.pestel||'行业')+'</span>'+
                        '<span class="mn-urgency '+esc(it.urgency)+'">'+urgTxt+'</span>'+
                        '<span class="mn-arrow"></span>'+
                        '</div>'+
                        '<div class="mn-item-title"><a class="mn-srclink" href="'+srcHref(it.title)+'" target="_blank" rel="noopener" title="点击搜索本条新闻来源">'+esc(it.title)+'<span class="mn-srclic">↗</span></a></div>'+
                        '<div class="mn-impact">'+esc(it.impact)+'</div>'+
                        '<div class="mn-foot"><span>'+esc(stamp)+'</span>'+
                        (topic?'<span class="mn-topic">'+esc(topic)+'</span>':'')+'</div>';
                    row.onclick = function(e){ if(e.target && e.target.closest && e.target.closest('a')) return; openDetail(it); };   // a 链接只跳搜索，不打开抽屉
                    el.appendChild(row);
                });
            }
            function openDetail(n){
                var t = document.getElementById('mnDTitle');
                if(!t) return;
                t.textContent = n.title + (n.value ? ('  ' + n.value) : '');
                var band = document.getElementById('mnDBand');
                band.style.background = PES_COLOR[n.pestel] || '#0f6e56';
                // 时间描述：统一显示日期(几月几日)，不含时分
                var when = fmtDate(n.date);
                var topic = deriveTopic(n);
                band.innerHTML = '<span>'+esc(n.pestel)+'</span><span>'+esc(when)+' · '+esc(n.source)+'</span>'+
                                 '<span style="margin-left:auto">'+esc(topic||'')+'</span>';
                var im = document.getElementById('mnDImpact');
                im.className = 'mn-block-text' + (n.urgency==='high' ? ' danger' : (n.urgency==='low' ? ' success' : ''));
                im.textContent = n.impact || '—';
                var al = document.getElementById('mnDActions');
                al.innerHTML = '';
                String(n.action||'').split(/[\n；;]+/).forEach(function(a){
                    a = a.replace(/^\d+[\.、]\s*/,'').trim();
                    if(!a) return;
                    var li = document.createElement('li');
                    li.textContent = a;
                    al.appendChild(li);
                });
                document.getElementById('mnDSrc').innerHTML = esc(n.source) + (n.url ? (' · ' + srcHtml(n.url)) : '');
                document.getElementById('mnDrawer').classList.add('open');
                document.getElementById('mnMask').classList.add('show');
            }
            function closeDetail(){
                var d = document.getElementById('mnDrawer'), m = document.getElementById('mnMask');
                if(d) d.classList.remove('open');
                if(m) m.classList.remove('show');
            }
            window.mnCloseDetail = closeDetail;

            // ========== 上游环评 tab（2026-11-10 新增） ==========
            // 数据源：mining_eia_data.js 的 MINING_ITEMS，锂矿/锂盐上游环评与监管事件
            var MN_TAB = null;   // 'macro' | 'mining'
            function ensureTabBar(){
                var head = document.querySelector('#mnMacroCard .mn-head');
                if(!head) return;
                var hasMining = (typeof MINING_ITEMS !== 'undefined' && MINING_ITEMS.length > 0);
                if(!hasMining) return;   // 无上游环评数据则不显示 tab
                // 标题行已含 mn-title，追加 tab 容器
                var tb = document.getElementById('mnTabBar');
                if(tb) return;
                tb = document.createElement('div');
                tb.id = 'mnTabBar';
                tb.style.cssText = 'display:flex;gap:4px;margin-left:auto;flex-wrap:nowrap;';
                var mk = function(lbl, key){
                    var b = document.createElement('span');
                    b.textContent = lbl;
                    b.style.cssText = 'font-size:11px;padding:2px 8px;border-radius:10px;cursor:pointer;'+
                        'color:#8a96a3;border:1px solid #dfe5e9;white-space:nowrap;';
                    b.onclick = function(){ switchMnTab(key); };
                    tb.appendChild(b);
                    return b;
                };
                var tMacro = mk('宏观', 'macro');
                var tMining = mk('⛏ 环评', 'mining');
                head.appendChild(tb);
                tb._tMacro = tMacro; tb._tMining = tMining;
                // 默认宏观
                MN_TAB = 'macro';
                paintTab();
            }
            function paintTab(){
                var tb = document.getElementById('mnTabBar');
                if(!tb) return;
                var on = 'background:#0f6e56;color:#fff;border-color:#0f6e56;';
                var off = 'background:#fff;color:#8a96a3;border:1px solid #dfe5e9;';
                var tm = tb._tMacro, tn = tb._tMining;
                if(tm) tm.style.cssText = 'font-size:11px;padding:2px 8px;border-radius:10px;cursor:pointer;white-space:nowrap;' + (MN_TAB==='macro'?on:off);
                if(tn) tn.style.cssText = 'font-size:11px;padding:2px 8px;border-radius:10px;cursor:pointer;white-space:nowrap;' + (MN_TAB==='mining'?on:off);
            }
            function switchMnTab(k){
                MN_TAB = k;
                paintTab();
                var listEl = document.getElementById('mnEventList');
                if(!listEl) return;
                if(k === 'macro'){
                    if(typeof MACRO_ITEMS !== 'undefined'){
                        var win = (MACRO_UPDATE && MACRO_UPDATE.filterWindow) || 7;
                        var items = MACRO_ITEMS.slice().sort(function(a,b){ return b.days - a.days; });
                        items = items.filter(function(i){ return i.days <= win; });
                        renderItems(items);
                        startAutoScroll();
                    }
                } else {
                    if(_mnRaf) cancelAnimationFrame(_mnRaf);
                    renderMining();
                    startAutoScroll();   // 环评与宏观同用 mnListWrap 自动滚动
                }
            }
            function renderMining(){
                var el = document.getElementById('mnEventList');
                if(!el) return;
                el.innerHTML = '';
                if(typeof MINING_ITEMS === 'undefined' || !MINING_ITEMS.length){
                    el.innerHTML = '<div class="mn-hint" style="padding:22px 16px">暂无上游环评事件</div>';
                    return;
                }
                var items = MINING_ITEMS.slice().sort(function(a,b){ return (b.pubdate||'').localeCompare(a.pubdate||''); });
                var sigma = { '产能':'c0392b', '风险':'b9770e', '一般':'185fa5' };
                items.forEach(function(it){
                    var row = document.createElement('div');
                    row.className = 'mn-item';
                    var sig = it.signal || '一般';
                    var pc = sigma[sig] || '#185fa5';
                    var stageTxt = it.stage || '';
                    var when = (it.pubdate||'').replace(/-/g,'.');
                    var slimTitle = slimMiningTitle(it.title);
                    var chainChips = chainStages(it.keywords).map(function(s){
                        return '<span class="mn-pestel" style="background:#e6f1fb;color:#185fa5">'+esc(s)+'</span>';
                    }).join('');
                    row.innerHTML =
                        '<div class="mn-bar" style="background:'+pc+'"></div>'+
                        '<div class="mn-row1">'+
                        '<span class="mn-pestel" style="background:#fff3e6;color:#b9770e">'+esc(sig)+'</span>'+
                        '<span class="mn-pestel" style="background:#eaf4ef;color:#0f6e56">'+esc(it.region)+'</span>'+
                        '<span class="mn-pestel" style="background:#eef2f6;color:#4a5560">'+esc(stageTxt)+'</span>'+
                        chainChips+
                        '<span class="mn-arrow"></span></div>'+
                        '<div class="mn-item-title">'+esc(slimTitle)+'</div>'+
                        '<div class="mn-foot"><span>'+esc(when)+'</span>'+
                        '<span class="mn-topic">⛏ 上游环评</span></div>';
                    row.onclick = function(){ openMiningDetail(it); };
                    el.appendChild(row);
                });
                el.style.overflow = 'auto';
            }
            function openMiningDetail(n){
                var t = document.getElementById('mnDTitle');
                if(t) t.textContent = slimMiningTitle(n.title);
                var band = document.getElementById('mnDBand');
                if(band){ band.style.background = '#0f6e56'; band.innerHTML = '<span>上游环评</span><span>'+esc(n.region+' · '+n.stage)+'</span><span style="margin-left:auto">'+esc(n.signal||'')+'</span>'; }
                var im = document.getElementById('mnDImpact');
                if(im){ im.className = 'mn-block-text'; im.textContent = '关键词：' + (n.keywords||[]).join('、') + (n.contentSource ? '　来源：' + n.contentSource : ''); }
                var al = document.getElementById('mnDActions');
                if(al){ al.innerHTML = ''; }
                var src = document.getElementById('mnDSrc');
                if(src){ src.innerHTML = srcHtml(n.url) + (n.contentSource ? ' · '+esc(n.contentSource) : ''); src.style.wordBreak='break-all'; }
                var d = document.getElementById('mnDrawer'), m = document.getElementById('mnMask');
                if(d) d.classList.add('open');
                if(m) m.classList.add('show');
            }

            function boot(){
                var listEl = document.getElementById('mnEventList');
                if(!listEl) return;
                ensureTabBar();
                // 汇率（官方接口实时值，由管道写入 macro_data.js）
                try{
                    var lr = document.getElementById('mnLiveRate');
                    var rateTxt = (MACRO_UPDATE && MACRO_UPDATE.liveRate) ? MACRO_UPDATE.liveRate : '';
                    if(lr){
                        if(rateTxt){
                            lr.innerHTML = '<span class="dot"></span><span class="lr-lab">实时参考</span> ' + esc(rateTxt) + ' · 官方接口';
                        } else {
                            lr.innerHTML = '<span class="dot"></span><span class="lr-lab">实时参考</span> 人民币汇率 暂不可用';
                        }
                    }
                }catch(e){}
                // 事件列表：若默认切到环评 tab 则渲染环评，否则渲染宏观
                if(MN_TAB === 'mining'){
                    renderMining();
                    startAutoScroll();
                    return;
                }
                if(typeof MACRO_ITEMS === 'undefined'){
                    listEl.innerHTML = '<div class="mn-hint" style="padding:22px 16px">宏观要闻数据未加载</div>';
                    return;
                }
                var win = (MACRO_UPDATE && MACRO_UPDATE.filterWindow) || 7;
                var items = MACRO_ITEMS.slice().sort(function(a,b){ return b.days - a.days; });
                items = items.filter(function(i){ return i.days <= win; });
                renderItems(items);
                startAutoScroll();
            }
            // 自动上下滚动：逐条滚动 + 每条停留可读时间，停留时条目完整对齐；悬停/点击暂停
            function startAutoScroll(){
                if(_mnRaf) cancelAnimationFrame(_mnRaf);   // 防 tab 切换叠加滚动
                var wrap = document.getElementById('mnListWrap');
                var list = document.getElementById('mnEventList');
                if(!wrap || !list) return;
                var paused = false;
                var pos = 0;            // 当前滚动位置
                var targetPos = 0;      // 目标位置（某一条的顶边）
                var fromPos = 0;        // 本次滚动的起点
                var startAt = 0;        // 本次滚动的起始时间戳
                var idx = 0;            // 当前条目索引
                var holdUntil = 0;      // 停留截止时间戳
                var dwelling = false;   // 是否处于停留阶段
                var HOLD = 3400;        // 每条停留时长(ms)
                var TRANSIT = 800;      // 每条滚动耗时(ms)——固定时长，不论距离，保证节奏一致

                function canScroll(){
                    return list.scrollHeight > wrap.clientHeight + 4;
                }
                // 元素相对列表的偏移（用于定位滚动目标）
                function topOf(el){
                    return el.offsetTop - list.offsetTop;
                }
                // 遮罩仅在滚动中显示，停留时隐藏（避免边缘文字被渐变"吃掉"）
                function setScrolling(on){
                    if(wrap.classList.contains('mn-scrolling') === on) return;
                    wrap.classList.toggle('mn-scrolling', on);
                }
                // 缓动：ease-out，尾段柔和停稳
                function ease(t){
                    return 1 - Math.pow(1 - t, 3);
                }
                function step(){
                    if(!paused){
                        var rows = list.querySelectorAll('.mn-item');
                        var max = list.scrollHeight - wrap.clientHeight;
                        if(rows.length && max > 0){
                            var now = Date.now();
                            if(dwelling){
                                // 停留阶段：完全不动，等 HOLD 结束
                                if(now >= holdUntil){
                                    dwelling = false;
                                    idx = (idx + 1) % rows.length;          // 下一条
                                    var next = topOf(rows[idx]);
                                    if(next > max){
                                        // 已到末尾：淡出后瞬时回到顶部（换页观感）
                                        setScrolling(false);
                                        wrap.scrollTop = 0;
                                        pos = 0;
                                        idx = 0;
                                        targetPos = topOf(rows[0]);
                                        setTimeout(function(){ setScrolling(true); }, 260);
                                    }else{
                                        fromPos = pos;
                                        targetPos = next;
                                        startAt = now;
                                        setScrolling(true);
                                    }
                                }
                            }else{
                                // 按时间插值推进：固定 TRANSIT 毫秒滚完一条，与条目高度无关
                                var t = Math.min(1, (now - startAt) / TRANSIT);
                                pos = fromPos + (targetPos - fromPos) * ease(t);
                                wrap.scrollTop = pos;
                                if(t >= 1){
                                    // 已到位：进入停留阶段，遮罩淡出
                                    pos = targetPos;
                                    wrap.scrollTop = pos;
                                    dwelling = true;
                                    holdUntil = now + HOLD;
                                    setScrolling(false);
                                }
                            }
                        }
                    }
                    _mnRaf = requestAnimationFrame(step);
                }
                if(!canScroll()) return;                     // 内容不满一屏则不滚动
                var r0 = list.querySelectorAll('.mn-item');
                targetPos = r0.length ? Math.min(topOf(r0[0]), list.scrollHeight - wrap.clientHeight) : 0;
                fromPos = 0;
                startAt = Date.now();
                dwelling = true;                              // 先让第一条完整停留
                holdUntil = Date.now() + HOLD;
                _mnRaf = requestAnimationFrame(step);
                wrap.addEventListener('mouseenter', function(){ paused = true; });
                wrap.addEventListener('mouseleave', function(){ paused = false; });
                wrap.addEventListener('click', function(){
                    paused = true;
                    setTimeout(function(){ paused = false; }, 8000);   // 点击后暂停8s再看
                });
                // 遮罩仅在可滚动时显示
                var ft = wrap.querySelector('.mn-fade-top'), fb = wrap.querySelector('.mn-fade-bottom');
                if(ft) ft.style.opacity = 1;
                if(fb) fb.style.opacity = 1;
            }
            if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
            else boot();
        })();
        