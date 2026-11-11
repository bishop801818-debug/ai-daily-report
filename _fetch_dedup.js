/*
 * _fetch_dedup.js — 首页数据请求去重包装
 * 目的：portal-bundle.js 与 inline_03.min.js 两套独立 init 各自 fetch 同一批
 *       本地 .json/.js 数据文件且 URL 带不同 ?t= 时间戳，导致真实重复下载（约 2.3MB）。
 * 做法：包装 window.fetch，仅对「相对路径 / 本地 .json|.js / 纯 GET 无 signal」的请求
 *       按文件路径缓存并共享结果（含并发去重），其余请求原样直通。
 * 注意：绝不影响 auth/gate（它们不用 fetch）；每请求返回独立 clone，避免 body 单次消费问题。
 */
(function () {
  if (window.__fetchDedupLoaded) return;
  window.__fetchDedupLoaded = true;
  var origFetch = window.fetch.bind(window);
  var cache = new Map(); // 文件路径 -> Promise<母 Response>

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

  window.fetch = function (url, opts) {
    var key = dedupKey(url, opts);
    if (!key) return origFetch(url, opts);

    if (cache.has(key)) {
      // 命中缓存：取母 Response 并 clone 给本次调用方
      return cache.get(key).then(function (r) { return r.clone(); });
    }

    // 首次：发起真实请求，缓存「解析为文本后的母 Response」
    var p = origFetch(url, opts).then(function (r) {
      if (!r.ok) throw new Error('fetch_dedup non-ok ' + url + ' ' + r.status);
      return r.text().then(function (txt) {
        return new Response(txt, { status: r.status, statusText: r.statusText, headers: r.headers });
      });
    });
    cache.set(key, p);
    p.catch(function () { cache.delete(key); }); // 失败即失效，避免永久缓存错误
    return p.then(function (r) { return r.clone(); });
  };
})();
