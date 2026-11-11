/*
 * _fetch_dedup.js — 首页数据请求去重 + 大 JSON 预压缩(gzip)透明解压
 * 职责一：portal-bundle.js 与 inline_03.min.js 两套独立 init 各自 fetch 同一批
 *         本地 .json/.js 数据文件且 URL 带不同 ?t= 时间戳，导致真实重复下载（约 2.3MB）。
 *         做法：包装 window.fetch，仅对「相对路径 / 本地 .json|.js / 纯 GET 无 signal」
 *         的请求按文件路径缓存并共享结果（含并发去重），其余请求原样直通。
 * 职责二：对体积最大的几个 .json（如 lfp_all_data 3.9M）额外支持预压缩 .gz 变体：
 *         若存在同路径 .json.gz，则拉取 .gz 并用浏览器原生 DecompressionStream('gzip')
 *         解压后返回（内容与原始 .json 完全一致，消费方 resp.json() 逻辑不变）；
 *         若 .gz 拉取失败或浏览器不支持，自动回退拉原始 .json（防御性，绝不白屏）。
 * 注意：绝不影响 auth/gate（它们不用 fetch）；每请求返回独立 clone，避免 body 单次消费问题。
 */
(function () {
  if (window.__fetchDedupLoaded) return;
  window.__fetchDedupLoaded = true;
  var origFetch = window.fetch.bind(window);
  var cache = new Map(); // 文件路径 -> Promise<母 Response>

  // 有 .gz 预压缩变体的大文件（相对路径，不含 query）。
  // JSON 覆盖首页 fetch 的大数据；recycling/automotive 是「const EMBEDDED_DATA={...}」数据脚本，
  // 消费方用 indexOf('=') 掐头解析，gz 解压返回完整文本后兼容。压缩率约 94%（合计约 13.7M -> 1M）
  var GZ_FILES = {
    'reports/lfp_all_data.json': 1,
    'reports/wti_history.json': 1,
    'reports/i_futures_history.json': 1,
    'reports/eg_futures_history.json': 1,
    'reports/ur_history.json': 1,
    'recycling_embedded_data.js': 1,
    'automotive_embedded_data.js': 1
  };
  var supportGzip = (typeof DecompressionStream !== 'undefined');

  // 提取去重键：仅相对路径、.json/.js 结尾、纯 GET 无 signal/body 的本地数据请求
  function dedupKey(url, opts) {
    if (typeof url !== 'string') return null;
    if (/^(https?:)?\/\//i.test(url)) return null;              // 排除绝对地址/协议
    if (url.indexOf('data:') === 0 || url.indexOf('blob:') === 0) return null;
    var path = url.split('?')[0];                               // 去掉 query（时间戳等）
    if (path.indexOf('://') >= 0) return null;
    // 归一化键：去掉前导 ./ 与 / （同一文件存在多种写法，须合并去重）
    path = path.replace(/^\.?\//, '').replace(/^\/+/, '');
    if (opts && (opts.signal || opts.body ||
        (opts.method && opts.method !== 'GET'))) return null;
    if (!/\.(json|js)$/i.test(path)) return null;
    return path;
  }

  // 拉取并返回「文本形式的 Response」。命中 GZ_FILES 且支持 gzip 时优先走 .gz 解压，失败回退原文件。
  function fetchTextAsResponse(url, opts, key) {
    // 预压缩：命中清单 + 浏览器支持 gzip + 且该请求无特殊 opts（signal/body 已在 dedupKey 排除，这里安全）
    if (supportGzip && GZ_FILES[key] === 1) {
      var gzUrl = url.split('?')[0] + '.gz';
      return origFetch(gzUrl).then(function (r) {
        if (!r.ok) throw new Error('gz non-ok ' + gzUrl + ' ' + r.status);
        return r.arrayBuffer();
      }).then(function (buf) {
        var ds = new DecompressionStream('gzip');
        var stream = new Blob([buf]).stream().pipeThrough(ds);
        return new Response(stream).text();
      }).then(function (txt) {
        return new Response(txt, {
          status: 200,
          statusText: 'OK',
          headers: { 'Content-Type': 'application/json' }
        });
      }).catch(function () {
        // .gz 不可用(404/被拦/解压失败) → 回退拉原始 JSON，绝不白屏
        return origFetch(url, opts).then(function (r) {
          if (!r.ok) throw new Error('fetch_dedup non-ok ' + url + ' ' + r.status);
          return r.text().then(function (txt) {
            return new Response(txt, { status: r.status, statusText: r.statusText, headers: r.headers });
          });
        });
      });
    }
    // 普通文件：原逻辑
    return origFetch(url, opts).then(function (r) {
      if (!r.ok) throw new Error('fetch_dedup non-ok ' + url + ' ' + r.status);
      return r.text().then(function (txt) {
        return new Response(txt, { status: r.status, statusText: r.statusText, headers: r.headers });
      });
    });
  }

  window.fetch = function (url, opts) {
    var key = dedupKey(url, opts);
    if (!key) return origFetch(url, opts);

    if (cache.has(key)) {
      // 命中缓存：取母 Response 并 clone 给本次调用方
      return cache.get(key).then(function (r) { return r.clone(); });
    }

    // 首次：发起真实请求（可能走 .gz 解压），缓存「解析为文本后的母 Response」
    var p = fetchTextAsResponse(url, opts, key);
    cache.set(key, p);
    p.catch(function () { cache.delete(key); }); // 失败即失效，避免永久缓存错误
    return p.then(function (r) { return r.clone(); });
  };
})();
