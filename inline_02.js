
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
    { key:'rc_lfp_black_powder', subcat:'recycle', name:'磷酸铁锂黑粉', cat:'lithium', url:'reports/rc_lfp_black_powder_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_ternary_black_powder', subcat:'recycle', name:'三元黑粉', cat:'lithium', url:'reports/rc_ternary_black_powder_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_lfp_scrap_battery', subcat:'recycle', name:'废旧磷酸铁锂电', cat:'lithium', url:'reports/rc_lfp_scrap_battery_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
    { key:'rc_ternary_pack', subcat:'recycle', name:'三元电池包', cat:'lithium', url:'reports/rc_ternary_pack_history.json', histPath:['history'], priceKey:'close', unit:'万元/吨', source:'富宝/SMM', freq:'现货·日更' },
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
    range:'ytd',
    cat:'lithium',
    openSubs: new Set(['lfp']),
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
    const cardHtml = p => {
      const s = state.series[p.key];
      const ok = s && s.ok;
      const priceTxt = ok ? fmtPrice(s.latestPrc, '') : '--';
      const unitS = ok ? '<span style="font-size:12px;">' + (p.unit||'') + '</span>' : '';
      const pct = ok ? s.dayPct : 0;
      const pc = pctClass(pct);
      const sel = state.selected.has(p.key);
      const chip = (p.subcat && SUB_NAMES[p.subcat]) || {lithium:'锂电',metal:'有色',chemical:'化工'}[p.cat];
      return '<div class="quote-card ' + (sel?'selected':'') + '" data-key="' + p.key + '">' +
        '<span class="cat-chip">' + chip + '</span>' +
        '<div class="name">' + p.name + '</div>' +
        '<div class="price ' + (ok?pc:'') + '">' + priceTxt + ' ' + unitS + '</div>' +
        '<div class="pct ' + (ok?pc:'flat') + '">' + (ok?pctTxt(pct):'无数据') + '</div>' +
        '<div class="foot"><span>' + (p.source||'') + '</span><span class="pill">' + (ok?p.freq:'--') + '</span></div>' +
      '</div>';
    };
    let html = '';
    if(cat==='lithium'){
      ['lfp','electrolyte','recycle'].forEach(g => {
        const gItems = list.filter(p => p.subcat===g);
        if(gItems.length){
          const open = state.openSubs.has(g);
          html +=
            '<div class="subgroup-head' + (open?' open':'') + '" data-g="'+g+'"><span class="gname">' + (SUB_NAMES[g]||g) + '</span><span class="cnt">' + gItems.length + '个</span><span class="arrow">\u25b8</span></div>' +
            '<div class="subgroup-body' + (open?' open':'') + '" data-g="'+g+'">' + gItems.map(cardHtml).join('') + '</div>';
        }
      });
    } else {
      html = list.map(cardHtml).join('');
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
        if(state.selected.has(key)) state.selected.delete(key);
        else state.selected.add(key);
        card.classList.toggle('selected');
        renderCompare();
      });
      card.addEventListener('dblclick', () => {
        showDetail(card.dataset.key);
      });
    });
  }

  // ------- ② 总览对比（归一化累积涨跌幅） -------
  function rangeCut(rows){
    // rows: sorted [{date,price}]
    const now = rows.length? new Date(rows[rows.length-1].date).getTime() : 0;
    const days = { ytd:null, '3m':90, '1m':30, '1w':7 };
    const d = days[state.range];
    if(d==null){
      const y0 = (rows[0]||{}).date||'';
      const i = rows.findIndex(r=> r.date >= (y0.slice(0,4)+'-01-01'));
      return i<0 ? rows : rows.slice(i);
    }
    const cutoff = now - d*86400000;
    const i = rows.findIndex(r => new Date(r.date).getTime() >= cutoff);
    return i<0 ? rows : rows.slice(i);
  }

  function renderCompare(){
    // 选中的品种；若无选中，默认全部
    const keys = state.selected.size ? [...state.selected] : PRODUCTS.filter(p=>p.cat===state.cat && (state.cat!=='lithium' || state.openSubs.has(p.subcat))).map(p=>p.key).filter(k=>state.series[k]&&state.series[k].ok);
    const ctx = $('compareChart').getContext('2d');
    if(state.compareChart) state.compareChart.destroy();
    const labels = new Set();
    const datasets = [];
    keys.forEach(key => {
      const s = state.series[key];
      if(!s || !s.ok) return;
      const all = s.dates.map((d,i)=>({date:d, price:s.values[i]}));
      const cut = rangeCut(all);
      if(cut.length < 2) return;
      // 归一化：以cut首点为100
      const base = cut[0].price;
      if(base<=0) return;
      const pts = cut.map(row => ({x:row.date, y:(row.price/base-1)*100}));
      pts.forEach(p=>labels.add(p.x));
      const pct = (cut[cut.length-1].price/base-1)*100;
      datasets.push({
        label: s.p.name + '  ' + pctTxt(pct),
        data: pts,
        borderColor: state.palette[key],
        backgroundColor: state.palette[key],
        borderWidth: 2, pointRadius: 0, tension: .25, fill:false
      });
    });
    if(datasets.length===0){
      state.compareChart = new Chart(ctx, {type:'line', data:{labels:[],datasets:[]},
        options:{plugins:{legend:{display:false}},scales:{x:{display:false}}}});
      $('compareLegend').innerHTML = '<span class="loading">无数据</span>';
      return;
    }
    const sortedLabels = [...labels].sort();
    state.compareChart = new Chart(ctx, {
      type:'line',
      data:{ labels: sortedLabels, datasets },
      options:{
        responsive:true, maintainAspectRatio:false,
        interaction:{mode:'index', intersect:false},
        plugins:{
          legend:{ display:false },
          tooltip:{ callbacks:{ label:(c)=> c.dataset.label } }
        },
        scales:{
          x:{ grid:{display:false}, ticks:{ maxTicksLimit:8, font:{size:11}, color:'#6b7683' } },
          y:{ grid:{color:'#eef1f4'}, ticks:{ callback:v=> v.toFixed(0)+'%', font:{size:11}, color:'#6b7683' } }
        }
      }
    });
    // 图例
    $('compareLegend').innerHTML = datasets.map((ds,i)=>{
      const key = keys[i];
      return '<span class="legend-item" data-i="'+i+'"><span class="dot" style="background:'+ds.borderColor+'"></span>'+ds.label+'</span>';
    }).join('');
    // 图例点击 toggle（简化：控制 dataset.hidden 并重绘）
    $('compareLegend').querySelectorAll('.legend-item').forEach(li=>{
      li.addEventListener('click', ()=>{
        const i = +li.dataset.i;
        const ds = state.compareChart.data.datasets[i];
        ds.hidden = !ds.hidden;
        li.classList.toggle('off', !!ds.hidden);
        state.compareChart.update();
      });
    });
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
    state.selected.clear();
    renderCards();
    renderCompare();
  });
  $('rangeBtns').addEventListener('click', e=>{
    const btn = e.target.closest('.range-btn'); if(!btn) return;
    document.querySelectorAll('.range-btn').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    state.range = btn.dataset.range;
    renderCompare();
  });

  loadAll().catch(err=>{
    $('cardStrip').innerHTML = '<div class="loading err">加载失败：' + err.message + '</div>';
    $('pageMeta').textContent = '加载失败，请确认在 root 服务器下访问';
  });
})();
        