/**
 * 权限闸门（inline_auth.js）— 2026-07-30 混合方案
 * ================================================================
 * 身份来源优先级（与妙搭环境兼容）：
 *   1. ?__simulate_bu=czly  → 管理员自测模拟（不影响真实鉴权）
 *   2. ?__dept=od-xxx       → 妙搭壳 OAuth 注入的真实部门（妙搭 HTML 应用内唯一可靠来源）
 *   3. feishuSilentLogin()  → 飞书客户端 / GitHub Pages 场景（依赖 window.tt，妙搭内不可用，作为回退）
 *
 * 线上环境 → 取身份 → 按 auth_policy.js 判定页面权限 + 调用 applyBUFilter 过滤卡片。
 * 本地环境（localhost）→ 直接放行，不做鉴权。
 *
 * 依赖：auth_policy.js（window.AUTH_POLICY）、feishu-jsapi.js（window.feishuSilentLogin）、
 *       portal-bundle.js（window.applyBUFilter、BU_DEPT）
 */
(function () {
    'use strict';

    var OVERLAY_ID = 'auth_gate_overlay';
    var CACHE_KEY = 'feishu_identity_cache';

// BU → 飞书部门 ID（与 bu_gate.js 一致，单一事实源）
// ⚠️ MUST SYNC WITH: D:/_pub_wsjrn4fj/server/constants/bu-dept.ts
// ⚠️ 自动校验: python check_bu_dept_sync.py
// ⚠️ 单边改动会让前后端权限错位，CI/发布前必须跑同步校验
var BU_DEPT = {
        hq:   ['od-1768efca88fb4611b75efca7140fe16b', 'od-42e4ca3deb8b8ee5dfb4688df273ab91', 'od-f509da72f04db456af9bc9351ed649ce', 'od-839a5caffe1fa682e014982a1d28fcb8'],
        czly:  ['od-c8c5bc8612d60825208196a97cd0686d'],
        lpsd:  ['od-349632b3f04edaa205990f6c96e66c26'],
        sdmd:  ['od-05e668aea865f92b574f366b3d976094'],
        felt:  ['od-2e6cc0918fbe3086ebf636680997a2f2'],
        sjl:   ['od-310bdafba6cb5bdbd3300cf326878caa'],
        dhx:   ['od-7a313bc06887dc30349237cb0d64ce83'],
        lhy:   ['od-8ad5942df92ef45ac8905b543fc38d2b'],
        kls:   ['od-c36a380b50b52171d47b7a8f5c1f3a70'],
        bych:  ['od-33054981612c6dc0fbbdfbb743774d1b']
    };

    function isLocalEnv() {
        return /localhost|127\.0\.0\.1|192\.168\./.test(location.hostname);
    }

    function getPageKey() {
        var path = location.pathname.split('/').pop();
        if (!path) path = 'index.html';
        if (window.AUTH_POLICY && window.AUTH_POLICY[path]) return path;
        if (path === 'index.html' && window.AUTH_POLICY && window.AUTH_POLICY['index_v3.html']) return 'index_v3.html';
        if (window.AUTH_POLICY) {
            for (var k in window.AUTH_POLICY) {
                if (window.AUTH_POLICY.hasOwnProperty(k) && location.pathname.indexOf(k) >= 0) return k;
            }
        }
        return path;
    }

    function isOpen(policy) { return !policy || policy.open === true; }

    function allowedSet(policy) {
        var s = new Set();
        (policy.allowed_bus || []).forEach(function (b) { s.add('bu:' + b); });
        (policy.allowed_dept_ids || []).forEach(function (d) { s.add(d); });
        return s;
    }

    function checkAccess(identity, allowed) {
        if (!identity) return false;
        if (identity.matched_bu === 'bypass') return true;
        if (identity.matched_bu === 'hq') return true;
        if (identity.matched_bu === 'all') return true;
        if (allowed.has('bu:' + identity.matched_bu)) return true;
        var deptIds = identity.dept_ids || [];
        for (var i = 0; i < deptIds.length; i++) {
            if (allowed.has(deptIds[i])) return true;
        }
        return false;
    }

    // 从 BU 名或部门ID反查身份
    function buildIdentity(buOrDept) {
        // 直接传 od-xxx
        for (var b in BU_DEPT) {
            if (BU_DEPT[b].indexOf(buOrDept) >= 0) {
                return { dept_ids: BU_DEPT[b].slice(), matched_bu: b };
            }
        }
        // 传 BU 名
        if (BU_DEPT[buOrDept]) {
            return { dept_ids: BU_DEPT[buOrDept].slice(), matched_bu: buOrDept };
        }
        return { dept_ids: [buOrDept], matched_bu: '' };
    }

    function getCachedIdentity() {
        try {
            var raw = sessionStorage.getItem(CACHE_KEY);
            if (!raw) return null;
            var obj = JSON.parse(raw);
            if (obj._ts && (Date.now() - obj._ts < 30 * 60 * 1000)) return obj;
        } catch (e) {}
        return null;
    }

    function setCachedIdentity(identity) {
        try {
            identity._ts = Date.now();
            sessionStorage.setItem(CACHE_KEY, JSON.stringify(identity));
            if (identity.dept_ids && identity.dept_ids.length) {
                sessionStorage.setItem('_dept', identity.dept_ids.join(','));
            } else if (identity.matched_bu) {
                sessionStorage.setItem('_dept', identity.matched_bu);
            }
        } catch (e) {}
    }

    // ---------- 遮罩 ----------
    function ensureOverlay() {
        var el = document.getElementById(OVERLAY_ID);
        if (el) return el;
        el = document.createElement('div');
        el.id = OVERLAY_ID;
        el.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:rgba(245,247,250,.97);' +
            'display:flex;align-items:center;justify-content:center;flex-direction:column;' +
            'font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#1f2329;';
        (document.body || document.documentElement).appendChild(el);
        return el;
    }

    function renderOverlay(type, title, sub) {
        var el = ensureOverlay();
        var icon = '';
        if (type === 'checking') icon = '<div style="font-size:34px;margin-bottom:8px;">&#9203;</div>';
        else if (type === 'denied') icon = '<div style="font-size:34px;margin-bottom:8px;">&#128274;</div>';
        else if (type === 'needfeishu') icon = '<div style="font-size:34px;margin-bottom:8px;">&#128276;</div>';
        el.innerHTML =
            icon +
            '<div style="font-size:15px;font-weight:600;letter-spacing:.5px;">' + title + '</div>' +
            '<div style="margin-top:10px;font-size:13px;color:#646a73;max-width:320px;text-align:center;line-height:1.6;">' + sub + '</div>' +
            '<button onclick="window.__authRetry && window.__authRetry()" style="margin-top:18px;padding:8px 24px;background:#005C3D;color:#fff;border:none;border-radius:6px;font-size:13px;cursor:pointer;">重新验证</button>';
    }

    function removeOverlay() {
        var el = document.getElementById(OVERLAY_ID);
        if (el && el.parentNode) el.parentNode.removeChild(el);
    }

    // 取身份并过滤卡片
    function applyIdentity(identity) {
        setCachedIdentity(identity);
        if (window.applyBUFilter) {
            try { setTimeout(function () { window.applyBUFilter(); }, 120); } catch (e) {}
        }
    }

    // ---------- 主流程 ----------
    function run() {
        if (isLocalEnv()) {
            console.log('[权限闸门] 本地环境，跳过鉴权');
            removeOverlay();
            return;
        }

        var key = getPageKey();
        var policy = window.AUTH_POLICY && window.AUTH_POLICY[key];

        // 1) 测试模式：__simulate_bu（管理员自测，不影响真实鉴权）
        var simBu = new URLSearchParams(location.search).get('__simulate_bu');
        if (simBu) {
            console.log('[权限闸门] 测试模式，模拟 BU =', simBu);
            applyIdentity(buildIdentity(simBu));
            removeOverlay();
            return;
        }

        // 2) 妙搭壳注入的真实部门 __dept（妙搭 HTML 应用内唯一可靠来源）
        var deptParam = new URLSearchParams(location.search).get('__dept');
        if (deptParam) {
            console.log('[权限闸门] 使用壳注入部门 __dept =', deptParam);
            var identity = buildIdentity(deptParam);
            // 页面级权限判定
            if (!isOpen(policy) && !checkAccess(identity, allowedSet(policy))) {
                renderOverlay('denied', '无权限访问', '您当前的部门不在本页授权范围内。如需开通，请联系管理员。');
                return;
            }
            applyIdentity(identity);
            removeOverlay();
            return;
        }

        // 3) 飞书客户端 / GitHub Pages 场景：旧方案 feishuSilentLogin（妙搭内 window.tt 不可用，会失败）
        if (typeof feishuSilentLogin === 'function') {
            feishuSilentLogin().then(function (userInfo) {
                console.log('[权限闸门] 飞书免登成功:', userInfo.matched_bu);
                var identity = buildIdentity(userInfo.matched_bu || '');
                if (!isOpen(policy) && !checkAccess(identity, allowedSet(policy))) {
                    renderOverlay('denied', '无权限访问', '您当前的飞书部门不在本页授权范围内。如需开通，请联系管理员。');
                    return;
                }
                applyIdentity(identity);
                removeOverlay();
            }).catch(function (err) {
                console.log('[权限闸门] 飞书免登失败（妙搭环境预期内）:', err);
                // 妙搭内无 window.tt：页面已开放则放行，卡片过滤交由 applyBUFilter（无 __dept 时 fail-closed）
                if (isOpen(policy)) {
                    removeOverlay();
                } else {
                    renderOverlay('needfeishu', '身份验证失败', '请在飞书客户端中打开本页面，或通过妙搭首页访问。');
                }
            });
            // 先显示校验中（仅受限页需要，开放页直接放行）
            if (!isOpen(policy)) renderOverlay('checking', '权限校验中…', '正在获取飞书身份信息，请稍候');
            else removeOverlay();
            return;
        }

        // 4) 无任何身份来源
        if (isOpen(policy)) {
            removeOverlay();
        } else {
            renderOverlay('needfeishu', '无权限访问', '本页面需要部门身份，请在妙搭首页或飞书客户端中打开。');
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', run);
    } else {
        run();
    }

    window.__authRetry = function () {
        try { sessionStorage.removeItem(CACHE_KEY); } catch (e) {}
        run();
    };
})();
