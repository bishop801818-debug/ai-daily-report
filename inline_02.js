
// ==== 方案B 行情监控 v2 ====
(function(){
  "use strict";
  // ------- 品种配置（数据源与中台 index_v3 一致） -------
  // url/priceKey 对应各 JSON 中历史序列的取值字段
  const PRODUCTS = [
    { key:'lc_futures', subcat:'lfp', name:'碳酸锂期货',   cat:'lithium',  url:'reports/lc_futures_history.json',          histPath:['history'],        priceKey:'close',   unit:'元/吨',   source:'广期所', freq:'期货·实时' },
    { key:'lc_battery', subcat:'lfp', name:'电池级碳酸锂', cat:'lithium',  url:'data/carbonate_spot_price_merged.json',    histPath:['data','battery_grade'], priceKey:'price', unit:'元/吨', source:'金投/行业库', freq:'现货·日更' },
    { key:'lc_industrial', subcat:'lfp', name:'工业级碳酸锂', cat:'lithium', url:'data/carbonate_spot_price_merged.json',  histPath:['data','industrial_grade'], priceKey:'price', unit:'元/吨', source:'行业库', freq:'现货·日更' },
    { key:'lfp_power', subcat:'lfp', name:'磷酸铁锂(动力型)', cat:'lithium', url:'reports/lfp_power_history.json',        histPath:['history'],        priceKey:'close',   unit:'元/吨',   source:'Mysteel', freq:'日更' },
    { key:'lfp_storage', subcat:'lfp', name:'磷酸铁锂(储能型)', cat:'lithium', url:'reports/lfp_storage_history.json',    histPath:['history'],        priceKey:'close',   unit:'元/吨',   source:'Mysteel', freq:'日更' },
    { key:'iron_phosphate', subcat:'lfp', name:'磷酸铁',    cat:'lithium',  url:'reports/iron_phosphate_history.json',     histPath:['history'],        priceKey:'close',   unit:'元/吨',   source:'Mysteel', freq:'日更' },
    { key:'spodumene', subcat:'lfp', name:'锂辉石精矿',    cat:'lithium',  url:'data/lithium_ore_price_history.json',     histPath:['history'],        priceKey:'avg_price', unit:'元/吨', source:'SMM', freq:'日更' },
    { key:'lepidolite', subcat:'lfp', name:'锂云母精矿',   cat:'lithium',  url:'data/lepidolite_price_history.json',      histPath:['history'],        priceKey:'avg_price', unit:'元/吨', source:'SMM', freq:'日更' },
    { key:'electrolyte_lfp_power', subcat:'electrolyte',  name:'电解液·磷酸铁锂动力', cat:'lithium', url:'reports/electrolyte_lfp_power_history.json', histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'electrolyte_ternary_power', subcat:'electrolyte', name:'电解液·三元动力', cat:'lithium', url:'reports/electrolyte_ternary_power_history.json', histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'lifsi', subcat:'electrolyte',  name:'LiFSI',    cat:'lithium', url:'reports/lifsi_history.json',  histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'dmc_solvent', subcat:'electrolyte', name:'溶剂DMC', cat:'lithium', url:'reports/dmc_solvent_history.json', histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'electrolyte_lfp_storage', subcat:'electrolyte', name:'电解液·磷酸铁锂储能', cat:'lithium', url:'reports/electrolyte_lfp_storage_history.json', histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'vc', subcat:'electrolyte',  name:'添加剂VC',    cat:'lithium', url:'reports/vc_history.json',  histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'fec', subcat:'electrolyte',  name:'添加剂FEC',   cat:'lithium', url:'reports/fec_history.json', histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'ec_solvent', subcat:'electrolyte', name:'溶剂EC', cat:'lithium', url:'reports/ec_solvent_history.json', histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'emc_solvent', subcat:'electrolyte', name:'溶剂EMC', cat:'lithium', url:'reports/emc_solvent_history.json', histPath:['history'], priceKey:'close', unit:'元/吨', source:'SMM', freq:'现货·日更' },
    { key:'rc_lfp_black_powder', subcat:'recycle', name:'磷酸铁锂黑粉', cat:'lithium', url:'reports/rc_lfp_black_powder_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_ternary_black_powder', subcat:'recycle', name:'三元黑粉', cat:'lithium', url:'reports/rc_ternary_black_powder_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_lfp_scrap_battery', subcat:'recycle', name:'废旧磷酸铁锂电', cat:'lithium', url:'reports/rc_lfp_scrap_battery_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_ternary_pack', subcat:'recycle', name:'三元电池包', cat:'lithium', url:'reports/rc_ternary_pack_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_ternary_scrap', subcat:'recycle', name:'三元废料', cat:'lithium', url:'reports/rc_ternary_scrap_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_lfp_pos_power', subcat:'recycle', name:'磷酸铁锂动力正极片', cat:'lithium', url:'reports/rc_lfp_pos_power_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_lfp_pos_storage', subcat:'recycle', name:'磷酸铁锂储能正极片', cat:'lithium', url:'reports/rc_lfp_pos_storage_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_cobalt_pack', subcat:'recycle', name:'钴酸锂电池包', cat:'lithium', url:'reports/rc_cobalt_pack_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_ternary_softpack', subcat:'recycle', name:'三元软包电池包', cat:'lithium', url:'reports/rc_ternary_softpack_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_al_powder', subcat:'recycle', name:'铝粉', cat:'lithium', url:'reports/rc_al_powder_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_cu_powder', subcat:'recycle', name:'铜粉', cat:'lithium', url:'reports/rc_cu_powder_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'pt',     name:'铂期货主力',      cat:'metal',     url:'reports/pt_futures_history.json',         histPath:['history'],        priceKey:'close',   unit:'元/克',   source:'东方财富', freq:'期货' },
    { key:'pd',     name:'钯期货主力',      cat:'metal',     url:'reports/pd_futures_history.json',         histPath:['history'],        priceKey:'close',   unit:'元/克',   source:'东方财富', freq:'期货' },
    { key:'iron_ore', name:'铁矿石主连',    cat:'metal',     url:'reports/i_futures_history.json',          histPath:['history'],        priceKey:'close',   unit:'元/吨',   source:'大商所', freq:'期货' },
    { key:'wti',    name:'WTI原油',        cat:'chemical',  url:'reports/wti_history.json',                 histPath:['history'],        priceKey:'close',   unit:'美元/桶', source:'东方财富', freq:'期货' },
    { key:'urea',   name:'尿素',           cat:'chemical',  url:'reports/ur_history.json',                  histPath:['history'],        priceKey:'close',   unit:'元/吨',   source:'郑商所', freq:'期货' },
    { key:'eg',     name:'乙二醇',         cat:'chemical',  url:'reports/eg_futures_history.json',          histPath:['history'],        priceKey:'close',   unit:'元/吨',   source:'大商所', freq:'期货' }
  ];

  // ------- 状态 -------
  const state = {
    series:{},      // key -> {dates:[], values:[], latestPrc, prevPrc, dayPct, updateTime, source, name, unit, cat}
    selected: new Set(),
    cmp: new Set(),
    sort:'default',
    customRange:null,
    range:'ytd',
    cat:'lithium',
    openSubs: new Set(['lfp']),
    focusKey:'lc_futures',
    compareChart:null,
    detailChart:null,
    detailKey:null,
    palette: {}
  };
  const PALETTE = ['#185FA5','#1E9E4A','#D85A30','#7F77DD','#D4537E','#639922','#854F0B','#0F6E56','#378ADD','#993C1D','#534AB7','#1D9E75','#3B6D11','#72243E'];

  const $ = (id)=>document.getElementById(id);

  function pathGet(obj, arr){
    let v = obj;
    for(const k of arr){ if(v == null) return null; v = v[k]; }
    return v;
  }
  function num(v){ const n = parseFloat(v); return isFinite(n) ? n : null; }

  // ------- 加载所有品种 -------
  async function loadAll(){
    const timestamp = Date.now();
    const results = await Promise.allSettled(
      PRODUCTS.map(p => fetch(p.url + '?t=' + timestamp).then(r => { if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }))
    );
    PRODUCTS.forEach((p, i) => {
      const r = results[i];
      let hist = [], updateTime = '';
      if(r.status === 'fulfilled'){
        const d = r.value;
        hist = pathGet(d, p.histPath) || [];
        updateTime = d.update_time || d.source_update_time || '';
      }
      const rows = [];
      for(const h of hist){
        const date = h.date || h.日期;
        const price = num(h[p.priceKey]);
        if(date && price != null) rows.push({date, price});
      }
      rows.sort((a,b)=> a.date < b.date ? -1 : 1);
      if(rows.length < 2){
        state.series[p.key] = { p, dates:[], values:[], latestPrc:null, prevPrc:null, dayPct:0, updateTime, ok:false };
        return;
      }
      const last = rows[rows.length-1];
      const prev = rows[rows.length-2];
      const dayPct = prev.price>0 ? (last.price-prev.price)/prev.price*100 : 0;
      state.series[p.key] = {
        p,
        dates: rows.map(x=>x.date),
        values: rows.map(x=>x.price),
        latestPrc: last.price, prevPrc: prev.price,
        dayPct, updateTime, ok:true
      };
      // 配色
      state.palette[p.key] = PALETTE[i % PALETTE.length];
    });

    // 页面 meta
    const times = Object.values(state.series).map(s=>s.updateTime).filter(Boolean);
    const maxT = times.sort().pop() || '';
    if(maxT) $('pageMeta').textContent = '最后更新：' + maxT.slice(0,16).replace('T',' ');
    renderCards();
    renderCompare();
  }

  // ------- ① 速览卡 -------
  function fmtPrice(v, unit){
    if(v == null) return '--';
    if(v >= 10000) return v.toLocaleString('zh-CN',{maximumFractionDigits:0}) + ' ' + unit;
    if(v >= 100) return v.toLocaleString('zh-CN',{maximumFractionDigits:1}) + ' ' + unit;
    return v.toFixed(2) + ' ' + unit;
  }
  function pctClass(v){ return v>0.0001?'up':(v<-0.0001?'down':'flat'); }
  function pctTxt(v){ return (v>=0?'+':'') + v.toFixed(2) + '%'; }

  function renderCards(){
    const strip = $('cardStrip');
    const cat = state.cat;
    const list = PRODUCTS.filter(p => cat==='all' || p.cat===cat);
    if(list.length===0){ strip.innerHTML='<div class="loading">该分类暂无品种</div>'; return; }
    const SUB_NAMES = {lfp:'磷酸铁锂', electrolyte:'电解液', recycle:'回收'};
    const cardHtml = (p, rank) => {
      const s = state.series[p.key];
      const ok = s && s.ok;
      const priceTxt = ok ? fmtPrice(s.latestPrc, '') : '--';
      const unitS = ok ? '<span style="font-size:12px;">' + (p.unit||'') + '</span>' : '';
      const lastDate = ok && s.dates.length ? s.dates[s.dates.length-1] : '';
      const pct = ok ? s.dayPct : 0;
      const pc = pctClass(pct);
      const sel = state.selected.has(p.key);
      const chip = (p.subcat && SUB_NAMES[p.subcat]) || {lithium:'锂电',metal:'有色',chemical:'化工'}[p.cat];
      const sInfo = ok? staleInfo(staleDays(s)) : null;
      let rHas=false, rHi=null, rLo=null, rPct=0;
      if(ok){
        const rows = s.dates.map((dd,i)=>({date:dd, price:s.values[i]}));
        const cut = cutYtd(rows);
        if(cut.length){
          rHas=true; let hi=-Infinity, lo=Infinity;
          for(const r of cut){ if(r.price>hi)hi=r.price; if(r.price<lo)lo=r.price; }
          rHi=hi; rLo=lo;
          const b0=cut[0].price, b1=cut[cut.length-1].price;
          rPct = (b0>0 && cut.length>1) ? (b1/b0-1)*100 : 0;
        }
      }

      const RNAME = '年内行情';
      return '<div class="quote-card ' + (sel?'selected':'') + '" data-key="' + p.key + '">' +
        '<span class="cat-chip">' + chip + '</span>' +
        '<span class="card-actions">' +
        '<button data-act="chart" title="在下方查看走势">走势</button>' +
        '<button data-act="detail" title="查看详情">详情</button>' +
        '<button data-act="cmp" title="加入对比">对比</button>' +
        '</span>' +
        '<div class="name">' + p.name + (rank==='hi'?'<span class="rank-tag hi">强</span>':rank==='lo'?'<span class="rank-tag lo">弱</span>':'')  + '</div>' +
        '<div class="price-line">' +
          '<div class="price-main">' +
            '<div class="price ' + (ok?pc:'') + '">' + priceTxt + ' ' + unitS + '</div>' +
            '<div class="pct ' + (ok?pc:'flat') + '">' + (ok?pctTxt(pct):'无数据') + '</div>' +
          '</div>' +
          (ok && lastDate ? '<div class="price-date">' + lastDate + '</div>' : '') +
        '</div>' +
        (sInfo? '<div class="stale-badge '+sInfo.lv+'">'+sInfo.txt+'</div>' : '') +
        (rHas
          ? '<div class="range">' +
              '<div class="r-item"><span>' + RNAME + '最高</span><b>' + fmtPrice(rHi,'') + '</b></div>' +
              '<div class="r-item"><span>' + RNAME + '最低</span><b>' + fmtPrice(rLo,'') + '</b></div>' +
              '<div class="r-item"><span>' + RNAME + '涨跌</span><b class="' + pctClass(rPct) + '">' + pctTxt(rPct) + '</b></div>' +
            '</div>'
          : '') +
      '</div>';
    };
    const sorter = arr=>{
      if(state.sort==='default') return arr;
      const sk=a=>{ const s=state.series[a.key]; if(!s||!s.ok) return -Infinity; if(state.sort==='day') return s.dayPct; if(state.sort==='ytd'){ const c=cutYtd(s.dates.map((dd,i)=>({date:dd,price:s.values[i]}))); return c.length>1?(c[c.length-1].price/c[0].price-1)*100:-Infinity; } return 0; };
      return arr.slice().sort((a,b)=>sk(b)-sk(a));
    };
    const rankFor=(i,len)=> state.sort!=='default' ? (i===0?'hi':(i===len-1&&len>1?'lo':'')) : '';
    let html = '';
    if(cat==='lithium'){
      ['lfp','electrolyte','recycle'].forEach(g => {
        const gItems = sorter(list.filter(p => p.subcat===g));
        if(gItems.length){
          const open = state.openSubs.has(g);
          html +=
            '<div class="subgroup-head' + (open?' open':'') + '" data-g="'+g+'"><span class="gname">' + (SUB_NAMES[g]||g) + '</span><span class="cnt">' + gItems.length + '个</span><span class="arrow">\u25b8</span></div>' +
            '<div class="subgroup-body' + (open?' open':'') + '" data-g="'+g+'">' + gItems.map((p,i)=>cardHtml(p, rankFor(i,gItems.length))).join('') + '</div>';
        }
      });
    } else {
      const s2 = sorter(list);
      html = s2.map((p,i)=>cardHtml(p, rankFor(i,s2.length))).join('');
    }
    strip.innerHTML = html;
    strip.querySelectorAll('.subgroup-head').forEach(h => {
      h.addEventListener('click', () => {
        const g = h.dataset.g;
        const body = strip.querySelector('.subgroup-body[data-g="'+g+'"]');
        const open = body.classList.toggle('open');
        h.classList.toggle('open', open);
        if(open) state.openSubs.add(g); else state.openSubs.delete(g);
        renderCompare();
      });
    });

    // 点击行为：单击 = 选中/取消(对比)；建议把“详情”放第二次点击或直接点图表
    strip.querySelectorAll('.quote-card').forEach(card => {
      card.addEventListener('click', () => {
        const key = card.dataset.key;
        state.focusKey = key;
        state.selected = new Set([key]);
        strip.querySelectorAll('.quote-card').forEach(c=>c.classList.toggle('selected', c.dataset.key===key));
        renderCompare();
      });
      card.addEventListener('dblclick', () => {
        showDetail(card.dataset.key);
      });

      card.addEventListener('mouseenter', ()=>showTip(card, card.dataset.key));
      card.addEventListener('mouseleave', hideTip);
      card.querySelectorAll('[data-act]').forEach(btn=>{
        btn.addEventListener('click', (e)=>{
          e.stopPropagation();
          const k = card.dataset.key;
          if(btn.dataset.act==='detail'){ showDetail(k); }
          else if(btn.dataset.act==='cmp'){ toggleCmp(k); }
          else { focusCard(k); }
        });
      });
    });
  }

  function staleDays(s){
    if(!s || !s.dates || !s.dates.length) return 0;
    const last = new Date(s.dates[s.dates.length-1]).getTime();
    const days = Math.floor((Date.now()-last)/86400000);
    return Math.max(0, days);
  }
  function staleInfo(days){
    if(days>30) return {lv:'s3', txt:'已停更 '+days+' 天'};
    if(days>7)  return {lv:'s2', txt:days+' 天未更新'};
    return null;
  }

  // 卡片区间统计固定为「年内」：当前年份1月1日至今（与大图区间解耦）
  function cutYtd(rows){
    const y = new Date().getFullYear();
    const i = rows.findIndex(r=> r.date >= (y+'-01-01'));
    return i<0 ? [] : rows.slice(i);
  }

  // ------- ② 总览对比（归一化累积涨跌幅） -------
  function rangeCut(rows){
    // rows: sorted [{date,price}]
    const now = rows.length? new Date(rows[rows.length-1].date).getTime() : 0;
    const days = { '3m':90, '1m':30, '1w':7 };
    const range = state.range;
    if(range==='hist'){ return rows; }
    if(range==='ytd'){
      const y = new Date().getFullYear();
      const i = rows.findIndex(r=> r.date >= (y+'-01-01'));
      return i<0 ? [] : rows.slice(i);
    }
    const d = days[range];
    if(d==null){ return rows; }
    const cutoff = now - d*86400000;
    const i = rows.findIndex(r => new Date(r.date).getTime() >= cutoff);
    return i<0 ? rows : rows.slice(i);
  }

    // ------- 悬浮卡片 / 快捷按钮 -------
  let tipEl = null;
  function ensureTip(){
    if(tipEl) return tipEl;
    tipEl = document.createElement('div');
    tipEl.className = 'quote-tip';
    tipEl.innerHTML =
      '<div class="tip-head"><span class="tip-name"></span><span class="tip-pct"></span></div>' +
      '<div class="tip-price"></div>' +
      '<div class="tip-row"><span>数据来源</span><b class="tip-src"></b></div>' +
      '<div class="tip-row"><span>更新频率</span><b class="tip-freq"></b></div>' +
      '<div class="tip-row"><span>更新时间</span><b class="tip-time"></b></div>' +
      '<div class="tip-row"><span>数据点数</span><b class="tip-n"></b></div>' +
      '<canvas class="tip-spark" width="212" height="44"></canvas>';
    document.body.appendChild(tipEl);
    return tipEl;
  }
  function drawSpark(cv, s){
    const c = cv.getContext('2d');
    const w = cv.width, h = cv.height;
    c.clearRect(0,0,w,h);
    if(!s || !s.ok || s.values.length < 2) return;
    const step = Math.max(2, Math.floor(s.values.length/120));
    const arr = s.values.filter((_,i)=> i%step===0).slice(-120);
    if(arr.length < 2) return;
    const min = Math.min.apply(null,arr), max = Math.max.apply(null,arr), span=(max-min)||1;
    c.strokeStyle = (s.p && state.palette[s.p.key]) || '#185FA5';
    c.lineWidth = 1.5;
    c.beginPath();
    arr.forEach((v,i)=>{
      const x = i/(arr.length-1)*w;
      const y = h-4 - (v-min)/span*(h-8);
      if(i===0) c.moveTo(x,y); else c.lineTo(x,y);
    });
    c.stroke();
  }
  function showTip(card, key){
    const tip = ensureTip();
    const s = state.series[key];
    if(!s){ tip.style.display='none'; return; }
    const p = s.p || {};
    tip.querySelector('.tip-name').textContent = p.name || key;
    const pcEl = tip.querySelector('.tip-pct');
    pcEl.textContent = s.ok ? pctTxt(s.dayPct) : '--';
    pcEl.className = 'tip-pct ' + (s.ok ? pctClass(s.dayPct) : 'flat');
    tip.querySelector('.tip-price').textContent = s.ok ? fmtPrice(s.latestPrc, p.unit) : '无数据';
    tip.querySelector('.tip-src').textContent = p.source || '--';
    tip.querySelector('.tip-freq').textContent = p.freq || '--';
    tip.querySelector('.tip-time').textContent = (s.updateTime||'').slice(0,16).replace('T',' ') || '--';
    tip.querySelector('.tip-n').textContent = s.dates ? s.dates.length + ' 个' : '--';
    drawSpark(tip.querySelector('.tip-spark'), s);
    tip.style.display = 'block';
    const r = card.getBoundingClientRect();
    const tw = tip.offsetWidth || 240, th = tip.offsetHeight || 200;
    let left = r.right + 10, top = r.top;
    if(left + tw > window.innerWidth - 8) left = r.left - tw - 10;
    if(left < 8) left = 8;
    if(top + th > window.innerHeight - 8) top = window.innerHeight - th - 8;
    if(top < 8) top = 8;
    tip.style.left = left + 'px';
    tip.style.top = top + 'px';
  }
  function hideTip(){ if(tipEl) tipEl.style.display = 'none'; }
  function focusCard(key){
    state.focusKey = key;
    state.customRange = null;
    state.selected = new Set([key]);
    document.querySelectorAll('#cardStrip .quote-card').forEach(c=>c.classList.toggle('selected', c.dataset.key===key));
    renderCompare();
  }
  function showPh(msg){ const el=$('comparePh'); if(el){ el.style.display='flex'; if(msg) el.textContent=msg; } }
  function hidePh(){ const el=$('comparePh'); if(el) el.style.display='none'; }





  // ------- 品种走势图拖拽选框：展示区间涨跌幅 -------
  let drag={on:false,x0:0,x1:0};
  const rangeSelPlugin={ id:'rangeSel', beforeDatasetsDraw(chart){ if(!drag.on) return; const ctx=chart.ctx, {top,bottom}=chart.chartArea; const x0=Math.min(drag.x0,drag.x1), x1=Math.max(drag.x0,drag.x1); ctx.save(); ctx.fillStyle='rgba(37,99,235,0.10)'; ctx.strokeStyle='rgba(37,99,235,0.75)'; ctx.lineWidth=1; ctx.beginPath(); ctx.rect(x0,top,x1-x0,bottom-top); ctx.fill(); ctx.stroke(); ctx.restore(); } };
  function hideRangeTag(){ const t=document.getElementById('rangeTag'); if(t) t.style.display='none'; }
  function showRangeStat(i0,i1){
    const chart=state.compareChart; if(!chart||!chart.data||!chart.data.labels) return;
    const L=chart.data.labels, D=(chart.data.datasets&&chart.data.datasets[0])?chart.data.datasets[0].data:null;
    if(!L||!L.length||!D) return;
    let a=Math.max(0,Math.round(i0)), b=Math.min(L.length-1,Math.round(i1));
    if(a>b){const t=a;a=b;b=t;}
    if(b-a<1) return;
    const v0=D[a], v1=D[b];
    if(v0==null||v1==null||v0===0) return;
    const pct=(v1/v0-1)*100;
    const cls=pct>=0?'up':'down';
    const tag=document.getElementById('rangeTag'); if(!tag) return;
    tag.innerHTML=(L[a]||'')+' → '+(L[b]||'')+'　区间涨跌幅：<span class="'+cls+'">'+(pct>=0?'+':'')+pct.toFixed(2)+'%</span>'+
      '<button class="rt-apply" id="rtApply" type="button">作为大图区间</button><button class="rt-clear" id="rtClear" type="button">清除</button>';
    tag.style.display='block';
    const ap=tag.querySelector('#rtApply'), cl=tag.querySelector('#rtClear');
    if(ap) ap.addEventListener('click', ev=>{ ev.stopPropagation(); state.customRange=[L[a],L[b]]; hideRangeTag(); renderCompare(); });
    if(cl) cl.addEventListener('click', ev=>{ ev.stopPropagation(); state.customRange=null; hideRangeTag(); renderCompare(); });
  }
  function initRangeSelect(){
    const cv=document.getElementById('compareChart'); if(!cv) return;
    cv.addEventListener('mousedown', ev=>{
      if(ev.button!==0) return;
      const r=cv.getBoundingClientRect();
      drag.on=true; drag.x0=ev.clientX-r.left; drag.x1=ev.clientX-r.left;
      if(state.compareChart) state.compareChart.update();
      ev.preventDefault();
    });
    window.addEventListener('mousemove', ev=>{
      if(!drag.on) return;
      const r=cv.getBoundingClientRect();
      drag.x1=ev.clientX-r.left;
      if(state.compareChart) state.compareChart.draw();
    });
    window.addEventListener('mouseup', ev=>{
      if(!drag.on) return;
      const chart=state.compareChart;
      let i0=null, i1=null;
      if(chart && chart.scales && chart.scales.x){
        try{ i0=chart.scales.x.getValueForPixel(drag.x0); i1=chart.scales.x.getValueForPixel(drag.x1); }catch(e){}
      }
      drag.on=false;
      if(chart) chart.update();
      if(i0!=null && i1!=null) showRangeStat(i0,i1); else hideRangeTag();
    });
  }

  function renderCompare(){
    hideRangeTag();
    const keys = PRODUCTS.filter(p=>p.cat===state.cat && (state.cat!=='lithium' || state.openSubs.has(p.subcat))).map(p=>p.key).filter(k=>state.series[k]&&state.series[k].ok);
    const ctx=$('compareChart').getContext('2d');
    if(keys.length===0){
      if(state.compareChart) state.compareChart.destroy();
      state.compareChart = new Chart(ctx, {type:'line',data:{labels:[],datasets:[]},options:{plugins:{legend:{display:false}},scales:{x:{display:false}}}});
      $('focusSelect').innerHTML='';
      showPh('暂无数据或加载中…');
      return;
    }
    if(!state.focusKey || keys.indexOf(state.focusKey)<0) state.focusKey = keys[0];
    const sel = $('focusSelect');
    sel.innerHTML = keys.map(k=>{
      const p = state.series[k] && state.series[k].p;
      return '<option value="'+k+'"' + (k===state.focusKey?' selected':'') + '>' + (p?p.name:k) + '</option>';
    }).join('');
    const cmpKeys = [...state.cmp].filter(k=>state.series[k]&&state.series[k].ok);
    if(cmpKeys.length>=2){ renderCompareMulti(cmpKeys); return; }
    if(cmpKeys.length===1) state.focusKey = cmpKeys[0];
    const key = state.focusKey;
    const s = state.series[key];
    if(state.compareChart) state.compareChart.destroy();
    updateCmpBar(cmpKeys);
    if(!s || !s.ok){
      state.compareChart = new Chart(ctx,{type:'line',data:{labels:[],datasets:[]},options:{plugins:{legend:{display:false}},scales:{x:{display:false}}}});
      showPh('暂无数据或加载中…');
      return;
    }
    const all = s.dates.map((d,i)=>({date:d,price:s.values[i]}));
    let cut = rangeCut(all);
    if(state.customRange && state.customRange.length===2){
      cut = cut.filter(r=> r.date>=state.customRange[0] && r.date<=state.customRange[1]);
    }
    const labels = cut.map(r=>r.date);
    const vals = cut.map(r=>r.price);
    const base = cut.length? cut[0].price : 0;
    const last = cut.length? cut[cut.length-1].price : 0;
    const pct = (base>0 && cut.length>1) ? (last/base-1)*100 : 0;
    hidePh();
    const stEl=document.getElementById('staleTag');
    if(stEl){ const st=staleInfo(staleDays(s)); stEl.textContent=st?st.txt:''; stEl.style.display=st?'block':'none'; stEl.className='stale-tag'+(st?' '+st.lv:''); const cb=stEl.closest('.chart-box'); if(cb) cb.classList.toggle('has-stale', !!st); }
    state.compareChart = new Chart(ctx,{
      type:'line',
      data:{ labels:labels, datasets:[{
        label: s.p.name + '  ' + pctTxt(pct),
        data: vals,
        borderColor: state.palette[key], backgroundColor: state.palette[key]+'22',
        borderWidth: 2, pointRadius: 0, pointHoverRadius:7, pointHoverBorderWidth:2, pointHoverBackgroundColor:state.palette[key], tension:.25, fill:false
      }]},
      options:{
        responsive:true, maintainAspectRatio:false,
        layout:{ padding:{ bottom: cmpKeys.length? 22 : 0 } },
        interaction:{ mode:'index', intersect:false }, plugins:{ legend:{display:false}, tooltip:{ intersect:false, mode:'index', callbacks:{ title:(arr)=>{ return '日期：'+(labels[arr[0].dataIndex]||''); }, label:(c)=>{ const i=c.dataIndex, v=c.parsed.y; const unit=s.p.unit||''; const prev=i>0?c.dataset.data[i-1]:null; let chg='较前一日：--'; if(prev!=null&&prev!==0){ const pct=(v/prev-1)*100; chg='较前一日：'+(pct>0?'+':'')+pct.toFixed(2)+'%'; } return ['价格：'+v.toLocaleString()+' '+unit, chg]; } } } },
        scales:{
          x:{ grid:{display:false}, ticks:{ maxTicksLimit:8, font:{size:11}, color:'#6b7683' } },
          y:{ grid:{color:'#eef1f4'}, ticks:{ font:{size:11}, color:'#6b7683' } }
        }
      }
    });
  }
  function updateCmpBar(cmpKeys){
    const bar=document.getElementById('cmpBar');
    const ex=document.getElementById('cmpExit');
    if(ex) ex.style.display = cmpKeys.length ? 'inline-flex' : 'none';
    if(!bar) return;
    if(!cmpKeys.length){ bar.style.display='none'; return; }
    bar.style.display='flex';
    const names = cmpKeys.map(k=>state.series[k]?state.series[k].p.name:k);
    const lbl = cmpKeys.length>=2
      ? '对比：'+names.join(' / ')+'（缺口按前值延续）'
      : '已对比：'+names[0]+'（再选 1 个品种开始叠加）';
    bar.innerHTML='<span class="cmp-lbl">'+lbl+'</span><button class="cmp-clear" id="cmpClear" type="button">清除对比</button>';
    const cc=bar.querySelector('#cmpClear'); if(cc) cc.addEventListener('click', clearCmp);
  }
  function renderCompareMulti(cmpKeys){
    hidePh();
    const series = cmpKeys.map(k=>{
      const s = state.series[k];
      const cut = rangeCut(s.dates.map((d,i)=>({date:d, price:s.values[i]})));
      return { key:k, s, dates:cut.map(r=>r.date), vals:cut.map(r=>r.price) };
    });
    const set = new Set();
    series.forEach(x=>x.dates.forEach(d=>set.add(d)));
    const xAll = Array.from(set).sort();
    const datasets = series.map(x=>{
      const map = new Map();
      x.dates.forEach((d,i)=>map.set(d, x.vals[i]));
      let base = null;
      for(const d of xAll){ if(map.has(d)){ base=map.get(d); break; } }
      // 缺失日期沿用最近一次有效报价（前值填充），保证叠加折线连续不断层
      let last = null;
      const data = xAll.map(d=>{
        if(map.has(d)) last = map.get(d);
        return (last!=null && base>0) ? (last/base-1)*100 : null;
      });
      const rawPrices = xAll.map(d=> map.has(d)? map.get(d) : null);
      let lastN=null; for(let i=xAll.length-1;i>=0;i--){ if(data[i]!=null){ lastN=data[i]; break; } }
      const lbl = x.s.p.name + (lastN!=null? '  '+pctTxt(lastN):'');
      return { label:lbl, data, rawPrices, spanGaps:true, borderColor:state.palette[x.key], backgroundColor:state.palette[x.key]+'22', borderWidth:2, pointRadius:0, pointHoverRadius:6, tension:.25, fill:false };
    });
    updateCmpBar(cmpKeys);
    const ctx=$('compareChart').getContext('2d');
    if(state.compareChart) state.compareChart.destroy();
    state.compareChart = new Chart(ctx,{
      type:'line',
      data:{ labels: xAll, datasets },
      options:{
        responsive:true, maintainAspectRatio:false,
        layout:{ padding:{ bottom: 22 } },
        interaction:{ mode:'index', intersect:false },
        plugins:{
          legend:{ display:true, position:'top', labels:{ boxWidth:12, font:{size:11}, color:'#374151' } },
          tooltip:{ intersect:false, mode:'index', callbacks:{ title:(arr)=>{ return '日期：'+(xAll[arr[0].dataIndex]||''); }, label:(c)=>{ const v=c.parsed.y; const sk=state.series[cmpKeys[c.datasetIndex]]; const nm=sk?sk.p.name:'--'; const unit=(sk&&sk.p.unit)||''; const raw=c.dataset.rawPrices?c.dataset.rawPrices[c.dataIndex]:null; const out=[nm+'：'+(v!=null?((v>0?'+':'')+v.toFixed(2)+'%'):'--')]; if(raw!=null) out.push('现价：'+Number(raw).toLocaleString()+' '+unit); else out.push('当日无报价·沿用前值'); return out; } } }
        },
        scales:{
          x:{ grid:{display:false}, ticks:{ maxTicksLimit:8, font:{size:11}, color:'#6b7683' } },
          y:{ grid:{color:'#eef1f4'}, ticks:{ font:{size:11}, color:'#6b7683', callback:v=>v+'%' } }
        }
      }
    });
  }
  function toggleCmp(k){
    if(state.cmp.has(k)) state.cmp.delete(k); else state.cmp.add(k);
    document.querySelectorAll('#cardStrip .quote-card').forEach(c=>c.classList.toggle('in-cmp', state.cmp.has(c.dataset.key)));
    renderCompare();
  }
  function clearCmp(){
    state.cmp.clear();
    const bar=document.getElementById('cmpBar'); if(bar) bar.style.display='none';
    const ex=document.getElementById('cmpExit'); if(ex) ex.style.display='none';
    document.querySelectorAll('#cardStrip .quote-card').forEach(c=>c.classList.toggle('in-cmp', false));
    renderCompare();
  }
  function exitCmp(){
    // 退出叠加对比：清空对比集合并回到单品种大图
    clearCmp();
  }

  // ------- ③ 下钻详情 -------
  function showDetail(key){
    const s = state.series[key];
    if(!s || !s.ok){ alert('该品种暂无数据'); return; }
    state.detailKey = key;
    const p = s.p;
    $('detailWrap').style.display = 'block';
    $('dtName').textContent = p.name;
    $('dtPrice').textContent = fmtPrice(s.latestPrc, p.unit);
    $('dtChange').textContent = pctTxt(s.dayPct);
    $('dtPct').textContent = pctTxt(s.dayPct);
    $('dtPct').className = pctClass(s.dayPct);
    const pcEl = $('dtChange'); pcEl.className = pctClass(s.dayPct);
    $('dtSource').textContent = p.source || '--';
    $('dtUpdated').textContent = (s.updateTime||'').slice(0,16).replace('T',' ');
    // 主图用全部历史最后180点
    const n = Math.min(180, s.dates.length);
    const dates = s.dates.slice(-n);
    const vals = s.values.slice(-n);
    if(state.detailChart) state.detailChart.destroy();
    const ctx = $('detailChart').getContext('2d');
    state.detailChart = new Chart(ctx, {
      type:'line',
      data:{ labels: dates, datasets:[{
        label:p.name, data: vals, borderColor:state.palette[key], backgroundColor:state.palette[key]+'22',
        borderWidth:2, pointRadius:0, tension:.25, fill:true
      }]},
      options:{
        responsive:true, maintainAspectRatio:false,
        plugins:{
          legend:{display:false},
          tooltip:{ callbacks:{ label:(c)=>{ const v=c.parsed.y; return '价格：'+v.toLocaleString()+ ' ' + p.unit; } } }
        },
        scales:{
          x:{ grid:{display:false}, ticks:{ maxTicksLimit:8, font:{size:11}, color:'#6b7683' } },
          y:{ grid:{color:'#eef1f4'}, ticks:{ font:{size:11}, color:'#6b7683' } }
        }
      }
    });
    $('dtFoot').textContent = '数据点：'+s.dates.length+' 个 · 最早 '+(s.dates[0]||'')+' · 最新 '+(s.dates[s.dates.length-1]||'')+' · 单位 '+p.unit;
  }

  // ------- 事件 -------
  $('catTabs').addEventListener('click', e=>{
    const btn = e.target.closest('.cat-tab'); if(!btn) return;
    document.querySelectorAll('.cat-tab').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    state.cat = btn.dataset.cat;
    state.focusKey = null;
    renderCards();
    renderCompare();
  });
  const sortSelEl=document.getElementById('sortSel');
  if(sortSelEl) sortSelEl.addEventListener('change', e=>{ state.sort=e.target.value; renderCards(); });
  $('rangeBtns').addEventListener('click', e=>{
    const btn = e.target.closest('.range-btn'); if(!btn) return;
    document.querySelectorAll('.range-btn').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    state.range = btn.dataset.range;
    state.customRange = null;
    renderCards();
    renderCompare();
  });
  $('focusSelect').addEventListener('change', e=>{
    state.focusKey = e.target.value;
    state.customRange = null;
    state.selected = new Set([state.focusKey]);
    document.querySelectorAll('#cardStrip .quote-card').forEach(c=>c.classList.toggle('selected', c.dataset.key===state.focusKey));
    renderCompare();
  });
  $('focusPrev').addEventListener('click', ()=>{
    const keys = PRODUCTS.filter(p=>p.cat===state.cat && (state.cat!=='lithium'||state.openSubs.has(p.subcat))).map(p=>p.key).filter(k=>state.series[k]&&state.series[k].ok);
    if(!keys.length) return;
    let i = keys.indexOf(state.focusKey); if(i<0) i=0;
    state.focusKey = keys[(i-1+keys.length)%keys.length];
    state.customRange = null;
    state.selected = new Set([state.focusKey]);
    document.querySelectorAll('#cardStrip .quote-card').forEach(c=>c.classList.toggle('selected', c.dataset.key===state.focusKey));
    renderCompare();
  });
  $('focusNext').addEventListener('click', ()=>{
    const keys = PRODUCTS.filter(p=>p.cat===state.cat && (state.cat!=='lithium'||state.openSubs.has(p.subcat))).map(p=>p.key).filter(k=>state.series[k]&&state.series[k].ok);
    if(!keys.length) return;
    let i = keys.indexOf(state.focusKey); if(i<0) i=0;
    state.focusKey = keys[(i+1)%keys.length];
    state.customRange = null;
    state.selected = new Set([state.focusKey]);
    document.querySelectorAll('#cardStrip .quote-card').forEach(c=>c.classList.toggle('selected', c.dataset.key===state.focusKey));
    renderCompare();
  });

  const exitBtn=document.getElementById('cmpExit');
  if(exitBtn) exitBtn.addEventListener('click', (e)=>{ e.stopPropagation(); exitCmp(); });
  Chart.register(rangeSelPlugin);
  initRangeSelect();
  loadAll().catch(err=>{
    $('cardStrip').innerHTML = '<div class="loading err">加载失败：' + err.message + '</div>';
    $('pageMeta').textContent = '加载失败，请确认在 root 服务器下访问';
  });
})();
        