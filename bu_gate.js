/**
 * bu_gate.js — BU 权限门禁（纯前端方案）
 * ======================================================
 * 与 secure-content.service.ts 的 isAllowed() 逻辑一致。
 * 各 hub 页面加载此脚本后调用 applyBUFilter() 过滤卡片。
 *
 * 安全说明：这是前端 JS 门禁，可阻挡普通用户误操作，
 * 但无法阻止技术用户通过 DevTools 或直接改 URL 绕过。
 *
 * 使用方式：
 *   <script src="bu_gate.js"></script>
 *   <script>applyBUFilter();</script>
 */

// ============================================================
//  本地开发自动放行（不影响妙搭线上）：
//  仅当运行在本地环境（localhost / 127.0.0.1 / file:// 直接双击）
//  时，自动置 __BU_GATE_ALLOW_ANON=true，跳过所有权限门禁，方便
//  本地预览/编辑。线上域名（如 *.aiforce.cloud）不触发，门禁保持
//  fail-closed 生效。妙搭发布时此文件原样上传，线上不受影响。
// ============================================================
(function () {
  try {
    var _h = location.hostname;
    if (_h === 'localhost' || _h === '127.0.0.1' || location.protocol === 'file:') {
      window.__BU_GATE_ALLOW_ANON = true;
      if (window.console) {
        console.warn('[bu_gate] 本地环境自动放行（hostname=' + _h + '），权限门禁已跳过');
      }
    }
  } catch (e) {}
})();

(function() {
'use strict';

// ============================================================
//  BU 部门 ID 映射（与后端 BU_DEPT 完全一致）
//  ⚠️ MUST SYNC WITH: D:/_pub_wsjrn4fj/server/constants/bu-dept.ts
//  ⚠️ 自动校验: python check_bu_dept_sync.py
//  ⚠️ 单边改动会让前后端权限错位，CI/发布前必须跑同步校验
// ============================================================
var BU_DEPT = {
  // 总部 (hq)
  hq: [
    'od-1768efca88fb4611b75efca7140fe16b',
    'od-42e4ca3deb8b8ee5dfb4688df273ab91',
    'od-f509da72f04db456af9bc9351ed649ce',
    'od-839a5caffe1fa682e014982a1d28fcb8',
  ],
  // 常州锂源 (czly)
  czly: ['od-c8c5bc8612d60825208196a97cd0686d'],
  // 龙蟠时代 (lpsd)
  lpsd: ['od-349632b3f04edaa205990f6c96e66c26'],
  // 山东美多 (sdmd)
  sdmd: ['od-05e668aea865f92b574f366b3d976094'],
  // 法恩莱特 (felt)
  felt: ['od-2e6cc0918fbe3086ebf636680997a2f2'],
  // 三金锂电 (sjl)
  sjl:  ['od-310bdafba6cb5bdbd3300cf326878caa'],
  // 迪克化学 (dhx)
  dhx:  ['od-7a313bc06887dc30349237cb0d64ce83'],
  // 润滑油 (lhy)
  lhy:  ['od-8ad5942df92ef45ac8905b543fc38d2b'],
  // 可兰素 (kls)
  kls:  ['od-c36a380b50b52171d47b7a8f5c1f3a70'],
  // 铂源催化 (bych)
  bych: ['od-33054981612c6dc0fbbdfbb743774d1b'],
};

// ============================================================
//  全境开放白名单（方案B 2026-11-11）
//  与 _fin_whitelist.js / radar_hub RADAR_UID_WHITELIST 完全一致(273项)
//  命中白名单的账号访问任意 BU 板块页均全境放行，不受部门 ALLOWED_BU 限制
//  身份来源: 壳层 withDept() 注入的 ?__user=(数字userId) / ?__user_ou=(open_id)
// ============================================================
var _BU_GATE_WHITELIST = [
      '1853671726028836',
      '1853671881968707',
      '1853731026137096',
      '1853731029461099',
      '1853734707781963',
      '1853796337478699',
      '1853897317073940',
      '1853897663106122',
      '1854076034785287',
      '1854076475773050',
      '1854076570896458',
      '1854076699291811',
      '1854076792943703',
      '1854077503991928',
      '1854077772372087',
      '1854078574470216',
      '1854092931302506',
      '1854100088453188',
      '1854251564037223',
      '1854260139868298',
      '1854260245633060',
      '1854628765264980',
      '1854825032914074',
      '1854825034143891',
      '1854825034410164',
      '1854825158379977',
      '1854825159378009',
      '1854825159472217',
      '1854825187972360',
      '1854825317950521',
      '1854825340358808',
      '1854825340380179',
      '1854829275259258',
      '1854829413672041',
      '1854829419526291',
      '1854829788771352',
      '1854844656317722',
      '1854908524701860',
      '1855518354713673',
      '1855521317924923',
      '1855523559248937',
      '1855527575556148',
      '1855529655742570',
      '1855538590894122',
      '1855540724354090',
      '1855541991205891',
      '1855544608333083',
      '1855557990858103',
      '1855559012595835',
      '1855559012597131',
      '1855571573104823',
      '1855572715995258',
      '1855614771829800',
      '1855619886250052',
      '1855626354954247',
      '1855630897126441',
      '1855631973946387',
      '1855632262453347',
      '1855633191594180',
      '1855645403012579',
      '1855647199057113',
      '1855647635394616',
      '1855649125421255',
      '1855649299187111',
      '1855698961429689',
      '1855699876233353',
      '1855699876237321',
      '1855699876237369',
      '1855701978325145',
      '1855729240381879',
      '1855731837417610',
      '1855737378677832',
      '1855738743957860',
      '1855739529267321',
      '1855739556703579',
      '1855739556709403',
      '1855740483605675',
      '1855744269099031',
      '1855747926262900',
      '1855781537179769',
      '1855792535144873',
      '1855813205591226',
      '1855813205720219',
      '1855814534615140',
      '1855814593951795',
      '1855814649715866',
      '1855814679915643',
      '1855814681417843',
      '1855814681425987',
      '1855814772421755',
      '1855814813335607',
      '1855977218200647',
      '1855982263681208',
      '1858060238086375',
      '1858146297345255',
      '1858516037473348',
      '1859783032559656',
      '1864851366037528',
      '1864854134285418',
      '1866758100988995',
      '1870920504564777',
      '1873738845627561',
      '1874364472678778',
      '1875090111044792',
      '1876902118608967',
      '1876902338380947',
      '1878445624161306',
      '1878808281977876',
      '1880073827146842',
      '7595021657568185305',
      'ou_065a7da0c6d4ef9ee3707dc03a8d34c7',
      'ou_0916215ee6cab1ad73f517571ec26cd0',
      'ou_0acf76885a7ec5b42bb8b17f6d78c9f5',
      'ou_0ed31354b2e3f903205bc392cc21c515',
      'ou_11bcdf378f83304698cea3023498202a',
      'ou_12c0867b26f109721d66731280c5e909',
      'ou_16742f1519fedd8e595071522d384bfa',
      'ou_183b256152f0193f519fb1ed5912435c',
      'ou_1b39032475c4c427308cc3eec01e4177',
      'ou_1b55b338f8e687132239d1aabd289bc1',
      'ou_1eba03bca7f7b61c89ef746eb435a949',
      'ou_2092b14e168701847893a11f58664602',
      'ou_22dfe3e6b7bcfe3f9e967be3735be061',
      'ou_22ee4eeab8d10a2759aef2251510f7e5',
      'ou_2707d4310b9700d2dffd27df5a64e7e0',
      'ou_2b9fb0a9498bfae48deef01f8cbebd6f',
      'ou_2c4b151dafd6f8d6b7ff6a2adf4f338b',
      'ou_2ca3186d41b281bf2c1534d2fa68cd6b',
      'ou_2ee364f5e8116f921167b55093e2ba68',
      'ou_31a4be7773b5d93ba9dda293ef7b9d00',
      'ou_330431f60150a332568780def656d150',
      'ou_3598a20d5cf0b421a88842d98a282a5f',
      'ou_39e1bf7a799310f2ec945b50f05ce0e0',
      'ou_3a163393d7fc4166824821ebac140896',
      'ou_3bde2132b0f6663eed3d0c1e9ea5788b',
      'ou_3d2202006807d8817da57e5341168cda',
      'ou_4194e4aaab5feb774e39d82236403d8b',
      'ou_41e8c788b0f6c1f377db8e5c041b5fb3',
      'ou_430a0cdc870f87d43fe0161f5424c64e',
      'ou_4322ac91f634cb9887e78c93fa1e4282',
      'ou_43c185f29a77dede58bba5282a0bd6b4',
      'ou_43ef8eb24b3acb1bc9a8a18cd07cc127',
      'ou_448bcd21db611fe3b598a2ffd3888fcf',
      'ou_464c175c2e8fe6c950f3413df8e69c63',
      'ou_4661e6ca7405e152fe4d1a5efc441494',
      'ou_479eae8fe1961a3a6f5c5deb621799c2',
      'ou_4a8c6c215295665c20d47acd83464375',
      'ou_4db6692d368cf809fd9336400b6ec883',
      'ou_4ff7b61744aa55b4785f7d63ed2d9ab0',
      'ou_5788a13c592fb332f8c63b8c081997b6',
      'ou_59bbd7e5c4954dab75be8d8ed156cec2',
      'ou_59e571b4898be2c07cca6086a0666465',
      'ou_60eff85d85886f8c2a210f727372f83b',
      'ou_662ab90a41c18f20c6ffc6f870646855',
      'ou_6657994dfd0308d7b2791e702ea8f152',
      'ou_672e415c6a808c5081978c44d5593977',
      'ou_67a658f18682c13d296954a3f9c295da',
      'ou_729fb31c32edb018695105c430ffd1e4',
      'ou_740c3b8dde2ab3a5cb28dc3dbe119fb0',
      'ou_748911bdbe3ee2a7ae29f9b7332c5072',
      'ou_74cb53d32577788d4acd3026d13be221',
      'ou_77a6429dba06e8d776314cf3138412f0',
      'ou_7da69ee65f57e0a36f69b7cafbfade66',
      'ou_8057e72a43993f61ad0e35666040ec05',
      'ou_874fa46b5b33838b90207d7b069868d7',
      'ou_88fd222f74a794a0ea5de4e4c7c27f37',
      'ou_8abca9947fdbb2b72ef3d49db70c1a43',
      'ou_95027592399868b2f3f147def1a844ce',
      'ou_96104dc81c82e9fae546ded715c9004e',
      'ou_96d7f525ba011371c7e09181ce8f3870',
      'ou_98c65b333452d1e3798a3214e48139f5',
      'ou_98ebf3b0e79b73b366c3f83ae905d0cb',
      'ou_9f0b3575da0c20fc8ccfd347bdf731d9',
      'ou_a1084211fdaf786411ed823c713e5e40',
      'ou_a3df5317975ed1a56185f5d8ff15fdfe',
      'ou_a60b003bb6603ecc2fccbb9fe340f281',
      'ou_a90c34308d467e52c665f36b47cfc420',
      'ou_aa22a652651bb4926c564c617959914b',
      'ou_aa89a4ddc64894bd20b22d867fed3126',
      'ou_ab4420e8dab02cc22ccc2822eb9a2257',
      'ou_ab9301fc8e45d979bcbda9d3d9e295f9',
      'ou_ac7c4c8d50b4fdac80faf02bc1284ec7',
      'ou_aea9c1557370ddeb6467994e089ef0cf',
      'ou_b07cee4948399344a1557156c054bfff',
      'ou_b14ba62f07e6e0987b6cd0ca64c36082',
      'ou_b1ba7e588daabef3468dacf7c9db6f1f',
      'ou_b1d148e3beb6f53109e962501b1da1ce',
      'ou_b231c115aff06371da66880e30b8b346',
      'ou_b2463b68519ee7398bbbfaff5cbadd75',
      'ou_b2b71b472a931073c874748d203810d8',
      'ou_b46f33c6fe640a8a4a6fca055db04d5f',
      'ou_b5995f0be6f4b6657e2e5d07bd12cd22',
      'ou_c2d08ea58ecd136c35ffbb53a1dc1317',
      'ou_c387ceaf2816163ef4b6bd611be89212',
      'ou_c8de1357d4335e6eb812bd78c6a3434d',
      'ou_caff64ce666b800126f932624fdce9fa',
      'ou_cc4c05017baacfe0a11641c89b4da176',
      'ou_cd1e53ecc31239205ea6896bb09f377e',
      'ou_cea835010d977cea9928c5c21487b8fd',
      'ou_d23b8f36dbd065418dd771f33238b17f',
      'ou_d4848f50c990afab3a28bd3b513c911d',
      'ou_d647a4472f8afad652836a74d8211a13',
      'ou_d67bed688395d83f64fa8a8d7c4e1d36',
      'ou_d9ba8189dca422bc677e87f7e3f5d80a',
      'ou_dd356014164961669ff63981457d7a46',
      'ou_de450beaf1f08edb2b081762be8cb50f',
      'ou_e065541522f72f6f5b472f7242c4708f',
      'ou_e227ecae1bf0b3fdec1c71177d0672fe',
      'ou_e46f132384e9dda4b506e8b4fcfa46d8',
      'ou_e5ed5b14b37bf2d35c5158fbf5dcba16',
      'ou_e610318307e335b49eb6b4d0b7906b5d',
      'ou_e7e1bf5f90727aaa16a811015226c174',
      'ou_e8550896b490ed8c345cfa4199b63f59',
      'ou_eb5ffa958098e879a8fd99e6d1df0ff5',
      'ou_edf31c278718a66f78357084a22cda55',
      'ou_f230f7ad1167e0f42f361f80db479edc',
      'ou_f55aac89667fc77e2f4853145e3eafa3',
      'ou_f950751d669a06dd16b31c2493bdecad',
      'ou_f96f597683ce8e8f1c698aff1a9a478e',
      'ou_faaa7e850bfe7b13219ea227bce48a82',
      'ou_fd862a46b80798ce4ed97d9d89df5817',
      'ou_fddae3f2ae364baf1de4972497b62079',
      '1854823934963863',
      '1853671560354823',
      '7589910160420637874',
      '1858516550554664',
      'ou_9e7899a7e79251fc83ce64122a024d6e',
      'ou_3897e64d72af1edd4637e51d1baa4d2c',
      'ou_13ac71b712780d7e1dffe2361a380b10',
      '7589938135119744185',
      '7598822772604701656',
      'ou_78e0dba3ff382df7c11dcd07ea2255f0',
      'ou_378cbda6fd8f29c33d77ca00968efccc',
      '1855557990837319',
      'ou_8273df06a2e6d4f07eacdf94f3d54210',
      '7591392573697101019',
      '1855740621171049',
      '1853820764768297',
      'ou_fa1bef9df439e178881a15958299be12',
      '1855747926262916',
      'ou_64217fc9e76e95ca13a26c0c4a5b665d',
      'ou_18b2bb7a7d714169d14e7e33ed972c95',
      '1853672185562147',
      'ou_fabe521eb5c95d66d1adbb68c3b82ba4',
      'ou_086031b5c74a4e48df4f40e20f1eb60a',
      'ou_f157e4ae9bf23079a5510b8b834441cb',
      '1854256665146379',
      'ou_ca5ae5bec9884ac71ddddf0e141c0008',
      'ou_12015bf9c1d120116e6a01c022051130',
      'ou_9a7dac705546f1795274a930a4e55fc5',
      'ou_178a5a969ca5c2d96c105d6ecbe4add0',
      'ou_a4bcdc6b008895e949555eba6e3c5f84',
      'ou_e931329a2476cd3421f3f2e3b7bf0968',
      '1853671554747412',
      '1873737347397690',
      '1854901442283527',
      'ou_a373984e177449d23e87afc9586f8add',
      '1870656651080855',
      'ou_7fc1e7040cb82b610d4a68a74b360bcc',
      '7592890122870410205',
      '1854063571401780',
      '1853672258053256',
      'ou_c0d1e422fada6770cb7da5069e96abbc',
      'ou_8c521dd1993d79d179c08c59e3630a3f',
      '1853671726028852',
      'ou_56eccba543ddde0a16d4b9a137162f71',
      '1854256510956890',
      'ou_f42b96947e30bb5c881e0fe5ac9e5ca0',
      'ou_7b5b70416a1495c478f1b41956c3b1ed',
      'ou_3a3aa1852afdb9bdb35adb75af7573a4',
      'ou_509fff2ec74188dab2ad06db62219546',
      'ou_5e25168df72b0db0c625d4f3321911a5',
      'ou_acac9d67fb8333f6b25287600092d733'
];

// 读取当前账号身份（数字 userId + open_id），从 query / hash 提取
function _buGateCurrentAccount() {
  var s = location.search + '&' + location.hash.replace(/^#/, '');
  var uid = '', ou = '';
  var m;
  m = s.match(/[?&](?:__user|uid)=([^&]+)/); if (m) uid = decodeURIComponent(m[1]);
  m = s.match(/[?&]__user_ou=([^&]+)/); if (m) ou = decodeURIComponent(m[1]);
  return { uid: uid, ou: ou };
}

// 判断当前账号是否在全境白名单内
function isAccountWhitelisted() {
  try {
    var a = _buGateCurrentAccount();
    if (a.uid && _BU_GATE_WHITELIST.indexOf(a.uid) >= 0) return true;
    if (a.ou && _BU_GATE_WHITELIST.indexOf(a.ou) >= 0) return true;
  } catch (e) {}
  return false;
}

// ============================================================
//  页面 BU class 名 → 内部 BU ID 映射
//    （各页面使用的 BU 命名不一致）
// ============================================================
var BU_ALIAS = {
  // index_v3.html inline_03.js 使用的命名
  lubricant: 'lhy',
  kelan:      'kls',
  dkhx:       'dhx',
  // radar_hub.html 使用的命名
  sjld:       'sjl',
};

// ============================================================
//  isAllowed() — 与后端完全一致
// ============================================================
function parseDeptIds(deptStr) {
  if (!deptStr) return [];
  return deptStr.split(',').map(function(s) { return s.trim(); }).filter(Boolean);
}

// 策略（2026-07-30 调整为 fail-closed）：已识别身份按 BU 收窄；
// 未映射部门在 applyBUFilter 入口即被 __buGateDenyAll 拒绝（隐藏全部+提示）。
// 本函数内"无部门身份/未知卡片BU→显示"仅服务于本地预览与发布校验（无 __dept 场景）。
function isAllowed(bu, userDeptIds) {
  // 方案B：白名单账号全境放行（优先于部门判定）
  if (isAccountWhitelisted()) { return true; }
  // 无部门身份 → 显示全部（故障安全，杜绝白屏）
  if (!userDeptIds || !userDeptIds.length) return true;
  // hq/all 速记令牌 → 显示全部（兼容全局拦截设置的 __dept=hq）
  if (userDeptIds.indexOf('hq') >= 0 || userDeptIds.indexOf('all') >= 0) return true;
  // HQ 可见全部（真实OD ID）
  if (userDeptIds.some(function(d) { return BU_DEPT.hq.indexOf(d) >= 0; })) return true;
  var allowed = BU_DEPT[bu];
  // 未知 BU（映射表里没有）→ 显示（故障安全，避免误隐藏）
  if (!allowed) return true;
  return userDeptIds.some(function(d) { return allowed.indexOf(d) >= 0; });
}

// ============================================================
//  内部 ID 解析
// ============================================================
function toInternalId(className) {
  return BU_ALIAS[className] || className;
}

function isSkippedClass(name) {
  // 跳过公共/非BU类名
  var skip = ['allbu-card-loading', 'allbu-card', 'dept-card', 'no-auth-card'];
  return skip.indexOf(name) >= 0;
}

// ============================================================
//  从 URL、hash 或 sessionStorage 获取当前部门 ID
// ============================================================
function getCurrentDeptId() {
  // ====== 调试日志 ======
  if (window.console) {
    console.log('[bu_gate] getCurrentDeptId, location.search=', location.search, 'location.hash=', location.hash);
  }
  // 1. 优先从 hash 读取（#dept=xxx，Miaoda 网关重写 URL 时会吞 query，但 hash 保留）
  var m = location.hash.match(/[#&]dept=([^&]+)/);
  if (m) {
    var deptId = decodeURIComponent(m[1]);
    // 自动保存到 sessionStorage（解决页面刷新后丢失问题）
    try { sessionStorage.setItem('__dept', deptId); } catch(e){}
    if (window.console) {
      console.log('[bu_gate] 从hash读取dept=', deptId);
    }
    return deptId;
  }
  m = location.search.match(/[?&]__dept=([^&]+)/);
  if (m) {
    var deptId = decodeURIComponent(m[1]);
    // 自动保存到 sessionStorage（解决页面刷新后丢失问题）
    try { sessionStorage.setItem('__dept', deptId); } catch(e){}
    // ====== 调试日志 ======
    if (window.console) {
      console.log('[bu_gate] 从URL读取__dept=', deptId);
    }
    return deptId;
  }
  m = location.search.match(/[?&]departmentId=([^&]+)/);
  if (m) {
    var deptId2 = decodeURIComponent(m[1]);
    try { sessionStorage.setItem('__dept', deptId2); } catch(e){}
    if (window.console) { console.log('[bu_gate] 从URL读取departmentId=', deptId2); }
    return deptId2;
  }
  // 兼容门户下发的 ?tier=<BU代码>（如 tier=felt / tier=HQ），映射为部门 ID
  m = location.search.match(/[?&]tier=([^&]+)/);
  if (m) {
    var tier = decodeURIComponent(m[1]).trim();
    var tierKey = tier.toLowerCase();
    // 修复：tier=HQ 时返回 HQ 的第一个部门 ID（而不是字符串 'hq'）
    var mappedId;
    if (tierKey === 'hq' || tierKey === 'all') {
      mappedId = BU_DEPT.hq[0];
    } else {
      mappedId = BU_DEPT[toInternalId(tierKey)] && BU_DEPT[toInternalId(tierKey)][0];
    }
    if (mappedId) {
      try { sessionStorage.setItem('__dept', mappedId); } catch(e){}
      if (window.console) { console.log('[bu_gate] 从URL读取tier=', tier, '→ deptId=', mappedId); }
      return mappedId;
    }
  }
  // 从 sessionStorage 中读取（兼容 '_dept' 与 '__dept' 两种键名）
  var _dept, __dept;
  try {
    _dept = sessionStorage.getItem('_dept');
    __dept = sessionStorage.getItem('__dept');
  } catch(e) { _dept = ''; __dept = ''; }
  // ====== 调试日志 ======
  if (window.console) {
    console.log('[bu_gate] sessionStorage读取: _dept=', _dept, ', __dept=', __dept);
  }
  try { return _dept || __dept || ''; } catch(e) { return ''; }
}

// ============================================================
//  fail-closed 拒绝：未映射部门 → 隐藏全部卡片并显示无权限提示
//  （2026-07-30 应用户要求，取消"未识别降级放行"）
// ============================================================
function __buGateDenyAll(containerSelector, userDeptIds) {
  var container = containerSelector ? document.querySelector(containerSelector) : document;
  if (container) {
    var cards = container.querySelectorAll('[class*="allbu-card"], [class*="dept-card"], [id^="card-"], .guide-card[data-bu]');
    if (!cards.length && container !== document) cards = container.children;
    Array.prototype.forEach.call(cards, function(card) {
      card.style.display = 'none';
      card.classList.add('bu-gate-hidden');
    });
  }
  // 显示无权限提示（只插一次），避免被误认为页面故障
  if (!document.getElementById('bu-gate-deny-tip')) {
    var tip = document.createElement('div');
    tip.id = 'bu-gate-deny-tip';
    tip.style.cssText = 'margin:60px auto;max-width:520px;padding:28px 32px;text-align:center;'
      + 'background:#fff;border:1px solid #e5e7eb;border-radius:12px;box-shadow:0 2px 12px rgba(0,0,0,.06);'
      + 'font-size:15px;color:#374151;line-height:1.8;';
    tip.innerHTML = '<div style="font-size:34px;margin-bottom:8px;">&#128274;</div>'
      + '<div style="font-weight:600;font-size:17px;margin-bottom:6px;">无权限查看</div>'
      + '<div>您所在的部门尚未开通本页面的访问权限。<br>如需开通，请联系管理员。</div>';
    var host = (containerSelector && document.querySelector(containerSelector)) || document.body;
    if (host) host.appendChild(tip);
  }
  if (window.console) {
    console.warn('[bu_gate] fail-closed 拒绝：部门未映射，已隐藏全部内容。deptIds=', userDeptIds);
  }
}

// ============================================================
//  核心函数：applyBUFilter()
//   扫描页面上所有带 BU class 名的卡片元素，
//   根据当前用户部门 ID，隐藏无权访问的卡片。
//
//   selector: 卡片容器选择器（如 '#allbuGrid' 或 '#grid-main'）
//   如果不传，扫描整个 document
// ============================================================
window.applyBUFilter = function(containerSelector) {
  // 方案B：白名单账号全境开放，跳过 BU 卡片过滤
  if (isAccountWhitelisted()) {
    try { __buGatePropagate(getCurrentDeptId() || ''); } catch (e) {}
    if (window.console) { console.warn('[bu_gate] 白名单账号全境开放，跳过BU过滤'); }
    return;
  }
  var deptId = getCurrentDeptId();
  // ====== 调试日志 ======
  if (window.console) {
    console.log('[bu_gate] applyBUFilter 被调用, deptId=', deptId, 'container=', containerSelector);
  }
  // ====== 调试结束 ======
  if (!deptId) {
    // 2026-07-31 改为 fail-closed：无部门 ID（直接输入子页 URL、参数丢失等）
    // 一律拒绝，避免"未带参数即可看到全部内容"的越权泄露。
    // 本地预览可在页面加载前设置 window.__BU_GATE_ALLOW_ANON = true 临时放行。
    if (window.__BU_GATE_ALLOW_ANON === true) {
      if (window.console) { console.warn('[bu_gate] 本地预览模式放行（__BU_GATE_ALLOW_ANON）'); }
      return;
    }
    if (window.console) {
      console.warn('[bu_gate] fail-closed：未取得部门ID，已隐藏全部内容');
    }
    __buGateDenyAll(containerSelector, []);
    return;
  }

  var userDeptIds = parseDeptIds(deptId);
  // 2026-07-30 用户要求改为 fail-closed：部门ID无法识别为任何已知BU/HQ → 隐藏全部内容并提示无权限
  var _recognized = userDeptIds.some(function(d){
    if (d === 'hq' || d === 'all') return true;
    if (BU_DEPT.hq.indexOf(d) >= 0) return true;
    for (var _b in BU_DEPT) { if (_b === 'hq') continue; if (BU_DEPT[_b].indexOf(d) >= 0) return true; }
    return false;
  });
  if (!_recognized) { __buGateDenyAll(containerSelector, userDeptIds); return; }
  var container = containerSelector
    ? document.querySelector(containerSelector)
    : document;

  if (!container) return;

  // 找出所有可能带 BU class 的卡片
  var cards = container.querySelectorAll('[class*="allbu-card"], [class*="dept-card"], [id^="card-"], .guide-card[data-bu]');
  if (!cards.length) {
    // 后备：直接将所有子元素视为卡片
    cards = container.children;
  }

  // ====== 调试日志 ======
  if (window.console) {
    console.log('[bu_gate] 找到卡片数量=', cards.length, 'userDeptIds=', userDeptIds);
    for (var _i = 0; _i < cards.length; _i++) {
      var _c = cards[_i];
      console.log('[bu_gate] 卡片' + _i + ': id=' + _c.id + ', className=' + _c.className + ', data-bu=' + _c.getAttribute('data-bu'));
    }
  }
  // ====== 调试结束 ======

  var total = cards.length;
  var hiddenCount = 0;
  Array.prototype.forEach.call(cards, function(card) {
    var buId = null;
    // 方法1: 从 class 中识别 BU
    var classes = (card.className || '').split(/\s+/);
    for (var i = 0; i < classes.length; i++) {
      var c = classes[i];
      if (isSkippedClass(c)) continue;
      var internalId = toInternalId(c);
      if (BU_DEPT[internalId]) {
        buId = internalId;
        break;
      }
    }
    // 方法2: 从 id 中识别 (id="card-czly")
    if (!buId) {
      var id = (card.id || '');
      for (var bu in BU_DEPT) {
        if (bu === 'hq') continue;
        if (id.indexOf(bu) >= 0 || id.indexOf('card-' + bu) >= 0) {
          buId = bu;
          break;
        }
      }
    }
    // 方法3: 从 data-bu 属性识别（经别名映射 toInternalId 转换，如 sjld→sjl）
    if (!buId) {
      buId = toInternalId(card.getAttribute('data-bu') || '');
    }
    if (!buId || buId === 'hq') return;

    if (!isAllowed(buId, userDeptIds)) {
      card.style.display = 'none';
      // 添加标记以便调试
      card.classList.add('bu-gate-hidden');
      hiddenCount++;
    }
  });

  // ============================================================
  //  根因自愈（从源头杜绝“闪正常再空白”）：
  //  若过滤后【整页所有卡片都被隐藏】，几乎可判定为门禁误判
  //  （正常用户至少应看到自己 BU 的卡片，绝不至于整页为空）。
  //  此时自动回退为“显示全部”——无论 isAllowed 将来怎么写错，
  //  页面都不可能再因门禁逻辑而变空白。
  // ============================================================
  // 2026-07-31 修正：原"自愈"逻辑在整页被隐藏时回退为显示全部，
  // 等价于对无权部门开放全量内容（越权泄露）。现改为显示无权限提示。
  if (total > 0 && hiddenCount === total) {
    __buGateDenyAll(containerSelector, userDeptIds);
    if (window.console) {
      console.warn('[bu_gate] 过滤后 0 可见 → 显示无权限提示（不再回退显示全部）。deptIds=', userDeptIds);
    }
  }

  // 过滤完成后，为同源链接续传部门参数，保证子页刷新/新开标签仍受门禁
  try { __buGatePropagate(deptId); } catch (e) {}
};

// ============================================================
//  参数续传：把 __dept 附加到本页所有同源链接上
//  （解决 index_v3 → radar_hub → radar_detail 跳转后参数丢失，
//    以及新标签页打开时 sessionStorage 不共享的问题）
// ============================================================
function __buGatePropagate(deptId) {
  if (!deptId) return;
  var links = document.querySelectorAll('a[href]');
  Array.prototype.forEach.call(links, function(a) {
    var href = a.getAttribute('href') || '';
    if (!href || href.charAt(0) === '#') return;
    if (/^(javascript:|mailto:|tel:|data:)/i.test(href)) return;
    // 仅处理同源链接
    if (/^https?:\/\//i.test(href) && href.indexOf(location.origin) !== 0) return;
    if (href.indexOf('__dept=') >= 0) return;
    var hashIdx = href.indexOf('#');
    var hash = hashIdx >= 0 ? href.slice(hashIdx) : '';
    var base = hashIdx >= 0 ? href.slice(0, hashIdx) : href;
    var sep = base.indexOf('?') >= 0 ? '&' : '?';
    a.setAttribute('href', base + sep + '__dept=' + encodeURIComponent(deptId) + hash);
  });
}

// ============================================================
//  工具函数：暴露给页面使用的 API
// ============================================================
  window.BU_GATE = {
    isAllowed: isAllowed,
    isAccountWhitelisted: isAccountWhitelisted,
    getCurrentDeptId: getCurrentDeptId,
    parseDeptIds: parseDeptIds,
    propagate: __buGatePropagate,
    denyAll: __buGateDenyAll,
    BU_DEPT: BU_DEPT,
  };

  // 页面就绪后自动续传一次参数（即使该页未调用 applyBUFilter）
  (function autoPropagate() {
    var run = function() { try { __buGatePropagate(getCurrentDeptId()); } catch (e) {} };
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', run);
    } else {
      run();
    }
  })();

  // 兼容旧 report 页对裸 isAllowed / getCurrentDeptId 的引用
  // （这些页面用 `return isAllowed && isAllowed(bu, ids)` 调用；若不暴露裸函数，
  //  浏览器会因 isAllowed 为 undefined 而始终判定"无权限"，导致已授权用户也被拒。
  //  暴露后，所有 report 页门禁恢复正常工作，无需逐文件修改。）
  window.isAllowed = isAllowed;
  window.getCurrentDeptId = getCurrentDeptId;
  window.parseDeptIds = parseDeptIds;

})();
