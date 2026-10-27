/*!
 * midhub_dynamic.js — 行业分析 / 数据库中台「动态层」
 * 挂在 analysis_hub.html / database_hub.html，无侵入：IIFE 自注入 <style>+容器，
 * 只读根目录 JSON（fetch 同源），不改动页面原有渲染逻辑。
 *
 * 三块动态模块：
 *   A. 现货价格 Ticker（电碳/工碳/磷矿石/回收上游，自动带「更新于」时间戳 + 涨跌箭头）
 *   B. 今日事业部早报自动轮播（hot_news_data.json）
 *   D. 数字动效徽标层（CountUp 数字滚动 + NEW 徽标点亮 + 红涨绿跌箭头）
 */
(function () {
  'use strict';
  if (window.__MIDHUB_DYNAMIC__) return;   // 防重复注入
  window.__MIDHUB_DYNAMIC__ = true;

  /*================ 只读配置 ================*/
  var GREEN = '#0d7a4a', DARK = '#1a1a2e', UP = '#e53935', DOWN = '#16a34a', GREY = '#8a8f98';
  var SRC = {
    spot: 'carbonate_spot_price_merged.json',        // {update_time, data:{battery_grade[],industrial_grade[]}}
    rock: 'phosphate_rock_price.json',               // {update_time, data:[{date,price,unit,spec}]}
    recycle: 'recycling_upstream_latest.json',       // {date, latest_wan:{name:val}}
    news: 'hot_news_data.json'                       // {date, news:[{bu,title,date,url}]}
  };

  /*================ 工具 ================*/
  function $id(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fmtInt(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  // 价格显示 → 返回 {base 动效基数, dec 小数位, sfx 后缀}；万元级转「万元/吨」
  function disp(p, unit) {
    if (unit && unit.indexOf('万元') >= 0) return { base: p / 1, dec: 2, sfx: ' 万/吨' };
    if (unit && unit.indexOf('元/吨') >= 0 && p >= 100000) return { base: p / 10000, dec: 2, sfx: ' 万/吨' };
    return { base: p, dec: 0, sfx: (unit && unit.indexOf('元/吨') >= 0 ? ' 元/吨' : '') };
  }
  // 组装 pill：动效基数/小数位/后缀写成 data 属性，CountUp 据其精确还原（不丢小数）
  function buildPill(label, price, unit, chg) {
    var d = disp(price, unit);
    var show = (d.dec > 0 ? d.base.toFixed(d.dec) : fmtInt(d.base)) + d.sfx;
    return '<div class="mh-pill"><span class="mh-name">' + esc(label) + '</span>' +
      '<span class="mh-val" data-count="' + d.base + '" data-dec="' + d.dec + '" data-sfx="' + esc(d.sfx) + '">' +
      esc(show) + '</span>' + chgHtml(chg[0], chg[1]) + '</div>';
  }
  // 取序列「最近两个不同日期」的平均价 → [latest, prev]
  function latestTwo(list) {
    if (!Array.isArray(list) || !list.length) return null;
    var byDate = {};
    list.forEach(function (r) { (byDate[r.date] = byDate[r.date] || []).push(parseFloat(r.price)); });
    var dates = Object.keys(byDate);
    if (!dates.length) return null;
    function avg(d) { var a = byDate[d]; return a.reduce(function (x, y) { return x + y; }, 0) / a.length; }
    var lastD = dates[dates.length - 1], prevD = dates.length > 1 ? dates[dates.length - 2] : null;
    return prevD == null ? { cur: avg(lastD), prev: null } : { cur: avg(lastD), prev: avg(prevD) };
  }
  // 涨跌：涨(红,正) / 跌(绿,负)。prev 为 null 时不显示箭头
  function chgHtml(prev, cur) {
    if (prev == null || cur == null) return '<span class="mh-chg mh-flat">—</span>';
    var pct = (cur - prev) / prev * 100;
    var color = pct >= 0 ? UP : DOWN, arrow = pct >= 0 ? '▲' : '▼';
    return '<span class="mh-chg" style="color:' + color + '">' + arrow +
      (pct >= 0 ? '+' : '') + pct.toFixed(1) + '%</span>';
  }
  function countUp(el, target, dur, fmt) {
    if (!el || isNaN(target)) return;
    var t0 = null;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min((ts - t0) / (dur || 700), 1);
      var eased = 1 - Math.pow(1 - p, 3);
      var val = target * eased;
      el.textContent = fmt ? fmt(val) : Math.round(val).toString();
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  /*================ CSS ================*/
  var css = [
    '#midhub-live-root{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;--g:' + GREEN + ';}',
    '.mh-ticker{border:1px solid #eef0f3;border-radius:10px;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.04);overflow:hidden;margin:14px auto 0;max-width:1200px;}',
    '.mh-ticker-head{display:flex;align-items:center;gap:8px;padding:9px 16px;background:linear-gradient(90deg,' + GREEN + ',#069a5a);color:#fff;font-size:12px;}',
    '.mh-ticker-head .mh-badge{font-weight:700;letter-spacing:.5px;}',
    '.mh-ticker-head .mh-live{display:inline-flex;align-items:center;gap:5px;color:#fff;opacity:.95;}',
    '.mh-live-dot{width:7px;height:7px;border-radius:50%;background:#fff;animation:mh-blink 1.2s infinite;}',
    '.mh-ticker-head .mh-ts{margin-left:auto;font-size:11px;opacity:.9;}',
    '.mh-track{display:flex;overflow-x:auto;scrollbar-width:thin;padding:10px 12px;gap:8px;}',
    '.mh-pill{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:7px 12px;border:1px solid #edf0f3;border-radius:8px;background:#fafbfc;font-size:13px;white-space:nowrap;}',
    '.mh-pill .mh-name{color:' + GREY + ';font-size:11px;}',
    '.mh-pill .mh-val{font-weight:700;color:' + DARK + ';font-variant-numeric:tabular-nums;}',
    '.mh-chg{font-size:11px;font-weight:700;}',
    '.mh-flat{color:' + GREY + ';}',
    /* ---- 早报 ---- */
    '.mh-news{margin:14px auto 0;max-width:1200px;}',
    '.mh-news-card{border:1px solid #eef0f3;border-radius:10px;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.04);padding:14px 16px;position:relative;overflow:hidden;}',
    '.mh-news-card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:' + GREEN + ';}',
    '.mh-news-head{display:flex;align-items:center;gap:8px;font-size:12px;color:' + GREY + ';margin-bottom:8px;}',
    '.mh-news-head .mh-ntitle{font-weight:700;color:' + DARK + ';font-size:13px;}',
    '.mh-bu-tag{background:' + GREEN + ';color:#fff;font-size:11px;padding:1px 7px;border-radius:4px;font-weight:600;}',
    '.mh-news-title{font-size:15px;font-weight:600;color:' + DARK + ';line-height:1.5;margin:0;}',
    '.mh-news-title a{color:inherit;text-decoration:none;}',
    '.mh-news-title a:hover{color:' + GREEN + ';}',
    '.mh-news-meta{margin-top:6px;font-size:11px;color:' + GREY + ';display:flex;gap:10px;align-items:center;}',
    '.mh-news-dots{display:flex;gap:6px;margin-top:10px;}',
    '.mh-news-dots span{width:7px;height:7px;border-radius:50%;background:#d6dbe2;cursor:pointer;transition:width .2s,background .2s;}',
    '.mh-news-dots span.on{width:18px;background:' + GREEN + ';}',
    '@keyframes mh-blink{0%,100%{opacity:1}50%{opacity:.25}}',
    /* NEW 徽标点亮（作用于两页现有 .report-new-tag / .db-card 的 NEW） */
    '.report-new-tag,.mh-news .mh-new{animation:mh-newpulse 1.8s ease-in-out infinite;}',
    '@keyframes mh-newpulse{0%,100%{box-shadow:0 0 0 0 rgba(226,45,46,.35)}50%{box-shadow:0 0 0 5px rgba(226,32,32,0)} }',
    '.mh-empty{color:' + GREY + ';font-size:12px;padding:10px 16px;}'
  ].join('\n');

  /*================ 容器 ================*/
  function mount() {
    var root = document.createElement('div');
    root.id = 'midhub-live-root';
    root.innerHTML =
      '<div class="mh-ticker"><div class="mh-ticker-head">' +
      '<span class="mh-badge">▲ 实时价格</span>' +
      '<span class="mh-live"><span class="mh-live-dot"></span>更新中…</span>' +
      '<span class="mh-ts" data-role="ts"></span></div>' +
      '<div class="mh-track" data-role="track"><div class="mh-empty">正在加载实时数据…</div></div></div>' +
      '<div class="mh-news"><div class="mh-news-card" data-role="news">' +
      '<div class="mh-news-head"><span class="mh-bu-tag">早报</span><span class="mh-ntitle">今日事业部早报 · 自动轮播</span></div>' +
      '<div data-role="news-body"><div class="mh-empty">读取今日早报中…</div></div>' +
      '<div class="mh-news-dots" data-role="dots"></div></div></div>';

    var anchor = document.querySelector('.sub-topbar');
    if (anchor && anchor.nextSibling) { anchor.parentNode.insertBefore(root, anchor.nextSibling); }
    else if (anchor) { anchor.parentNode.appendChild(root); }
    else { document.body.insertBefore(root, document.body.firstChild); }
    return root;
  }

  /*================ A. Ticker 组装 ================*/
  function loadTicker(root) {
    var track = root.querySelector('[data-role=track]'),
        tsEl = root.querySelector('[data-role=ts]'),
        pills = [], updates = [];

    function done() {
      if (!pills.length) { track.innerHTML = '<div class="mh-empty">暂无实时数据</div>'; return; }
      track.innerHTML = pills.join('');
      // CountUp 动效（依据 data-count/data-dec/data-sfx 精确还原显示，不丢小数）
      var vals = root.querySelectorAll('[data-count]');
      Array.prototype.forEach.call(vals, function (el) {
        var t = parseFloat(el.getAttribute('data-count'));
        if (isNaN(t)) return;
        var dec = parseInt(el.getAttribute('data-dec') || '0', 10);
        var sfx = el.getAttribute('data-sfx') || '';
        countUp(el, t, 800, function (v) { return (dec > 0 ? v.toFixed(dec) : fmtInt(v)) + sfx; });
      });
      var tt = updates.filter(Boolean).map(function (s) {
        var m = /(\d{1,2}:\d{2})(?::\d{2})?$/.exec(String(s));
        return m ? m[1] : null;
      }).filter(Boolean).sort().pop();
      if (tsEl && tt) { tsEl.textContent = '数据更新于 ' + tt; }
    }
    function feedSpot() {
      return fetch(SRC.spot).then(function (r) { return r.ok ? r.json() : Promise.reject(); }).then(function (d) {
        updates.push(d.update_time || '');
        var map = { battery_grade: '电碳', industrial_grade: '工碳' };
        (d.data || {}).forEach = Array.prototype.forEach;
        Object.keys(map).forEach(function (k) {
          var arr = d.data && d.data[k];
          var t = latestTwo(arr);
          if (!t) return;
          pills.push(buildPill(map[k], t.cur, '元/吨', [t.prev, t.cur]));
        });
      }).catch(function () {});
    }
    function feedRock() {
      return fetch(SRC.rock).then(function (r) { return r.ok ? r.json() : Promise.reject(); }).then(function (d) {
        updates.push(d.update_time || '');
        var t = latestTwo(d.data);
        if (t) pills.push(buildPill('磷矿石', t.cur, '元/吨', [t.prev, t.cur]));
      }).catch(function () {});
    }
    function feedRecycle() {
      return fetch(SRC.recycle).then(function (r) { return r.ok ? r.json() : Promise.reject(); }).then(function (d) {
        updates.push('');   // 回收侧为日频快照，无盘中时间，不入时间戳统计
        var pick = ['钴', '镍', '锂电池废料：磷酸铁锂正极片', '锂电池废料：三元正极片'];
        var m = d.latest_wan || {};
        pick.forEach(function (k) {
          if (m[k] != null) pills.push(buildPill('回收·' + k.replace('锂电池废料：', ''), parseFloat(m[k]), '万元/吨', [null, null]));
        });
      }).catch(function () {});
    }
    Promise.all([feedSpot(), feedRock(), feedRecycle()]).then(done);
  }

  /*================ B. 早报轮播 ================*/
  function loadNews(root) {
    fetch(SRC.news).then(function (r) { return r.ok ? r.json() : Promise.reject(); }).then(function (d) {
      var list = (d && d.news) || [];
      var body = root.querySelector('[data-role=news-body]'),
          dotsEl = root.querySelector('[data-role=dots]');
      if (!list.length) { body.innerHTML = '<div class="mh-empty">今日暂无早报</div>'; return; }
      var idx = 0, timer = null;
      function render() {
        var it = list[idx];
        var link = it.url ? '<a href="' + esc(it.url) + '" target="_blank" rel="noopener">' + esc(it.title) + '</a>' : esc(it.title);
        body.innerHTML = '<h4 class="mh-news-title">' + link + '</h4>' +
          '<div class="mh-news-meta"><span class="mh-bu-tag">' + esc(it.bu || '') + '</span>' +
          '<span>' + esc(it.date || '') + '</span>' +
          (it.url ? '<span>来源：' + esc(it.url_source || '') + ' ↗</span>' : '') + '</div>';
        Array.prototype.forEach.call(dotsEl.children, function (s, i) { s.classList.toggle('on', i === idx); });
      }
      list.forEach(function (_, i) {
        var s = document.createElement('span');
        s.onclick = function () { idx = i; render(); };
        dotsEl.appendChild(s);
      });
      render();
      function tick() { idx = (idx + 1) % list.length; render(); }
      timer = setInterval(tick, 4000);
      // 鼠标悬停暂停
      var card = root.querySelector('[data-role=news]');
      card.addEventListener('mouseenter', function () { clearInterval(timer); });
      card.addEventListener('mouseleave', function () { timer = setInterval(tick, 4000); });
    }).catch(function () {
      root.querySelector('[data-role=news-body]').innerHTML = '<div class="mh-empty">早报加载失败</div>';
    });
  }

  /*================ D. 动效徽标层 ================*/
  function enhanceStatic() {
    // CountUp 纯数字统计（仅当整段就是数字/千分位，不含日期/文字，安全过滤）
    var statVals = document.querySelectorAll('.overview-info .value,.stat-val');
    Array.prototype.forEach.call(statVals, function (el) {
      var txt = el.textContent.trim();
      if (!/^[\d,]+$/.test(txt)) return;
      var n = parseFloat(txt.replace(/,/g, ''));
      // 动效前先给页内既有数字也加上丰度；数值太怪(如空/0)跳过
      if (n <= 0) return;
      countUp(el, n, 900, function (v) { return fmtInt(v); });
    });
  }

  /*================ 启动 ================*/
  function init() {
    var style = document.createElement('style');
    style.textContent = css;
    document.head.appendChild(style);
    var root = mount();
    loadTicker(root);
    loadNews(root);
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', enhanceStatic);
    } else {
      // 卡片是异步渲染的，稍等再动效
      setTimeout(enhanceStatic, 600);
    }
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', init); }
  else { init(); }
})();
