
(function(){
  "use strict";
  var MAP = [
    { tid:'ticker-lc-futures', url:'reports/lc_futures_history.json',       hp:['history'],      pk:'close',    fmt:function(v){return (v/10000).toFixed(3)+' 万';} },
    { tid:'ticker-lc-spot',    url:'data/carbonate_spot_price_merged.json', hp:['data','battery_grade'], pk:'price', fmt:function(v){return v.toLocaleString('zh-CN')+' 元/吨';} },
    { tid:'ticker-wti',        url:'reports/wti_history.json',              hp:['history'],      pk:'close',    fmt:function(v){return v.toFixed(2)+' $/桶';} },
    { tid:'ticker-lfp',        url:'reports/lfp_power_history.json',        hp:['history'],      pk:'close',    fmt:function(v){return (v/10000).toFixed(2)+'万';} },
    { tid:'ticker-spod',       url:'data/lithium_ore_price_history.json',   hp:['history'],      pk:'avg_price',fmt:function(v){return v.toFixed(0)+' 元/吨';} },
    { tid:'ticker-lep',        url:'data/lepidolite_price_history.json',    hp:['history'],      pk:'avg_price',fmt:function(v){return v.toFixed(0)+' 元/吨';} },
    { tid:'ticker-urea',       url:'reports/ur_history.json',               hp:['history'],      pk:'close',    fmt:function(v){return v.toFixed(0)+' 元/吨';} },
    { tid:'ticker-iron',       url:'reports/i_futures_history.json',        hp:['history'],      pk:'close',    fmt:function(v){return v.toFixed(0)+' 元/吨';} },
    { tid:'ticker-eg',         url:'reports/eg_futures_history.json',       hp:['history'],      pk:'close',    fmt:function(v){return v.toFixed(0)+' 元/吨';} }
  ];
  function pg(o,a){var v=o; for(var i=0;i<a.length;i++){ if(v==null)return null; v=v[a[i]]; } return v;}
  function num(v){ v=parseFloat(v); return isFinite(v)?v:null; }
  function pctTxt(v){ return (v>=0?'+':'')+v.toFixed(2)+'%'; }
  function pctCls(v){ return v>0.0001?'up':(v<-0.0001?'down':'flat'); }
  MAP.forEach(function(m){
    var vEl=document.getElementById(m.tid), cEl=document.getElementById(m.tid+'-change');
    if(!vEl||!cEl) return;
    fetch(m.url+'?t='+Date.now()).then(function(r){ if(!r.ok) throw 0; return r.json(); })
    .then(function(d){
      var h=pg(d,m.hp)||[], rows=[];
      for(var i=0;i<h.length;i++){ var date=h[i].date||h[i].日期; var pr=num(h[i][m.pk]); if(date&&pr!=null) rows.push([date,pr]); }
      rows.sort(function(a,b){ return a[0]<b[0]?-1:1; });
      if(rows.length<2) return;
      var last=rows[rows.length-1], prev=rows[rows.length-2];
      var pct = prev[1]>0 ? (last[1]-prev[1])/prev[1]*100 : 0;
      vEl.textContent = m.fmt(last[1]);
      cEl.textContent = pctTxt(pct);
      cEl.className = 'ticker-change ' + pctCls(pct);
    }).catch(function(){});
  });
})();

