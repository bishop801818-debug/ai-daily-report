/**
 * ============================================================
 * 雷达看板 - 单一配置源
 * ============================================================
 * 所有 BU 的元数据、权重、维度定义、KPI 子项、D1 子权重
 * 统一在此文件定义，radar_hub.html 和 radar_detail_*.html 均引用此文件。
 *
 * 使用方式：
 *   在 HTML 中通过 <script src="_radar_scoring_config.js"></script> 引入
 *   然后通过 BU_CONFIG[buId] 访问对应 BU 的配置
 *
 * 新增 BU：只需在此文件添加一条记录
 * 调整权重/维度：只需修改此文件
 * ============================================================
 */

var BU_CONFIG = {
    // ============================================================
    // 迪克化学（dhx）— 试点 BU
    // ============================================================
    dhx: {
        name: '迪克化学',
        subtitle: '汽车化学品 · 冷却液 · 制动液',
        category: 'lithium',
        color: '#7986cb',

        // 六维权重（%），总和=100
        weights: [20, 22, 18, 15, 15, 10],

        // 维度中文名称（Tab1 雷达图标签 + Tab3 面板标题）
        dimNames: ['战略执行力', '经营效益', '运营效率', '技术创新力', '风险合规', '组织活力'],

        // 各维度 KPI 子项名称（Tab2 柱状图标签）
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '毛利率', '费用控制率'],
            d2: ['冷却液销售', '制动液销售', '防冻液销售', '其他化学品'],
            d3: ['准时交付率', '存货周转率', '应收账款天数', '采购降本'],
            d4: ['新产品开发', 'OEM认证', '技术降本', '研发费用率'],
            d5: ['质量体系', '环保合规', '客户投诉率', '供应商审核'],
            d6: ['AI项目立项', '新客户开发', '人才引进', '数字化项目'],
        },

        // D1 内部子指标权重（%），用于自动计算 D1 得分
        // 迪克化学：D1 = 收入达成率30% + 利润达成率30% + 毛利率25% + 费用控制率15%
        d1Weights: [30, 30, 25, 15],
    },

    // ============================================================
    // 可兰素（kls）— 车用尿素
    // ============================================================
    kls: {
        name: '可兰素',
        subtitle: '车用尿素',
        category: 'lithium',
        color: '#d35400',
        weights: [18, 22, 15, 22, 15, 8],
        dimNames: ['核心考核', '经营效益', '运营效率', '技术创新', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['产量', '营收', '净利润', '毛利率'],
            d2: ['尿素OEE', '维修费降本', '物流降本', '采购降本'],
            d3: ['总库存', '超期库存', '吨维修费', '能耗降本'],
            d4: ['来料合格率', '成品合格率', '市场抽检', 'CNAS进度'],
            d5: ['安全事故', '环保违规', '诉讼案件', '隐患整改率'],
            d6: ['网点开发', '电商出库', '干部述职', '数字化项目'],
        },
        d1Weights: [25, 30, 25, 20],
    },

    // ============================================================
    // 润滑油（lhy）
    // ============================================================
    lhy: {
        name: '润滑油',
        subtitle: '润滑油 · 冷却液 · 海外市场',
        category: 'lithium',
        color: '#c0392b',
        weights: [18, 22, 15, 22, 15, 8],
        dimNames: ['核心考核', '经营效益', '运营效率', '技术创新', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '毛利率', '费用控制率'],
            d2: ['冷却液销售', '油品销售', '海外市场', '玻璃水销售'],
            d3: ['一次合格率', '单吨能耗', '期间费用率', '库存周转'],
            d4: ['新产品配方', 'OEM认证', '技术服务', '国六适配'],
            d5: ['环保合规', '安全培训', '绿色工厂', '客户投诉率'],
            d6: ['AI项目立项', '新市场开拓', '数字化项目', '文章发布'],
        },
        d1Weights: [30, 30, 25, 15],
    },
    // ============================================================
    // 湖北绿瓜（lvgu）— 日化清洁 · 电商（2026-10 起归润滑油事业部，润滑油页第二主体）
    // ============================================================
    lvgu: {
        name: '湖北绿瓜',
        subtitle: '日化清洁 · 电商直播 · 自有品牌',
        category: 'consum',
        color: '#27ae60',
        weights: [15, 25, 20, 15, 15, 10],
        dimNames: ['核心考核', '经营效益', '运营效率', '技术创新', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '毛利率', '费用控制率'],
            d2: ['营业收入', '净利润', '毛利率', 'ROE'],
            d3: ['产能利用率', '吨人工', '能耗', '呆滞去化'],
            d4: ['新品开发', '客户拓展', '配方研发', '项目推进'],
            d5: ['安环合规', '诉讼', '隐患整改', '劳动风险'],
            d6: ['人均产值', '人工占比', '员工流失', '培训考核'],
        },
        d1Weights: [30, 30, 25, 15],
    },

    // ============================================================
    // 山东美多（sdmd）
    // ============================================================
    sdmd: {
        name: '山东美多',
        subtitle: '动力电池回收',
        category: 'lithium',
        color: '#215732',
        weights: [18, 18, 20, 15, 18, 11],
        dimNames: ['核心KPI', '经营效益', '运营效率', '技术创新力', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '成本控制率', '回款率'],
            d2: ['碳酸锂销量', '修复LFP交付', '磷铁液交付', '元明粉销售'],
            d3: ['碳酸锂投料', '碳酸锂产出', '磷铁液产出', '加工成本'],
            d4: ['在研课题', 'MCU项目', 'MCU降本', '技改项目'],
            d5: ['隐患整改率', '安全教育', '排查隐患', '应急演练'],
            d6: ['AI项目立项', '企业荣誉', 'IATF审核', '5S覆盖率'],
        },
        d1Weights: [35, 35, 15, 15],
    },

    // ============================================================
    // 常州锂源（czly）
    // ============================================================
    czly: {
        name: '常州锂源',
        subtitle: '磷酸铁锂正极材料',
        category: 'lithium',
        color: '#064e3b',
        weights: [20, 20, 18, 17, 13, 12],
        dimNames: ['核心考核', '经营效益', '运营效率', '技术创新', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '毛利率', '期间费用率'],
            d2: ['铁锂销量', '回收业务', '海外市场', '新品导入'],
            d3: ['产能利用率', '一次合格率', '单吨能耗', '存货周转'],
            d4: ['新产品开发', '技术降本', '客户认证', '研发投入'],
            d5: ['安全培训', '环保合规', '质量体系', '客户投诉率'],
            d6: ['AI项目', '新市场', '人才培养', '数字化'],
        },
        d1Weights: [30, 30, 25, 15],
    },

    // ============================================================
    // 龙蟠时代（lpsd）
    // ============================================================
    lpsd: {
        name: '龙蟠时代',
        subtitle: '碳酸锂',
        category: 'lithium',
        color: '#2e75b6',
        weights: [20, 20, 18, 17, 13, 12],
        dimNames: ['核心考核', '经营效益', '运营效率', '技术创新', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '毛利率', '期间费用率'],
            d2: ['碳酸锂销售', '回收业务', '海外市场', '新品导入'],
            d3: ['产能利用率', '一次合格率', '单吨能耗', '存货周转'],
            d4: ['新产品开发', '技术降本', '客户认证', '研发投入'],
            d5: ['安全培训', '环保合规', '质量体系', '客户投诉率'],
            d6: ['AI项目', '新市场', '人才培养', '数字化'],
        },
        d1Weights: [30, 30, 25, 15],
    },

    // ============================================================
    // 法恩莱特（felt）
    // ============================================================
    felt: {
        name: '法恩莱特',
        subtitle: '电解液',
        category: 'lithium',
        color: '#7b2d8b',
        weights: [15, 20, 22, 18, 15, 10],
        dimNames: ['核心考核', '经营效益', '运营效率', '技术创新', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '毛利率', '期间费用率'],
            d2: ['电解液销售', '溶剂销售', '添加剂销售', '海外业务'],
            d3: ['产能利用率', '一次合格率', '单吨能耗', '存货周转'],
            d4: ['新产品开发', '技术降本', '客户认证', '研发投入'],
            d5: ['安全培训', '环保合规', '质量体系', '客户投诉率'],
            d6: ['AI项目', '新市场', '人才培养', '数字化'],
        },
        d1Weights: [30, 30, 25, 15],
    },

    // ============================================================
    // 三金锂电（sjld）
    // ============================================================
    sjld: {
        name: '三金锂电',
        subtitle: '三元前驱体',
        category: 'lithium',
        color: '#34495e',
        weights: [15, 18, 15, 17, 25, 10],
        dimNames: ['核心考核', '经营效益', '运营效率', '技术创新', '风险合规', '组织活力'],
        kpiLabels: {
            d1: ['收入达成率', '利润达成率', '毛利率', '期间费用率'],
            d2: ['三元前驱体', '硫酸钴镍', '硫酸锰', '回收料'],
            d3: ['产能利用率', '一次合格率', '单吨能耗', '存货周转'],
            d4: ['新产品开发', '技术降本', '客户认证', '研发投入'],
            d5: ['安全培训', '环保合规', '质量体系', '客户投诉率'],
            d6: ['AI项目', '新市场', '人才培养', '数字化'],
        },
        d1Weights: [30, 30, 25, 15],
    },
};

// ============================================================
// 通用工具函数（供 radar_detail_*.html 调用）
// ============================================================

/**
 * 计算 D1 维度分数
 * 根据 kpis.d1 数组和该 BU 的 d1Weights 自动加权计算
 * @param {string} buId - BU ID，如 'dhx', 'kls'
 * @param {number[]} kpiArr - kpis.d1 数组 [达成率1, 达成率2, 达成率3, 达成率4]
 * @returns {number} D1 分数（0-100，四舍五入）
 */
function calcD1(buId, kpiArr) {
    var cfg = BU_CONFIG[buId];
    if (!cfg || !cfg.d1Weights) return null;
    var w = cfg.d1Weights;
    if (!kpiArr || kpiArr.length !== w.length) {
        console.warn('[calcD1] buId=' + buId + ', kpiArr 长度不匹配，期望' + w.length + '个，实际' + (kpiArr ? kpiArr.length : 'null'));
        return null;
    }
    var score = kpiArr.reduce(function(s, v, i) { return s + v * w[i] / 100; }, 0);
    return Math.round(score);
}

/**
 * 计算综合评分
 * @param {string} buId - BU ID
 * @param {object} dims - { d1, d2, d3, d4, d5, d6 }
 * @returns {number} 综合分（0-100，四舍五入）
 */
function calcTotalScore(buId, dims) {
    var cfg = BU_CONFIG[buId];
    if (!cfg) return null;
    var wts = cfg.weights;
    var DIM_KEYS = ['d1', 'd2', 'd3', 'd4', 'd5', 'd6'];
    var score = DIM_KEYS.reduce(function(s, k, i) {
        return s + (dims[k] || 0) * wts[i] / 100;
    }, 0);
    return Math.round(score);
}

// ============================================================
// BU_SCORE_DETAIL: 各BU雷达分数历史数据（供详情页使用）
// ============================================================
window.BU_SCORE_DETAIL = {
  "czly": {
    "2026-03": {
      "dims": {
        "d1": 62,
        "d2": 44,
        "d3": 75,
        "d4": 55,
        "d5": 98,
        "d6": 50
      },
      "kpis": {
        "d1": [
          47,
          78,
          0,
          104
        ],
        "d2": [
          42,
          50,
          85,
          90
        ],
        "d3": [
          42,
          99,
          81,
          77
        ],
        "d4": [
          50,
          60,
          60,
          50
        ],
        "d5": [
          99,
          100,
          100,
          100
        ],
        "d6": [
          0,
          50,
          60,
          50
        ]
      },
      "_kpiComparison": {
        "title": "3月核心KPI达成率",
        "period": "2026年3月",
        "items": [
          {
            "name": "销量(吨)",
            "budget": 25328,
            "target": 25328,
            "actual": 9404,
            "unit": "吨"
          },
          {
            "name": "加工费(元/吨)",
            "budget": 17900,
            "target": 17900,
            "actual": 17626,
            "unit": "元/吨"
          },
          {
            "name": "净利润(万元)",
            "budget": 3184,
            "target": 3184,
            "actual": -2569,
            "unit": "万元"
          },
          {
            "name": "回款率(%)",
            "budget": 85,
            "target": 85,
            "actual": 71,
            "unit": "%"
          },
          {
            "name": "一次合格率(%)",
            "budget": 99.38,
            "target": 99.38,
            "actual": 98.61,
            "unit": "%"
          },
          {
            "name": "存货周转天数",
            "budget": 60,
            "target": 60,
            "actual": 77,
            "unit": "天"
          }
        ]
      }
    },
    "2026-04": {
      "dims": {
        "d1": 73,
        "d2": 44,
        "d3": 75,
        "d4": 55,
        "d5": 99,
        "d6": 56
      },
      "kpis": {
        "d1": [
          47,
          95,
          0,
          97
        ],
        "d2": [
          47,
          60,
          100,
          100
        ],
        "d3": [
          46,
          99,
          81,
          89
        ],
        "d4": [
          50,
          60,
          60,
          50
        ],
        "d5": [
          99,
          100,
          100,
          100
        ],
        "d6": [
          0,
          60,
          60,
          50
        ]
      },
      "_kpiComparison": {
        "title": "4月核心KPI达成率",
        "period": "2026年4月",
        "items": [
          {
            "name": "销量(吨)",
            "budget": 25948,
            "target": 25948,
            "actual": 12206,
            "unit": "吨"
          },
          {
            "name": "加工费(元/吨)",
            "budget": 17900,
            "target": 17900,
            "actual": 16989,
            "unit": "元/吨"
          },
          {
            "name": "净利润(万元)",
            "budget": 3832,
            "target": 3832,
            "actual": -2673,
            "unit": "万元"
          },
          {
            "name": "回款率(%)",
            "budget": 85,
            "target": 85,
            "actual": 78,
            "unit": "%"
          },
          {
            "name": "一次合格率(%)",
            "budget": 99.38,
            "target": 99.38,
            "actual": 98.68,
            "unit": "%"
          },
          {
            "name": "存货周转天数",
            "budget": 60,
            "target": 60,
            "actual": 72,
            "unit": "天"
          }
        ]
      }
    },
    "2026-05": {
      "dims": {
        "d1": 86,
        "d2": 95,
        "d3": 88,
        "d4": 47,
        "d5": 95,
        "d6": 45
      },
      "kpis": {
        "d1": [
          86,
          111,
          80,
          97
        ],
        "d2": [
          100,
          90,
          100,
          95
        ],
        "d3": [
          103,
          100,
          95,
          120
        ],
        "d4": [
          50,
          60,
          17,
          100
        ],
        "d5": [
          99,
          100,
          100,
          100
        ],
        "d6": [
          50,
          60,
          60,
          50
        ]
      },
      "_kpiComparison": {
        "title": "5月核心KPI达成率",
        "period": "2026年5月",
        "items": [
          {
            "name": "销量(吨)",
            "budget": 41600,
            "target": 41600,
            "actual": 27000,
            "unit": "吨"
          },
          {
            "name": "产量(吨)",
            "budget": 36010,
            "target": 36010,
            "actual": 30937,
            "unit": "吨"
          },
          {
            "name": "发货量(吨)",
            "budget": 29339,
            "target": 29339,
            "actual": 29339,
            "unit": "吨"
          },
          {
            "name": "一次合格率(%)",
            "budget": 99.38,
            "target": 99.38,
            "actual": 99.77,
            "unit": "%"
          },
          {
            "name": "安全事故(起)",
            "budget": 0,
            "target": 0,
            "actual": 0,
            "unit": "起"
          }
        ]
      }
    },
    "2026-06": {
      "dims": {
        "d1": 62,
        "d2": 82,
        "d3": 86,
        "d4": 52,
        "d5": 90,
        "d6": 52
      },
      "kpis": null
    },
    "2026-07": {
      "dims": {
        "d1": 62,
        "d2": 75,
        "d3": 74,
        "d4": 55,
        "d5": 98,
        "d6": 68
      },
      "kpis": null
    },
    "2026-08": {
      "dims": {
        "d1": 60,
        "d2": 70,
        "d3": 74,
        "d4": 75,
        "d5": 98,
        "d6": 80
      },
      "kpis": {
        "d1": [81, 72, 100, 95],
        "d2": [94, 89, 71, 68],
        "d3": [93, 100, 73, 239],
        "d4": [75, 2, 10, 13],
        "d5": [100, 99.5, 100, 100],
        "d6": [80, 10, 1, 16]
      },
      "_kpiComparison": {
        "title": "8月核心KPI达成率",
        "period": "2026年8月",
        "items": [
          { "name": "产量(万吨)", "budget": 5.41, "target": 5.41, "actual": 4.40, "unit": "万吨" },
          { "name": "发货量(万吨)", "budget": 5.30, "target": 5.30, "actual": 3.83, "unit": "万吨" },
          { "name": "产销率(%)", "budget": 100, "target": 100, "actual": 89, "unit": "%" },
          { "name": "一次合格率(%)", "budget": 99.38, "target": 99.38, "actual": 99.83, "unit": "%" },
          { "name": "客户投诉(次)", "budget": 0, "target": 0, "actual": 2, "unit": "次" }
        ]
      },
      "_dimComparison_d2": {
        "title": "8月各基地净产出概览",
        "items": [
          { "name": "江苏基地净产出(吨)", "budget": 2823, "target": 2823, "actual": 2658, "unit": "吨" },
          { "name": "天津基地净产出(吨)", "budget": 252, "target": 252, "actual": 302, "unit": "吨" },
          { "name": "四川基地净产出(吨)", "budget": 14000, "target": 14000, "actual": 12430, "unit": "吨" },
          { "name": "山东基地净产出(吨)", "budget": 13021, "target": 13021, "actual": 9190, "unit": "吨" },
          { "name": "湖北基地净产出(吨)", "budget": 11062, "target": 11062, "actual": 7573, "unit": "吨" },
          { "name": "印尼基地净产出(吨)", "budget": 12022, "target": 12022, "actual": 11093, "unit": "吨" },
          { "name": "合计净产出(吨)", "budget": 53180, "target": 53180, "actual": 43246, "unit": "吨" }
        ]
      },
      "_dimComparison_d3": {
        "title": "8月运营效率",
        "format": "mom",
        "items": [
          { "name": "整体产能利用率(%)", "prev": 98, "curr": 93, "unit": "%" },
          { "name": "产品一次合格率(%)", "prev": 99.83, "curr": 99.83, "unit": "%" },
          { "name": "OEE(%)", "prev": 71.95, "curr": 73.31, "unit": "%" },
          { "name": "单吨物流成本(元)", "prev": 272, "curr": 239, "unit": "元" }
        ]
      },
      "_dimComparison_d4": {
        "title": "8月技术创新与市场",
        "format": "mom",
        "items": [
          { "name": "8月销量(吨)", "prev": 31949, "curr": 38900, "unit": "吨" },
          { "name": "行业产量排名", "prev": 2, "curr": 2, "unit": "名" },
          { "name": "新客户开发(家)", "prev": 0, "curr": 10, "unit": "家" },
          { "name": "核心长协签订(份)", "prev": 0, "curr": 1, "unit": "份" }
        ]
      },
      "_dimComparison_d5": {
        "title": "8月安全环保合规",
        "format": "mom",
        "items": [
          { "name": "可记录工伤事故(起)", "prev": 0, "curr": 0, "unit": "起" },
          { "name": "隐患整改率(%)", "prev": 99.5, "curr": 99.5, "unit": "%" },
          { "name": "环保处罚(项)", "prev": 0, "curr": 0, "unit": "项" },
          { "name": "职业健康体检率(%)", "prev": 100, "curr": 100, "unit": "%" }
        ]
      },
      "_dimComparison_d6": {
        "title": "8月组织活力",
        "format": "mom",
        "items": [
          { "name": "新客户开发(家)", "prev": 0, "curr": 10, "unit": "家" },
          { "name": "长协签订(份)", "prev": 0, "curr": 1, "unit": "份" },
          { "name": "在研项目(项)", "prev": 10, "curr": 13, "unit": "项" },
          { "name": "次月核心计划(项)", "prev": 0, "curr": 16, "unit": "项" }
        ]
      }
    },
    "2026-09": {
      "dims": {
        "d1": 1,
        "d2": 85,
        "d3": 80,
        "d4": 80,
        "d5": 97,
        "d6": 82
      },
      "kpis": {
        "d1": [95, 77, -53],
        "d2": [100, 96, 86, 81],
        "d3": [73, 100, 80, 238],
        "d4": [80, 4, 8, 3],
        "d5": [100, 99.5, 100, 100],
        "d6": [8, 3, 13, 16]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "9月核心KPI达成率",
        "period": "2026年9月",
        "items": [
          {"name": "产量(万吨)", "budget": 5.09, "target": 5.09, "actual": 4.79, "unit": "万吨"},
          {"name": "发货量(万吨)", "budget": 5.13, "target": 5.13, "actual": 4.6, "unit": "万吨"},
          {"name": "产销率(%)", "budget": 100, "target": 100, "actual": 96, "unit": "%"},
          {"name": "一次合格率(%)", "budget": 100, "target": 100, "actual": 99.86, "unit": "%"},
          {"name": "营业收入(亿元)", "budget": 26.51, "target": 26.51, "actual": 20.35, "unit": "亿元", "_basis": "集团《9月集团整体经营预测》表265052万元÷1亿"},
          {"name": "净利润(万元)", "budget": 19290, "target": 19290, "actual": -10229, "unit": "万元", "_basis": "集团《9月集团整体经营预测》表19290万元"},
          {"name": "客户投诉(次)", "budget": 0, "target": 0, "actual": 0, "unit": "次"}
        ]
      },
      "_dimComparison_d1": {
        "title": "9月核心KPI",
        "format": "budget",
        "items": [
          {"name": "产量(万吨)", "budget": 5.09, "target": 5.09, "actual": 4.79, "unit": "万吨"},
          {"name": "发货量(万吨)", "budget": 5.13, "target": 5.13, "actual": 4.6, "unit": "万吨"},
          {"name": "产销率(%)", "budget": 100, "target": 100, "actual": 96, "unit": "%"},
          {"name": "一次合格率(%)", "budget": 100, "target": 100, "actual": 99.86, "unit": "%"},
          {"name": "营业收入(亿元)", "budget": 26.51, "target": 26.51, "actual": 20.35, "unit": "亿元", "_basis": "集团《9月集团整体经营预测》表265052万元÷1亿"},
          {"name": "净利润(万元)", "budget": 19290, "target": 19290, "actual": -10229, "unit": "万元", "_basis": "集团《9月集团整体经营预测》表19290万元"},
          {"name": "客户投诉(次)", "budget": 0, "target": 0, "actual": 0, "unit": "次"}
        ]
      },
      "_dimComparison_d2": {
        "title": "9月各基地发货达成",
        "items": [
          {"name": "江苏基地发货(吨)", "budget": 2600, "target": 2600, "actual": 2612, "unit": "吨"},
          {"name": "天津基地发货(吨)", "budget": 68, "target": 68, "actual": 68, "unit": "吨"},
          {"name": "四川基地发货(吨)", "budget": 14106, "target": 14106, "actual": 13542, "unit": "吨"},
          {"name": "山东基地发货(吨)", "budget": 11024, "target": 11024, "actual": 9444, "unit": "吨"},
          {"name": "湖北基地发货(吨)", "budget": 12015, "target": 12015, "actual": 9780, "unit": "吨"},
          {"name": "印尼基地发货(吨)", "budget": 10468, "target": 10468, "actual": 10516, "unit": "吨"},
          {"name": "合计发货(吨)", "budget": 51281, "target": 51281, "actual": 45962, "unit": "吨"}
        ]
      },
      "_dimComparison_d3": {
        "title": "9月运营效率",
        "format": "mom",
        "items": [
          {"name": "整体产能利用率(%)", "prev": 93, "curr": 73, "unit": "%"},
          {"name": "产品一次合格率(%)", "prev": 99.83, "curr": 99.86, "unit": "%"},
          {"name": "OEE(%)", "prev": 73.31, "curr": 80.44, "unit": "%"},
          {"name": "单吨物流成本(元)", "prev": 239, "curr": 238, "unit": "元"}
        ]
      },
      "_dimComparison_d4": {
        "title": "9月技术创新与市场",
        "format": "mom",
        "items": [
          {"name": "月出库量(吨)", "prev": 31622, "curr": 40428, "unit": "吨"},
          {"name": "行业产量排名(名)", "prev": 4, "curr": 4, "unit": "名"},
          {"name": "新客户开发(家)", "prev": 10, "curr": 8, "unit": "家"},
          {"name": "核心长协签订(份)", "prev": 1, "curr": 3, "unit": "份"}
        ]
      },
      "_dimComparison_d5": {
        "title": "9月安全环保合规",
        "format": "mom",
        "items": [
          {"name": "可记录工伤事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "隐患整改率(%)", "prev": 99.5, "curr": 99.5, "unit": "%"},
          {"name": "环保处罚(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "职业健康体检率(%)", "prev": 100, "curr": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "9月组织活力",
        "format": "mom",
        "items": [
          {"name": "新客户开发(家)", "prev": 10, "curr": 8, "unit": "家"},
          {"name": "长协签订(份)", "prev": 1, "curr": 3, "unit": "份"},
          {"name": "在研项目(项)", "prev": 13, "curr": 13, "unit": "项"},
          {"name": "次月核心计划(项)", "prev": 16, "curr": 16, "unit": "项"}
        ]
      }
    },
    "2026-10": {
      "dims": {
        "d1": 15,
        "d2": 85,
        "d3": 82,
        "d4": 82,
        "d5": 95,
        "d6": 85
      },
      "kpis": {
        "d1": [70, 0, 0, 40],
        "d2": [100, 100, 86, 90],
        "d3": [95, 100, 100, 70],
        "d4": [85, 75, 80, 88],
        "d5": [100, 100, 100, 100],
        "d6": [90, 80, 97, 88]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "10月核心KPI达成率",
        "period": "2026年10月",
        "items": [
          {"name": "产量(万吨)", "budget": 4.98, "target": 4.98, "actual": 5.15, "unit": "万吨", "_basis": "生产目标49794吨/实际51486吨(净产出4.64万吨)"},
          {"name": "发货量(万吨)", "budget": 4.61, "target": 4.61, "actual": 4.68, "unit": "万吨", "_basis": "发货目标46142吨/实际46812吨"},
          {"name": "产销率(%)", "budget": 92.7, "target": 92.7, "actual": 90.9, "unit": "%"},
          {"name": "一次合格率(%)", "budget": 99.38, "target": 99.38, "actual": 99.72, "unit": "%"},
          {"name": "营业收入(亿元)", "budget": 27.99, "target": 27.99, "actual": 19.7, "unit": "亿元", "_basis": "279901万元/197028万元÷1亿"},
          {"name": "净利润(万元)", "budget": 17540, "target": 17540, "actual": -2229, "unit": "万元", "_basis": "期间费用6040万+碳酸锂价差432万拖累"},
          {"name": "客户投诉(次)", "budget": 0, "target": 0, "actual": 0, "unit": "次"}
        ]
      },
      "_dimComparison_d1": {
        "title": "10月核心KPI",
        "format": "budget",
        "items": [
          {"name": "产量(万吨)", "budget": 4.98, "target": 4.98, "actual": 5.15, "unit": "万吨"},
          {"name": "发货量(万吨)", "budget": 4.61, "target": 4.61, "actual": 4.68, "unit": "万吨"},
          {"name": "产销率(%)", "budget": 92.7, "target": 92.7, "actual": 90.9, "unit": "%"},
          {"name": "一次合格率(%)", "budget": 99.38, "target": 99.38, "actual": 99.72, "unit": "%"},
          {"name": "营业收入(亿元)", "budget": 27.99, "target": 27.99, "actual": 19.7, "unit": "亿元"},
          {"name": "净利润(万元)", "budget": 17540, "target": 17540, "actual": -2229, "unit": "万元"},
          {"name": "客户投诉(次)", "budget": 0, "target": 0, "actual": 0, "unit": "次"}
        ]
      },
      "_dimComparison_d2": {
        "title": "10月各基地发货达成",
        "items": [
          {"name": "发货目标(吨)", "budget": 46142, "target": 46142, "actual": 46812, "unit": "吨"},
          {"name": "生产目标(吨)", "budget": 49794, "target": 49794, "actual": 51486, "unit": "吨"},
          {"name": "LG出货(吨)", "budget": 18000, "target": 18000, "actual": 18570, "unit": "吨"},
          {"name": "LG回款(万美元)", "budget": 5000, "target": 5000, "actual": 5697, "unit": "万美元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "10月运营效率",
        "format": "mom",
        "items": [
          {"name": "产能利用率-老线体(%)", "prev": 100, "curr": 119.5, "unit": "%"},
          {"name": "产能利用率-新线体(%)", "prev": 92, "curr": 95, "unit": "%"},
          {"name": "产品一次合格率(%)", "prev": 99.86, "curr": 99.72, "unit": "%"},
          {"name": "单位产品能耗(元/吨)", "prev": 2250, "curr": 2173, "unit": "元/吨"}
        ]
      },
      "_dimComparison_d4": {
        "title": "10月技术创新与市场",
        "format": "mom",
        "items": [
          {"name": "月出库量(吨)", "prev": 40428, "curr": 46812, "unit": "吨"},
          {"name": "四代产品验证(项)", "prev": 0, "curr": 4, "unit": "项"},
          {"name": "新客户开发(家)", "prev": 8, "curr": 9, "unit": "家"},
          {"name": "长协签订(份)", "prev": 3, "curr": 4, "unit": "份"}
        ]
      },
      "_dimComparison_d5": {
        "title": "10月安全环保合规",
        "format": "mom",
        "items": [
          {"name": "可记录工伤事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "隐患整改率(%)", "prev": 99.5, "curr": 99.5, "unit": "%"},
          {"name": "环保处罚(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "新增诉讼(件)", "prev": 0, "curr": 0, "unit": "件"}
        ]
      },
      "_dimComparison_d6": {
        "title": "10月组织活力",
        "format": "mom",
        "items": [
          {"name": "万吨人数(人)", "prev": 32, "curr": 31.1, "unit": "人"},
          {"name": "核心人才留存率(%)", "prev": 95, "curr": 97.2, "unit": "%"},
          {"name": "培训完成率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "人事费用率(%)", "prev": 2.17, "curr": 2.1, "unit": "%"}
        ]
      }
    },
    "2026-11": {
      "dims": {
        "d1": 10,
        "d2": 40,
        "d3": 28,
        "d4": 75,
        "d5": 55,
        "d6": 55
      },
      "kpis": {
        "d1": [55, 0, 0, 0],
        "d2": [50, 53, 32, 58],
        "d3": [50, 107, 110, 106],
        "d4": [80, 88, 135, 100],
        "d5": [80.5, 0, 100, 100],
        "d6": [99.8, 55.5, 0, 0]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "11月核心KPI达成率",
        "period": "2026年11月",
        "items": [
          {"name": "营业收入(万元)", "budget": 286586, "target": 286586, "actual": 158747, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 8.35, "target": 8.35, "actual": -1.53, "unit": "%"},
          {"name": "净利润(万元)", "budget": 18512, "target": 18512, "actual": -5954, "unit": "万元"},
          {"name": "净利润率(%)", "budget": 6.46, "target": 6.46, "actual": -3.75, "unit": "%"},
          {"name": "ROE(%)", "budget": 3.3, "target": 3.3, "actual": -1.7, "unit": "%"},
          {"name": "产量(吨)", "budget": 73905, "target": 73905, "actual": 36598, "unit": "吨"},
          {"name": "销量(吨)", "budget": 73905, "target": 73905, "actual": 39312, "unit": "吨"},
          {"name": "经营性现金流(万元)", "budget": 56816, "target": 56816, "actual": -15675, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 84.8, "target": 84.8, "actual": 84.8, "unit": "%"}
        ]
      },
      "_dimComparison_d1": {
        "title": "11月核心KPI",
        "format": "mom",
        "items": [
          {"name": "营业收入(亿元)", "prev": 19.7, "curr": 15.87, "unit": "亿元"},
          {"name": "净利润(万元)", "prev": -2229, "curr": -5954, "unit": "万元"},
          {"name": "产量(万吨)", "prev": 5.15, "curr": 3.66, "unit": "万吨"},
          {"name": "发货量(万吨)", "prev": 4.68, "curr": 3.73, "unit": "万吨"},
          {"name": "产销率(%)", "prev": 90.9, "curr": 107.4, "unit": "%"},
          {"name": "毛利率(%)", "prev": -1.7, "curr": -1.53, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "11月经营效益",
        "items": [
          {"name": "总毛利额(万元)", "value": -1710, "unit": "万元"},
          {"name": "碳酸锂毛利额(万元)", "value": -3109, "unit": "万元"},
          {"name": "加工费毛利额(万元)", "value": 567, "unit": "万元"},
          {"name": "碳酸锂单吨毛利(元/吨)", "value": -791, "unit": "元/吨"},
          {"name": "单吨边际贡献(元/吨)", "value": 884, "unit": "元/吨"},
          {"name": "期间费用(万元)", "value": 6291, "unit": "万元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "11月运营效率",
        "items": [
          {"name": "净产量(吨)", "value": 36598, "unit": "吨"},
          {"name": "销量(吨)", "value": 39312, "unit": "吨"},
          {"name": "产销率(%)", "value": 107.4, "unit": "%"},
          {"name": "单吨生产成本(元/吨)", "value": 39078, "unit": "元/吨"},
          {"name": "存货周转天数(天)", "value": 96, "unit": "天"},
          {"name": "应收款周转天数(天)", "value": 56, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "11月技术创新",
        "items": [
          {"name": "产品工艺路线(条)", "value": 8, "unit": "条"},
          {"name": "重点客户项目(项)", "value": 12, "unit": "项"},
          {"name": "三代半/四代出货(吨)", "value": 1722, "unit": "吨"},
          {"name": "四代产品累计出货(吨)", "value": 4512, "unit": "吨"},
          {"name": "研发费用(万元)", "value": 981, "unit": "万元"},
          {"name": "VAVE加工降本(元/吨)", "value": 1574, "unit": "元/吨"}
        ]
      },
      "_dimComparison_d5": {
        "title": "11月风险与财务健康",
        "items": [
          {"name": "资产负债率(%)", "value": 84.8, "unit": "%"},
          {"name": "经营现金流累计缺口(万元)", "value": -222286, "unit": "万元"},
          {"name": "存货较期初增长(%)", "value": 277.6, "unit": "%"},
          {"name": "信用期外应收占比(%)", "value": 19.5, "unit": "%"},
          {"name": "诉讼客户余额(万元)", "value": 2370, "unit": "万元"},
          {"name": "流动净额(万元)", "value": -209417, "unit": "万元"}
        ]
      },
      "_dimComparison_d6": {
        "title": "11月组织活力",
        "items": [
          {"name": "平均员工人数(人)", "value": 4126, "unit": "人"},
          {"name": "人均销售收入(万元)", "value": 38.5, "unit": "万元"},
          {"name": "人均毛利额(万元)", "value": -0.6, "unit": "万元"},
          {"name": "人均管报净利润(万元)", "value": -1.4, "unit": "万元"},
          {"name": "人均产量(吨)", "value": 8.9, "unit": "吨"},
          {"name": "万吨人数(人)", "value": 82, "unit": "人"}
        ]
      }
    }
  },
  "sdmd": {
    "2026-03": {
      "dims": {
        "d1": 100,
        "d2": 100,
        "d3": 92,
        "d4": 87,
        "d5": 85,
        "d6": 78
      },
      "kpis": {
        "d1": [
          100,
          100,
          100,
          100
        ],
        "d2": [
          100,
          100,
          100,
          100
        ],
        "d3": [
          95.2,
          107.5,
          57.4,
          107.2
        ],
        "d4": [
          100,
          80,
          80,
          null
        ],
        "d5": [
          82.3,
          108,
          100,
          50
        ],
        "d6": [
          60,
          60,
          90,
          100
        ]
      },
      "_kpiComparison": {
        "title": "3月核心KPI达标率（预算 → 挑战目标 → 实际）",
        "period": "2026年3月",
        "items": [
          {
            "name": "收入(万元)",
            "budget": 3505,
            "target": 7000,
            "actual": 7279,
            "unit": "万元"
          },
          {
            "name": "毛利(万元)",
            "budget": 252,
            "target": 850,
            "actual": 907,
            "unit": "万元"
          },
          {
            "name": "扣非净利润(万元)",
            "budget": 63,
            "target": 650,
            "actual": 692,
            "unit": "万元"
          },
          {
            "name": "经营净利润(万元)",
            "budget": 79,
            "target": 680,
            "actual": 724,
            "unit": "万元"
          },
          {
            "name": "回款(万元)",
            "budget": 3961,
            "target": 5500,
            "actual": 5835,
            "unit": "万元"
          },
          {
            "name": "加工成本(万/t)",
            "budget": 1.78,
            "target": 1.78,
            "actual": 1.66,
            "unit": "万/t"
          },
          {
            "name": "产品一次合格率",
            "budget": 100,
            "target": 100,
            "actual": 100,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "3月产品销量达成（预算 → 目标 → 实际）",
        "items": [
          {
            "name": "碳酸锂销量(吨)",
            "budget": 400,
            "target": 400,
            "actual": 400,
            "unit": "吨"
          },
          {
            "name": "修复LFP交付(吨)",
            "budget": 400,
            "target": 400,
            "actual": 400,
            "unit": "吨"
          },
          {
            "name": "磷铁液交付(m³)",
            "budget": 3100,
            "target": 2000,
            "actual": 1297,
            "unit": "m³"
          },
          {
            "name": "元明粉销售(吨)",
            "budget": 1700,
            "target": 1400,
            "actual": 1380,
            "unit": "吨"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "3月生产效率达成（预算 → 目标 → 实际）",
        "items": [
          {
            "name": "碳酸锂投料(吨)",
            "budget": 2121,
            "target": 2121,
            "actual": 2019.5,
            "unit": "吨"
          },
          {
            "name": "碳酸锂产出(吨)",
            "budget": 372,
            "target": 372,
            "actual": 400,
            "unit": "吨"
          },
          {
            "name": "磷铁液产出(m³)",
            "budget": 3100,
            "target": 3100,
            "actual": 1777.75,
            "unit": "m³"
          },
          {
            "name": "加工成本(万/t)",
            "budget": 1.78,
            "target": 1.78,
            "actual": 1.66,
            "unit": "万/t"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "技术创新力 3月基准",
        "format": "mom",
        "items": [
          {
            "name": "在研课题(个)",
            "prev": 8,
            "curr": 8,
            "unit": "个"
          },
          {
            "name": "MCU项目(项)",
            "prev": 4,
            "curr": 4,
            "unit": "项"
          },
          {
            "name": "MCU降本(万元)",
            "prev": 43.9,
            "curr": 43.9,
            "unit": "万元"
          },
          {
            "name": "技改项目(项)",
            "prev": 4,
            "curr": 4,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "安全环保 3月基准",
        "format": "mom",
        "items": [
          {
            "name": "隐患整改率(%)",
            "prev": 82.3,
            "curr": 82.3,
            "unit": "%"
          },
          {
            "name": "安全教育(人次)",
            "prev": 600,
            "curr": 600,
            "unit": "人次"
          },
          {
            "name": "排查隐患(项)",
            "prev": 3024,
            "curr": 3024,
            "unit": "项"
          },
          {
            "name": "应急演练(场)",
            "prev": 2,
            "curr": 2,
            "unit": "场"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "组织活力 3月基准",
        "format": "mom",
        "items": [
          {
            "name": "AI项目立项(个)",
            "prev": 0,
            "curr": 0,
            "unit": "个"
          },
          {
            "name": "获得企业荣誉(项)",
            "prev": 0,
            "curr": 0,
            "unit": "项"
          },
          {
            "name": "IATF审核问题(项)",
            "prev": 0,
            "curr": 0,
            "unit": "项"
          },
          {
            "name": "5S覆盖率(%)",
            "prev": 100,
            "curr": 100,
            "unit": "%"
          }
        ]
      }
    },
    "2026-04": {
      "dims": {
        "d1": 100,
        "d2": 88,
        "d3": 90,
        "d4": 100,
        "d5": 78,
        "d6": 75
      },
      "kpis": {
        "d1": [
          99.9,
          100,
          99,
          100
        ],
        "d2": [
          100,
          75,
          77.1,
          101.4
        ],
        "d3": [
          98.4,
          100,
          74.6,
          86.9
        ],
        "d4": [
          120,
          120,
          100,
          null
        ],
        "d5": [
          110.4,
          120,
          78.9,
          100
        ],
        "d6": [
          70,
          60,
          90,
          90
        ]
      },
      "_kpiComparison": {
        "title": "4月核心KPI达标率（预算 → 挑战目标 → 实际）",
        "period": "2026年4月",
        "items": [
          {
            "name": "收入(万元)",
            "budget": 3641,
            "target": 7100,
            "actual": 7382,
            "unit": "万元"
          },
          {
            "name": "毛利(万元)",
            "budget": 287,
            "target": 800,
            "actual": 865,
            "unit": "万元"
          },
          {
            "name": "扣非净利润(万元)",
            "budget": 97,
            "target": 480,
            "actual": 518,
            "unit": "万元"
          },
          {
            "name": "经营净利润(万元)",
            "budget": 113,
            "target": 500,
            "actual": 542,
            "unit": "万元"
          },
          {
            "name": "回款(万元)",
            "budget": 4114,
            "target": 6300,
            "actual": 6733,
            "unit": "万元"
          },
          {
            "name": "加工成本(万/t)",
            "budget": 1.78,
            "target": 1.89,
            "actual": 1.91,
            "unit": "万/t"
          },
          {
            "name": "产品一次合格率",
            "budget": 100,
            "target": 100,
            "actual": 100,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "4月产品销量达成（预算 → 目标 → 实际）",
        "items": [
          {
            "name": "碳酸锂销量(吨)",
            "budget": 400,
            "target": 400,
            "actual": 400,
            "unit": "吨"
          },
          {
            "name": "修复LFP交付(吨)",
            "budget": 400,
            "target": 400,
            "actual": 300,
            "unit": "吨"
          },
          {
            "name": "磷铁液交付(m³)",
            "budget": 3100,
            "target": 1500,
            "actual": 1000,
            "unit": "m³"
          },
          {
            "name": "元明粉销售(吨)",
            "budget": 1700,
            "target": 1400,
            "actual": 1400,
            "unit": "吨"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "4月生产效率达成（预算 → 目标 → 实际）",
        "items": [
          {
            "name": "碳酸锂投料(吨)",
            "budget": 2100,
            "target": 2100,
            "actual": 1988,
            "unit": "吨"
          },
          {
            "name": "碳酸锂产出(吨)",
            "budget": 400,
            "target": 400,
            "actual": 400,
            "unit": "吨"
          },
          {
            "name": "磷铁液产出(m³)",
            "budget": 3100,
            "target": 2000,
            "actual": 1325.86,
            "unit": "m³"
          },
          {
            "name": "加工成本(万/t)",
            "budget": 1.78,
            "target": 1.66,
            "actual": 1.91,
            "unit": "万/t"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "技术创新力 3月→4月环比",
        "format": "mom",
        "items": [
          {
            "name": "在研课题(个)",
            "prev": 8,
            "curr": 11,
            "unit": "个"
          },
          {
            "name": "MCU项目(项)",
            "prev": 4,
            "curr": 7,
            "unit": "项"
          },
          {
            "name": "MCU降本(万元)",
            "prev": 43.9,
            "curr": 18.31,
            "unit": "万元"
          },
          {
            "name": "技改项目(项)",
            "prev": 4,
            "curr": 9,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "安全环保 3月→4月环比",
        "format": "mom",
        "items": [
          {
            "name": "隐患整改率(%)",
            "prev": 82.3,
            "curr": 90.83,
            "unit": "%"
          },
          {
            "name": "安全教育(人次)",
            "prev": 600,
            "curr": 703,
            "unit": "人次"
          },
          {
            "name": "排查隐患(项)",
            "prev": 3024,
            "curr": 2387,
            "unit": "项"
          },
          {
            "name": "应急演练(场)",
            "prev": 2,
            "curr": 2,
            "unit": "场"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "组织活力 3月→4月环比",
        "format": "mom",
        "items": [
          {
            "name": "AI项目立项(个)",
            "prev": 0,
            "curr": 0,
            "unit": "个"
          },
          {
            "name": "获得企业荣誉(项)",
            "prev": 0,
            "curr": 0,
            "unit": "项"
          },
          {
            "name": "IATF审核问题(项)",
            "prev": 0,
            "curr": 46,
            "unit": "项"
          },
          {
            "name": "5S覆盖率(%)",
            "prev": 100,
            "curr": 100,
            "unit": "%"
          }
        ]
      }
    },
    "2026-05": {
      "dims": {
        "d1": 90,
        "d2": 90,
        "d3": 82,
        "d4": 80,
        "d5": 90,
        "d6": 78
      },
      "kpis": {
        "d1": [
          94.9,
          93.5,
          81.6,
          100
        ],
        "d2": [
          102.9,
          85.6,
          77,
          105.3
        ],
        "d3": [
          84.1,
          95.2,
          71,
          81.6
        ],
        "d4": [
          72.7,
          71.4,
          100,
          null
        ],
        "d5": [
          108.2,
          120,
          118,
          50
        ],
        "d6": [
          80,
          80,
          120,
          100
        ]
      }
    },
    "2026-06": {
      "dims": {
        "d1": 76,
        "d2": 74,
        "d3": 78,
        "d4": 89,
        "d5": 74,
        "d6": 100
      },
      "kpis": {
        "d1": [
          72.3,
          35.9,
          93.9,
          100
        ],
        "d2": [
          63,
          100,
          31.1,
          100
        ],
        "d3": [
          87.4,
          100,
          32.3,
          93.9
        ],
        "d4": [
          100,
          100,
          null,
          66.7
        ],
        "d5": [
          90,
          53.5,
          53.9,
          100
        ],
        "d6": [
          100,
          100,
          100,
          100
        ]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "6月核心KPI达标率（预算 → 实际）",
        "period": "2026年6月",
        "items": [
          {
            "name": "收入(万元)",
            "budget": 3914,
            "target": 3914,
            "actual": 4682,
            "unit": "万元"
          },
          {
            "name": "毛利(万元)",
            "budget": 356,
            "target": 356,
            "actual": 187,
            "unit": "万元"
          },
          {
            "name": "扣非净利润(万元)",
            "budget": 170,
            "target": 170,
            "actual": 2,
            "unit": "万元"
          },
          {
            "name": "经营净利润(万元)",
            "budget": 182,
            "target": 182,
            "actual": 34,
            "unit": "万元"
          },
          {
            "name": "回款(万元)",
            "budget": 4423,
            "target": 4423,
            "actual": 10072,
            "unit": "万元"
          },
          {
            "name": "加工成本(万/t)",
            "budget": 1.99,
            "target": 1.99,
            "actual": 2.12,
            "unit": "万/t"
          },
          {
            "name": "产品一次合格率",
            "budget": 100,
            "target": 100,
            "actual": 100,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "6月产品销量达成（预算 → 目标 → 实际）",
        "items": [
          {
            "name": "碳酸锂销量(吨)",
            "budget": 330,
            "target": 330,
            "actual": 208,
            "unit": "吨"
          },
          {
            "name": "修复LFP交付(吨)",
            "budget": 300,
            "target": 300,
            "actual": 310,
            "unit": "吨"
          },
          {
            "name": "磷铁液交付(m³)",
            "budget": 4500,
            "target": 4500,
            "actual": 1400,
            "unit": "m³"
          },
          {
            "name": "元明粉销售(吨)",
            "budget": 1500,
            "target": 1500,
            "actual": 1500,
            "unit": "吨"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "6月生产效率达成（预算 → 目标 → 实际）",
        "items": [
          {
            "name": "碳酸锂投料(吨)",
            "budget": 1960,
            "target": 1960,
            "actual": 1945.5,
            "unit": "吨"
          },
          {
            "name": "碳酸锂产出(吨)",
            "budget": 330,
            "target": 330,
            "actual": 364.5,
            "unit": "吨"
          },
          {
            "name": "磷铁液产出(m³)",
            "budget": 4500,
            "target": 4500,
            "actual": 1453.64,
            "unit": "m³"
          },
          {
            "name": "加工成本(万/t)",
            "budget": 1.99,
            "target": 1.99,
            "actual": 2.12,
            "unit": "万/t"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "技术创新力 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "在研课题(个)",
            "prev": 8,
            "curr": 10,
            "unit": "个"
          },
          {
            "name": "MCU项目(项)",
            "prev": 5,
            "curr": 12,
            "unit": "项"
          },
          {
            "name": "MCU降本(万元)",
            "prev": 5.31,
            "curr": 27.64,
            "unit": "万元"
          },
          {
            "name": "技改项目(项)",
            "prev": 12,
            "curr": 8,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "安全环保 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "隐患整改率(%)",
            "prev": 98.3,
            "curr": 88.48,
            "unit": "%"
          },
          {
            "name": "安全教育(人次)",
            "prev": 2009,
            "curr": 1075,
            "unit": "人次"
          },
          {
            "name": "排查隐患(项)",
            "prev": 2816,
            "curr": 1519,
            "unit": "项"
          },
          {
            "name": "应急演练(场)",
            "prev": 1,
            "curr": 3,
            "unit": "场"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "组织活力 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "AI项目立项(个)",
            "prev": 16,
            "curr": 72,
            "unit": "个"
          },
          {
            "name": "获得企业荣誉(项)",
            "prev": 2,
            "curr": 4,
            "unit": "项"
          },
          {
            "name": "IATF审核问题(项)",
            "prev": 35,
            "curr": 35,
            "unit": "项"
          },
          {
            "name": "5S覆盖率(%)",
            "prev": 100,
            "curr": 100,
            "unit": "%"
          }
        ]
      }
    },
    "2026-07": {
      "dims": {
        "d1": 54,
        "d2": 71,
        "d3": 68,
        "d4": 80,
        "d5": 93,
        "d6": 93
      },
      "kpis": null
    },
    "2026-08": {
      "dims": {
        "d1": 55,
        "d2": 75,
        "d3": 75,
        "d4": 88,
        "d5": 95,
        "d6": 80
      },
      "kpis": {
        "d1": [110, 0, 95, 80],
        "d2": [110, 100, 30, 80],
        "d3": [90, 110, 30, 95],
        "d4": [80, 110, 120, 110],
        "d5": [95, 110, 110, 100],
        "d6": [100, 60, 80, 80]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "8月核心KPI达成率",
        "period": "2026年8月",
        "items": [
          {"name": "碳酸锂产量(T)", "budget": 330, "target": 330, "actual": 350, "unit": "T"},
          {"name": "营业收入(万元)", "budget": 4323, "target": 4323, "actual": 296, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 10.62, "target": 10.62, "actual": 11.34, "unit": "%"},
          {"name": "净利润(万元)", "budget": 288, "target": 288, "actual": -119, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 68.25, "target": 68.25, "actual": 75.0, "unit": "%"},
          {"name": "产品一次合格率(%)", "budget": 99.38, "target": 100.0, "actual": 100.0, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "8月产品交付达成",
        "format": "mom",
        "items": [
          {"name": "碳酸锂产量(T)", "prev": 337.5, "curr": 350, "unit": "T"},
          {"name": "磷铁液产出(m³)", "prev": 2380, "curr": 3200, "unit": "m³"},
          {"name": "磷铁液交付达成率(%)", "prev": 40, "curr": 71, "unit": "%"},
          {"name": "碳酸锂达成率(%)", "prev": 102.3, "curr": 106.1, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "8月生产效率达成",
        "format": "mom",
        "items": [
          {"name": "碳酸锂产出(T)", "prev": 337.5, "curr": 350, "unit": "T"},
          {"name": "OEE(%)", "prev": 90.7, "curr": 91.0, "unit": "%"},
          {"name": "设备故障率(%)", "prev": 1.8, "curr": 2.0, "unit": "%"},
          {"name": "采购降本(万元)", "prev": 32.81, "curr": 34.24, "unit": "万元"}
        ]
      },
      "_dimComparison_d4": {
        "title": "8月技术创新力",
        "format": "mom",
        "items": [
          {"name": "在研课题(项)", "prev": 8, "curr": 6, "unit": "项"},
          {"name": "MCU降本(万元/年)", "prev": 55.5, "curr": 67, "unit": "万元/年"},
          {"name": "技改完成率(%)", "prev": 93, "curr": 100, "unit": "%"},
          {"name": "专利实质审查(项)", "prev": 0, "curr": 8, "unit": "项"}
        ]
      },
      "_dimComparison_d5": {
        "title": "8月安全环保合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "环保违规(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "隐患整改率(%)", "prev": 93.25, "curr": 94.84, "unit": "%"},
          {"name": "新增诉讼(件)", "prev": 1, "curr": 0, "unit": "件"}
        ]
      },
      "_dimComparison_d6": {
        "title": "8月组织活力",
        "format": "mom",
        "items": [
          {"name": "AI项目立项(个)", "prev": 72, "curr": 72, "unit": "个"},
          {"name": "重点人才引进(人)", "prev": 2, "curr": 1, "unit": "人"},
          {"name": "管培生校招(人)", "prev": 0, "curr": 9, "unit": "人"},
          {"name": "安全培训覆盖(人次)", "prev": 0, "curr": 566, "unit": "人次"}
        ]
      }
    },
    "2026-09": {
      "dims": {
        "d1": 34,
        "d2": 65,
        "d3": 78,
        "d4": 86,
        "d5": 61,
        "d6": 84
      },
      "kpis": {
        "d1": [49, 10, 85, 100],
        "d2": [100, 44, 100, 49],
        "d3": [82, 100, 91, 1.34],
        "d4": [100, 106, 9, 3],
        "d5": [100, 100, 92.16, 100],
        "d6": [4, 281, 1, 1]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "9月核心KPI达成率",
        "period": "2026年9月",
        "items": [
          {"name": "碳酸锂产量(T)", "budget": 330, "target": 330, "actual": 330, "unit": "T"},
          {"name": "营业收入(万元)", "budget": 4323, "target": 4323, "actual": 2116, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 10.15, "target": 10.15, "actual": 8.99, "unit": "%"},
          {"name": "净利润(万元)", "budget": 272, "target": 272, "actual": 27, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 66.0, "target": 66.0, "actual": 80.0, "unit": "%"},
          {"name": "产品一次合格率(%)", "budget": 100.0, "target": 100.0, "actual": 100.0, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "9月产品交付达成",
        "format": "mom",
        "items": [
          {"name": "碳酸锂产量(T)", "prev": 376, "curr": 330, "unit": "T"},
          {"name": "磷铁液产出(m³)", "prev": 3484.57, "curr": 2000, "unit": "m³"},
          {"name": "磷铁液交付达成率(%)", "prev": 77.43, "curr": 44.44, "unit": "%"},
          {"name": "碳酸锂达成率(%)", "prev": 113.94, "curr": 100.0, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "9月生产效率达成",
        "format": "mom",
        "items": [
          {"name": "碳酸锂产出(T)", "prev": 376, "curr": 330, "unit": "T"},
          {"name": "OEE(%)", "prev": 90.0, "curr": 91.0, "unit": "%"},
          {"name": "设备故障率(%)", "prev": 2.0, "curr": 1.34, "unit": "%"},
          {"name": "设备维修费(万元)", "prev": 5.6, "curr": 4.53, "unit": "万元"}
        ]
      },
      "_dimComparison_d4": {
        "title": "9月技术创新力",
        "format": "mom",
        "items": [
          {"name": "技改完成率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "MCU降本(万元/年)", "prev": 67, "curr": 106, "unit": "万元/年"},
          {"name": "专利受理(项)", "prev": 8, "curr": 9, "unit": "项"},
          {"name": "精益改善(项)", "prev": 3, "curr": 3, "unit": "项"}
        ]
      },
      "_dimComparison_d5": {
        "title": "9月安全环保合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "环保违规(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "隐患整改率(%)", "prev": 94.84, "curr": 92.16, "unit": "%"},
          {"name": "新增诉讼(件)", "prev": 0, "curr": 0, "unit": "件"}
        ]
      },
      "_dimComparison_d6": {
        "title": "9月组织活力",
        "format": "mom",
        "items": [
          {"name": "AI项目投用(个)", "prev": 3, "curr": 4, "unit": "个"},
          {"name": "安全培训(人次)", "prev": 566, "curr": 281, "unit": "人次"},
          {"name": "人才项目申报(项)", "prev": 0, "curr": 1, "unit": "项"},
          {"name": "校企合作(项)", "prev": 0, "curr": 1, "unit": "项"}
        ]
      }
    },
    "2026-10": {
      "dims": {
        "d1": 15,
        "d2": 35,
        "d3": 42,
        "d4": 85,
        "d5": 90,
        "d6": 80
      },
      "kpis": {
        "d1": [5, 0, 10, 100],
        "d2": [35, 30, 30, 40],
        "d3": [41, 44, 30, 46],
        "d4": [90, 85, 80, 100],
        "d5": [96, 100, 100, 100],
        "d6": [80, 80, 100, 100]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "10月核心KPI达成率",
        "period": "2026年10月",
        "items": [
          {"name": "营业收入(万元)", "budget": 4323, "target": 4323, "actual": 207, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 10.6, "target": 10.6, "actual": -5.2, "unit": "%"},
          {"name": "净利润(万元)", "budget": 288, "target": 288, "actual": -173.77, "unit": "万元"},
          {"name": "经营性现金流(万元)", "budget": 263, "target": 263, "actual": 480, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 66.0, "target": 66.0, "actual": 86.0, "unit": "%"},
          {"name": "产品一次合格率(%)", "budget": 99.38, "target": 100.0, "actual": 100.0, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "10月产品交付达成",
        "format": "mom",
        "items": [
          {"name": "生产能力达成率(%)", "prev": 100, "curr": 71.5, "unit": "%"},
          {"name": "磷铁液产出(m³/d)", "prev": 100, "curr": 120, "unit": "m³/d"},
          {"name": "产销率(%)", "prev": 74, "curr": 61, "unit": "%"},
          {"name": "应收账款周转(天)", "prev": 8, "curr": 17, "unit": "天"}
        ]
      },
      "_dimComparison_d3": {
        "title": "10月生产效率达成",
        "format": "mom",
        "items": [
          {"name": "OEE(%)", "prev": 91.0, "curr": 92.54, "unit": "%"},
          {"name": "单吨制造成本(元)", "prev": 21000, "curr": 24031, "unit": "元"},
          {"name": "单位产品能耗", "prev": 3900, "curr": 3988, "unit": "-"},
          {"name": "存货周转天数(天)", "prev": 60, "curr": 150, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "10月技术创新力",
        "format": "mom",
        "items": [
          {"name": "在研课题(项)", "prev": 8, "curr": 7, "unit": "项"},
          {"name": "MCU降本(万元/年)", "prev": 106, "curr": 28.8, "unit": "万元/年"},
          {"name": "技改完成率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "专利受理(项)", "prev": 9, "curr": 10, "unit": "项"}
        ]
      },
      "_dimComparison_d5": {
        "title": "10月安全环保合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "环保违规(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "隐患整改率(%)", "prev": 92.16, "curr": 96.05, "unit": "%"},
          {"name": "隐患排查(项)", "prev": 1500, "curr": 2128, "unit": "项"}
        ]
      },
      "_dimComparison_d6": {
        "title": "10月组织活力",
        "format": "mom",
        "items": [
          {"name": "组织碳盘查启动(项)", "prev": 0, "curr": 1, "unit": "项"},
          {"name": "ESG报告推进(项)", "prev": 0, "curr": 1, "unit": "项"},
          {"name": "ISO体系建设(项)", "prev": 2, "curr": 3, "unit": "项"},
          {"name": "核心人才留存率(%)", "prev": 88, "curr": 96.3, "unit": "%"}
        ]
      }
    },
    "2026-11": {
      "dims": {
        "d1": 20,
        "d2": 40,
        "d3": 35,
        "d4": 75,
        "d5": 90,
        "d6": 55
      },
      "kpis": {
        "d1": [10, 0, 30, 70],
        "d2": [0, 80, 20, 0],
        "d3": [10, 10, 10, 40],
        "d4": [80, 85, 90, 70],
        "d5": [100, 100, 99, 100],
        "d6": [50, 40, 30, 50]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "11月核心KPI达成率",
        "period": "2026年11月",
        "items": [
          {"name": "营业收入(万元)", "budget": 4323, "target": 4323, "actual": 1601, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 10.6, "target": 10.6, "actual": 7.2, "unit": "%"},
          {"name": "净利润(万元)", "budget": 289, "target": 289, "actual": -220, "unit": "万元"},
          {"name": "经营性现金流(万元)", "budget": 1291, "target": 1291, "actual": -2959, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 66.0, "target": 66.0, "actual": 82.1, "unit": "%"},
          {"name": "安全隐患整改率(%)", "budget": 100.0, "target": 100.0, "actual": 99.37, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "11月产品交付达成",
        "format": "mom",
        "items": [
          {"name": "磷铁液产能达成率(%)", "prev": 71.5, "curr": 9.0, "unit": "%"},
          {"name": "磷铁液产量(m³)", "prev": 2129, "curr": 2247, "unit": "m³"},
          {"name": "产销率(%)", "prev": 61, "curr": 122.1, "unit": "%"},
          {"name": "应收账款周转(天)", "prev": 17, "curr": 7.22, "unit": "天"}
        ]
      },
      "_dimComparison_d3": {
        "title": "11月生产效率达成",
        "format": "mom",
        "items": [
          {"name": "磷铁液产能利用率(%)", "prev": 92.54, "curr": 9.0, "unit": "%"},
          {"name": "磷铁液单吨制造成本(元)", "prev": 24031, "curr": 836, "unit": "元"},
          {"name": "磷铁液燃料动力成本(元/吨)", "prev": 3988, "curr": 172, "unit": "元/吨"},
          {"name": "存货周转天数(天)", "prev": 150, "curr": 121.58, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "11月技术创新力",
        "format": "mom",
        "items": [
          {"name": "在研课题(项)", "prev": 7, "curr": 3, "unit": "项"},
          {"name": "氧气氧化浸出降本(元/吨)", "value": 800, "unit": "元/吨"},
          {"name": "二期项目组织保障(项)", "value": 1, "unit": "项"},
          {"name": "高纯硫酸锂除杂验证(项)", "value": 1, "unit": "项"}
        ]
      },
      "_dimComparison_d5": {
        "title": "11月安全环保合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "环保违规(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "隐患整改率(%)", "prev": 96.05, "curr": 99.37, "unit": "%"},
          {"name": "隐患排查(项)", "prev": 2128, "curr": 2363, "unit": "项"}
        ]
      },
      "_dimComparison_d6": {
        "title": "11月组织活力",
        "format": "mom",
        "items": [
          {"name": "平均员工(人)", "value": 237, "unit": "人"},
          {"name": "人均销售收入(万/人)", "value": 6.76, "unit": "万/人"},
          {"name": "人均扣非净利(万/人)", "value": -1.16, "unit": "万/人"},
          {"name": "人工成本占销售比(%)", "value": 15.97, "unit": "%"}
        ]
      }
    }
  },
  "felt": {
    "2026-04": {
      "dims": {
        "d1": 20,
        "d2": 15,
        "d3": 47,
        "d4": 100,
        "d5": 71,
        "d6": 50
      },
      "kpis": {
        "d1": [
          52,
          67,
          33,
          100
        ],
        "d2": [
          52,
          67,
          65,
          96
        ],
        "d3": [
          62,
          84,
          59,
          96
        ],
        "d4": [
          116,
          86,
          100,
          54
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          0,
          50,
          50,
          0
        ]
      },
      "_kpiComparison": {
        "title": "4月核心KPI达成率",
        "period": "2026年4月",
        "items": [
          {
            "name": "销量(吨)",
            "budget": 7795,
            "target": 4500,
            "actual": 4155,
            "unit": "吨"
          },
          {
            "name": "销售收入(万)",
            "budget": 17053,
            "target": 10456,
            "actual": 9887,
            "unit": "万"
          },
          {
            "name": "毛利率(%)",
            "budget": 4.8,
            "target": 0.4,
            "actual": -2.5,
            "unit": "%"
          },
          {
            "name": "期间费用(万)",
            "budget": 366,
            "target": 322,
            "actual": 322,
            "unit": "万"
          },
          {
            "name": "净利润(万)",
            "budget": 443,
            "target": -263,
            "actual": -558,
            "unit": "万"
          },
          {
            "name": "经营现金流(万)",
            "budget": 461,
            "target": 303,
            "actual": 362,
            "unit": "万"
          },
          {
            "name": "到期回款率(%)",
            "budget": 90,
            "target": 90,
            "actual": 69,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "4月经营效益",
        "items": [
          {
            "name": "销量达成率(%)",
            "budget": 7795,
            "target": 4500,
            "actual": 4155,
            "unit": "%"
          },
          {
            "name": "收入达成率(%)",
            "budget": 17053,
            "target": 10456,
            "actual": 9887,
            "unit": "%"
          },
          {
            "name": "毛利率(%)",
            "budget": 4.8,
            "target": 0,
            "actual": -2.5,
            "unit": "%"
          },
          {
            "name": "净利率(%)",
            "budget": 443,
            "target": 0,
            "actual": -558,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "4月运营效率",
        "items": [
          {
            "name": "采购量达成率(%)",
            "budget": 6477,
            "target": 5438,
            "actual": 4007,
            "unit": "%"
          },
          {
            "name": "降本率(%)",
            "budget": 0,
            "target": 6,
            "actual": 1.85,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "4月技术创新力",
        "format": "mom",
        "items": [
          {
            "name": "新产品销量(吨)",
            "prev": 0,
            "curr": 580,
            "unit": "吨"
          },
          {
            "name": "采购降本(万)",
            "prev": 0,
            "curr": 168.91,
            "unit": "万"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "4月风险合规",
        "format": "mom",
        "items": [
          {
            "name": "采购及时到货率(%)",
            "prev": 0,
            "curr": 92,
            "unit": "%"
          },
          {
            "name": "客户审核通过(家)",
            "prev": 0,
            "curr": 1,
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "4月组织活力",
        "format": "mom",
        "items": [
          {
            "name": "战略协议签订(项)",
            "prev": 0,
            "curr": 0,
            "unit": "项"
          },
          {
            "name": "AI项目立项(项)",
            "prev": 0,
            "curr": 0,
            "unit": "项"
          }
        ]
      }
    },
    "2026-05": {
      "dims": {
        "d1": 12,
        "d2": 8,
        "d3": 76,
        "d4": 100,
        "d5": 99,
        "d6": 60
      },
      "kpis": {
        "d1": [
          52,
          67,
          33,
          100
        ],
        "d2": [
          52,
          67,
          65,
          96
        ],
        "d3": [
          62,
          84,
          59,
          96
        ],
        "d4": [
          116,
          86,
          100,
          54
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          0,
          50,
          50,
          0
        ]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "5月核心KPI达标率",
        "period": "2026年5月",
        "items": [
          {
            "name": "销量(吨)",
            "budget": 8115,
            "target": 4500,
            "actual": 3500,
            "unit": "吨"
          },
          {
            "name": "销售收入(万)",
            "budget": 17796,
            "target": 10456,
            "actual": 7758,
            "unit": "万"
          },
          {
            "name": "毛利率(%)",
            "budget": 4.8,
            "target": 0.4,
            "actual": -2.7,
            "unit": "%"
          },
          {
            "name": "期间费用(万)",
            "budget": 375,
            "target": 322,
            "actual": 343,
            "unit": "万"
          },
          {
            "name": "净利润(万)",
            "budget": 471,
            "target": -263,
            "actual": -540,
            "unit": "万"
          },
          {
            "name": "经营现金流(万)",
            "budget": 640,
            "target": 303,
            "actual": 14,
            "unit": "万"
          },
          {
            "name": "到期回款率(%)",
            "budget": 90,
            "target": 90,
            "actual": 66,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "5月经营效益",
        "items": [
          {
            "name": "销量达成率(%)",
            "budget": 8115,
            "target": 4500,
            "actual": 3500,
            "unit": "%"
          },
          {
            "name": "收入达成率(%)",
            "budget": 17796,
            "target": 10456,
            "actual": 7758,
            "unit": "%"
          },
          {
            "name": "毛利率(%)",
            "budget": 4.8,
            "target": 0,
            "actual": -2.7,
            "unit": "%"
          },
          {
            "name": "净利率(%)",
            "budget": 471,
            "target": 0,
            "actual": -540,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "5月运营效率",
        "items": [
          {
            "name": "采购量达成率(%)",
            "budget": 5438,
            "target": 5438,
            "actual": 2798,
            "unit": "%"
          },
          {
            "name": "降本率(%)",
            "budget": 0,
            "target": 6,
            "actual": 9.22,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "5月技术创新力 4月→5月环比",
        "format": "mom",
        "items": [
          {
            "name": "新产品销量(吨)",
            "prev": 580,
            "curr": 615,
            "unit": "吨"
          },
          {
            "name": "采购降本(万)",
            "prev": 168.91,
            "curr": 678.23,
            "unit": "万"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "5月风险合规 4月→5月环比",
        "format": "mom",
        "items": [
          {
            "name": "采购及时到货率(%)",
            "prev": 92,
            "curr": 98,
            "unit": "%"
          },
          {
            "name": "客户审核通过(家)",
            "prev": 1,
            "curr": 3,
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "5月组织活力 4月→5月环比",
        "format": "mom",
        "items": [
          {
            "name": "战略协议签订(项)",
            "prev": 0,
            "curr": 3,
            "unit": "项"
          },
          {
            "name": "AI项目立项(项)",
            "prev": 0,
            "curr": 1,
            "unit": "项"
          }
        ]
      }
    },
    "2026-06": {
      "dims": {
        "d1": 52,
        "d2": 38,
        "d3": 60,
        "d4": 80,
        "d5": 100,
        "d6": 60
      },
      "kpis": {
        "d1": [
          52,
          67,
          33,
          100
        ],
        "d2": [
          52,
          67,
          65,
          96
        ],
        "d3": [
          62,
          84,
          59,
          96
        ],
        "d4": [
          116,
          86,
          100,
          54
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          0,
          50,
          50,
          0
        ]
      },
      "_kpiComparison": {
        "title": "6月核心KPI达成率",
        "period": "2026年6月",
        "items": [
          {"name": "销量(吨)", "budget": 7968, "target": 4976, "actual": 4160, "unit": "吨"},
          {"name": "销售收入(万元)", "budget": 17500, "target": 11675, "actual": 9457, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 4.86, "target": 1.60, "actual": 0.96, "unit": "%"},
          {"name": "期间费用(万元)", "budget": 377, "target": 325, "actual": 364, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 459, "target": -122, "actual": -262, "unit": "万元"},
          {"name": "经营现金流(万元)", "budget": 732, "target": 59, "actual": 59, "unit": "万元"},
          {"name": "到期回款率(%)", "budget": 90.0, "target": 90.0, "actual": 95.8, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "6月经营效益",
        "format": "mom",
        "items": [
          {"name": "电解液销量(吨)", "prev": 4800, "curr": 4160, "unit": "吨"},
          {"name": "营业收入(万元)", "prev": 12000, "curr": 9457, "unit": "万元"},
          {"name": "净利润(万元)", "prev": -100, "curr": -262, "unit": "万元"},
          {"name": "回款率(%)", "prev": 96.0, "curr": 95.8, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "6月运营效率",
        "format": "mom",
        "items": [
          {"name": "采购降本率(%)", "prev": 5.0, "curr": 7.39, "unit": "%"},
          {"name": "目标达成率(%)", "prev": 95.0, "curr": 84.0, "unit": "%"},
          {"name": "产能利用率(%)", "prev": 85.0, "curr": 62.0, "unit": "%"},
          {"name": "回款率(%)", "prev": 90.0, "curr": 95.8, "unit": "%"}
        ]
      },
      "_dimComparison_d4": {
        "title": "6月技术创新力",
        "format": "mom",
        "items": [
          {"name": "新产品配方销量(吨)", "prev": 300, "curr": 416.5, "unit": "吨"},
          {"name": "技术交流次数(次)", "prev": 15, "curr": 26, "unit": "次"},
          {"name": "在研项目(项)", "prev": 5, "curr": 6, "unit": "项"},
          {"name": "配方开发数量(批)", "prev": 18, "curr": 54, "unit": "批"}
        ]
      },
      "_dimComparison_d5": {
        "title": "6月风险合规",
        "format": "mom",
        "items": [
          {"name": "安全隐患整改率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "安全教育完成率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "排查隐患(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "客户投诉(次)", "prev": 0, "curr": 0, "unit": "次"}
        ]
      },
      "_dimComparison_d6": {
        "title": "6月组织活力",
        "format": "mom",
        "items": [
          {"name": "AI项目立项(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "新客户开发(家)", "prev": 2, "curr": 3, "unit": "家"},
          {"name": "人才引进(人)", "prev": 2, "curr": 3, "unit": "人"},
          {"name": "数字化项目(项)", "prev": 1, "curr": 1, "unit": "项"}
        ]
      }
    },
    "2026-07": {
      "dims": {
        "d1": 52,
        "d2": 52,
        "d3": 60,
        "d4": 85,
        "d5": 95,
        "d6": 50
      },
      "kpis": {
        "d1": [
          52,
          67,
          33,
          100
        ],
        "d2": [
          38,
          52,
          65,
          96
        ],
        "d3": [
          62,
          84,
          59,
          96
        ],
        "d4": [
          116,
          86,
          100,
          54
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          0,
          50,
          50,
          0
        ]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "7月核心KPI达成率",
        "period": "2026年7月",
        "items": [
          {"name": "销量(吨)", "budget": 5427, "target": 5427, "actual": 5427, "unit": "吨"},
          {"name": "营业收入(亿元)", "budget": 1.18, "target": 1.18, "actual": 1.18, "unit": "亿元"},
          {"name": "毛利率(%)", "budget": 0.2, "target": 0.2, "actual": -1.0, "unit": "%"},
          {"name": "净利润(万元)", "budget": -388, "target": -388, "actual": -388, "unit": "万元"},
          {"name": "到期回款率(%)", "budget": 90.0, "target": 90.0, "actual": 91.0, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "7月经营效益",
        "format": "mom",
        "items": [
          {"name": "电解液销量(吨)", "prev": 4160, "curr": 5427, "unit": "吨"},
          {"name": "均售价(元/吨)", "prev": 22128, "curr": 21742, "unit": "元/吨"},
          {"name": "营业收入(万元)", "prev": 9457, "curr": 11799, "unit": "万元"},
          {"name": "净利润(万元)", "prev": -262, "curr": -388, "unit": "万元"},
          {"name": "采购降本率(%)", "prev": 7.39, "curr": 0.24, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "7月运营效率",
        "format": "mom",
        "items": [
          {"name": "目标达成率(%)", "prev": 84.0, "curr": 94.5, "unit": "%"},
          {"name": "单吨加工成本(元/吨)", "prev": 1778, "curr": 1552, "unit": "元/吨"},
          {"name": "回款率(%)", "prev": 95.8, "curr": 91.0, "unit": "%"}
        ]
      },
      "_dimComparison_d4": {
        "title": "7月技术创新力",
        "format": "mom",
        "items": [
          {"name": "新产品配方销量(吨)", "prev": 416.5, "curr": 416, "unit": "吨"},
          {"name": "技术交流次数(次)", "prev": 26, "curr": 46, "unit": "次"},
          {"name": "在研项目(项)", "prev": 6, "curr": 15, "unit": "项"},
          {"name": "配方开发数量(批)", "prev": 54, "curr": 120, "unit": "批"}
        ]
      },
      "_dimComparison_d5": {
        "title": "7月风险合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "安全隐患整改率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "客户投诉(次)", "prev": 0, "curr": 0, "unit": "次"},
          {"name": "到期回款率(%)", "prev": 95.8, "curr": 91.0, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "7月组织活力",
        "format": "mom",
        "items": [
          {"name": "AI项目立项(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "新客户开发(家)", "prev": 1, "curr": 3, "unit": "家"},
          {"name": "人才引进(人)", "prev": 3, "curr": 3, "unit": "人"},
          {"name": "数字化项目(项)", "prev": 1, "curr": 1, "unit": "项"}
        ]
      }
    },
    "2026-08": {
      "dims": {
        "d1": 35,
        "d2": 88,
        "d3": 90,
        "d4": 90,
        "d5": 60,
        "d6": 70
      },
      "kpis": {
        "d1": [110, 0, 0, 100],
        "d2": [120, 100, 120, 0],
        "d3": [80, 90, 100, 95],
        "d4": [110, 120, 100, 95],
        "d5": [50, 30, 30, 0],
        "d6": [0, 100, 50, 80]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "8月核心KPI达成率",
        "period": "2026年8月",
        "items": [
          {"name": "销量(吨)", "budget": 33022, "target": 6588, "actual": 7573, "unit": "吨"},
          {"name": "单吨制造加工成本(元/吨)", "budget": 1754, "target": 1319, "actual": 1242, "unit": "元/吨"},
          {"name": "营业收入(亿元)", "budget": 7.67, "target": 1.45, "actual": 1.66, "unit": "亿元"},
          {"name": "毛利率(%)", "budget": -1.00, "target": 0.67, "actual": -0.25, "unit": "%"},
          {"name": "净利润(万元)", "budget": -4330, "target": -224, "actual": -428, "unit": "万元"},
          {"name": "到期回款率(%)", "budget": 79.0, "target": 90.0, "actual": 88.0, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "8月经营效益",
        "format": "mom",
        "items": [
          {"name": "电解液销量(吨)", "prev": 5427, "curr": 7573, "unit": "吨"},
          {"name": "均售价(元/吨)", "prev": 21742, "curr": 21927, "unit": "元/吨"},
          {"name": "营业收入(万元)", "prev": 11799, "curr": 16605, "unit": "万元"},
          {"name": "净利润(万元)", "prev": -388, "curr": -428, "unit": "万元"},
          {"name": "采购降本率(%)", "prev": 0.24, "curr": 12.35, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "8月运营效率",
        "format": "mom",
        "items": [
          {"name": "目标达成率(%)", "prev": 94.5, "curr": 100.0, "unit": "%"},
          {"name": "单吨加工成本(元/吨)", "prev": 1552, "curr": 1242, "unit": "元/吨"},
          {"name": "回款率(%)", "prev": 91.0, "curr": 88.0, "unit": "%"}
        ]
      },
      "_dimComparison_d4": {
        "title": "8月技术创新力",
        "format": "mom",
        "items": [
          {"name": "新产品配方销量(吨)", "prev": 416, "curr": 540, "unit": "吨"},
          {"name": "技术交流次数(次)", "prev": 46, "curr": 60, "unit": "次"},
          {"name": "在研项目(项)", "prev": 15, "curr": 20, "unit": "项"},
          {"name": "配方开发数量(批)", "prev": 120, "curr": 150, "unit": "批"}
        ]
      },
      "_dimComparison_d5": {
        "title": "8月风险合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 1, "unit": "起"},
          {"name": "安全隐患整改率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "客户投诉(次)", "prev": 0, "curr": 5, "unit": "次"},
          {"name": "到期回款率(%)", "prev": 91.0, "curr": 88.0, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "8月组织活力",
        "format": "mom",
        "items": [
          {"name": "AI项目立项(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "新客户开发(家)", "prev": 3, "curr": 4, "unit": "家"},
          {"name": "人才引进(人)", "prev": 3, "curr": 2, "unit": "人"},
          {"name": "数字化项目(项)", "prev": 1, "curr": 2, "unit": "项"}
        ]
      }
    },
    "2026-09": {
      "dims": {
        "d1": 74,
        "d2": 72,
        "d3": 70,
        "d4": 88,
        "d5": 88,
        "d6": 76
      },
      "kpis": {
        "d1": [92, 92, 93, 98],
        "d2": [89, 113, 100, 102],
        "d3": [90, 93, 98, 100],
        "d4": [110, 120, 100, 95],
        "d5": [100, 100, 100, 4],
        "d6": [2, 1, 2, 2]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "9月核心KPI达成率",
        "period": "2026年9月",
        "items": [
          {"name": "销量(吨)", "budget": 7281, "target": 7281, "actual": 6723, "unit": "吨"},
          {"name": "单吨制造加工成本(元/吨)", "budget": 1205, "target": 1205, "actual": 1296, "unit": "元/吨"},
          {"name": "营业收入(亿元)", "budget": 1.82, "target": 1.82, "actual": 1.67, "unit": "亿元"},
          {"name": "毛利率(%)", "budget": 1.68, "target": 1.68, "actual": 2.15, "unit": "%"},
          {"name": "净利润(万元)", "budget": -49, "target": -49, "actual": 8, "unit": "万元"},
          {"name": "到期回款率(%)", "budget": 90.0, "target": 90.0, "actual": 98.0, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "9月经营效益",
        "format": "mom",
        "items": [
          {"name": "电解液销量(吨)", "prev": 7573, "curr": 6723, "unit": "吨"},
          {"name": "均售价(元/吨)", "prev": 21927, "curr": 24793, "unit": "元/吨"},
          {"name": "营业收入(万元)", "prev": 16605, "curr": 16667, "unit": "万元"},
          {"name": "净利润(万元)", "prev": -428, "curr": 8, "unit": "万元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "9月运营效率",
        "format": "mom",
        "items": [
          {"name": "交付目标达成率(%)", "prev": 100.0, "curr": 90.0, "unit": "%"},
          {"name": "单吨加工成本(元/吨)", "prev": 1242, "curr": 1296, "unit": "元/吨"},
          {"name": "到期回款率(%)", "prev": 88.0, "curr": 98.0, "unit": "%"},
          {"name": "库存周转天数(天)", "prev": 17.5, "curr": 18.3, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "9月技术创新力",
        "format": "mom",
        "items": [
          {"name": "量产导入项目(项)", "prev": 4, "curr": 6, "unit": "项"},
          {"name": "研发测试项目(项)", "prev": 3, "curr": 4, "unit": "项"},
          {"name": "客户审核通过(项)", "prev": 2, "curr": 4, "unit": "项"},
          {"name": "钠电客户送样(家)", "prev": 2, "curr": 3, "unit": "家"}
        ]
      },
      "_dimComparison_d5": {
        "title": "9月风险合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 1, "curr": 0, "unit": "起"},
          {"name": "环保违规(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "客户投诉(次)", "prev": 5, "curr": 0, "unit": "次"},
          {"name": "客户抱怨(起)", "prev": 3, "curr": 4, "unit": "起"}
        ]
      },
      "_dimComparison_d6": {
        "title": "9月组织活力",
        "format": "mom",
        "items": [
          {"name": "研发管培生复试(人)", "prev": 0, "curr": 2, "unit": "人"},
          {"name": "MES功能上线(项)", "prev": 1, "curr": 2, "unit": "项"},
          {"name": "数字化项目(项)", "prev": 2, "curr": 2, "unit": "项"},
          {"name": "AI应用场景(项)", "prev": 1, "curr": 1, "unit": "项"}
        ]
      }
    },
    "2026-10": {
      "dims": {
        "d1": 78,
        "d2": 76,
        "d3": 72,
        "d4": 90,
        "d5": 95,
        "d6": 80
      },
      "kpis": {
        "d1": [90, 114, 102, 113],
        "d2": [94, 97, 100, 100],
        "d3": [85, 84, 84, 100],
        "d4": [90, 70, 60, 80],
        "d5": [0, 0, 0, 94],
        "d6": [211, 30, 76, 100]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "10月核心KPI达成率",
        "period": "2026年10月",
        "items": [
          {"name": "营业收入(万元)", "budget": 17856, "target": 17856, "actual": 16017, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 3.08, "target": 3.08, "actual": 3.52, "unit": "%"},
          {"name": "净利润(万元)", "budget": 257, "target": 257, "actual": 262, "unit": "万元"},
          {"name": "经营性现金流(万元)", "budget": -3827, "target": -3827, "actual": -3001, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 65.1, "target": 65.1, "actual": 64.6, "unit": "%"},
          {"name": "ROE(%)", "budget": 0.56, "target": 0.56, "actual": 0.57, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "10月经营效益",
        "format": "snapshot",
        "items": [
          {"name": "电解液销量(吨)", "value": 6337, "unit": "吨"},
          {"name": "均售价(元/吨)", "value": 25275, "unit": "元/吨"},
          {"name": "营业收入(万元)", "value": 16017, "unit": "万元"},
          {"name": "毛利率(%)", "value": 3.52, "unit": "%"},
          {"name": "净利润(万元)", "value": 262, "unit": "万元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "10月运营效率",
        "format": "snapshot",
        "items": [
          {"name": "产能利用率(%)", "value": 25, "unit": "%"},
          {"name": "存货周转天数(天)", "value": 17.9, "unit": "天"},
          {"name": "设备综合效率OEE(%)", "value": 49.76, "unit": "%"},
          {"name": "订单交付及时率(%)", "value": 100, "unit": "%"},
          {"name": "应收账款周转天数(天)", "value": 93, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "10月技术创新力",
        "format": "snapshot",
        "items": [
          {"name": "宁德E641新牌号导入(%)", "value": 90, "unit": "%"},
          {"name": "楚能100AH配方及验证(%)", "value": 70, "unit": "%"},
          {"name": "6F/VC战略长协(%)", "value": 60, "unit": "%"},
          {"name": "安庆基地宁德准入(%)", "value": 70, "unit": "%"},
          {"name": "五年及年度规划(%)", "value": 80, "unit": "%"}
        ]
      },
      "_dimComparison_d5": {
        "title": "10月风险合规",
        "format": "snapshot",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保违规(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "隐患整改率(%)", "value": 94.3, "unit": "%"},
          {"name": "三废排放合规率(%)", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "10月组织活力",
        "format": "snapshot",
        "items": [
          {"name": "员工人数(人)", "value": 211, "unit": "人"},
          {"name": "人效(吨/人)", "value": 30.03, "unit": "吨/人"},
          {"name": "人均产值(万元/人)", "value": 75.9, "unit": "万元/人"},
          {"name": "核心人才留存率(%)", "value": 100, "unit": "%"},
          {"name": "项目按期完成率(%)", "value": 90, "unit": "%"}
        ]
      }
    },
    "2026-11": {
      "dims": {
        "d1": 40,
        "d2": 68,
        "d3": 72,
        "d4": 85,
        "d5": 88,
        "d6": 75
      },
      "kpis": {
        "d1": [74, 55, 19, 20],
        "d2": [100, 98, 82, 53],
        "d3": [95, 100, 100, 95],
        "d4": [95, 80, 85, 90],
        "d5": [100, 99, 100, 84],
        "d6": [100, 100, 100, 100]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "11月核心KPI达成率",
        "period": "2026年11月",
        "items": [
          {"name": "营业收入(万元)", "budget": 22279, "target": 22279, "actual": 16418, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 5.3, "target": 5.3, "actual": 2.9, "unit": "%"},
          {"name": "净利润(万元)", "budget": 735, "target": 735, "actual": 138, "unit": "万元"},
          {"name": "经营性现金流(万元)", "budget": 965, "target": 965, "actual": -2377, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 65.1, "target": 65.1, "actual": 64.4, "unit": "%"},
          {"name": "ROE(%)", "budget": 1.5, "target": 1.5, "actual": 0.3, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "11月经营效益",
        "format": "snapshot",
        "items": [
          {"name": "电解液销量(吨)", "value": 6653, "unit": "吨"},
          {"name": "均售价(元/吨)", "value": 24678, "unit": "元/吨"},
          {"name": "营业收入(万元)", "value": 16418, "unit": "万元"},
          {"name": "毛利率(%)", "value": 2.9, "unit": "%"},
          {"name": "净利润(万元)", "value": 138, "unit": "万元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "11月运营效率",
        "format": "snapshot",
        "items": [
          {"name": "产量(吨)", "value": 6843, "unit": "吨"},
          {"name": "存货周转天数(天)", "value": 12, "unit": "天"},
          {"name": "应付款天数(天)", "value": 77, "unit": "天"},
          {"name": "预付天数(天)", "value": 1, "unit": "天"},
          {"name": "应收账款周转天数(天)", "value": 104, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "11月技术创新与项目推进",
        "format": "snapshot",
        "items": [
          {"name": "宁德E657新牌号导入(%)", "value": 90, "unit": "%"},
          {"name": "2027年客户长协签约(%)", "value": 80, "unit": "%"},
          {"name": "6F/VC战略长协(%)", "value": 85, "unit": "%"},
          {"name": "安庆基地宁德准入(%)", "value": 75, "unit": "%"},
          {"name": "五年及年度规划(%)", "value": 90, "unit": "%"}
        ]
      },
      "_dimComparison_d5": {
        "title": "11月风险合规",
        "format": "snapshot",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保违规(项)", "value": 0, "unit": "项"},
          {"name": "信用期外应收占比(%)", "value": 16.5, "unit": "%"},
          {"name": "隐患整改率(%)", "value": 98.75, "unit": "%"},
          {"name": "三废排放合规率(%)", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "11月组织活力与人效",
        "format": "snapshot",
        "items": [
          {"name": "员工人数(人)", "value": 218, "unit": "人"},
          {"name": "人效(吨/人)", "value": 30.52, "unit": "吨/人"},
          {"name": "人均产值(万元/人)", "value": 31, "unit": "万元/人"},
          {"name": "人均销售收入(万元/人)", "value": 75, "unit": "万元/人"},
          {"name": "人均净利润(万元/人)", "value": 0.6, "unit": "万元/人"}
        ]
      }
    }
  },
    "2026-08": {
      "dims": {
        "d1": 52,
        "d2": 46,
        "d3": 81,
        "d4": 80,
        "d5": 96,
        "d6": 46
      },
      "kpis": {
        "d1": [115, 0, 0, 84],
        "d2": [115, 100, 115, 0],
        "d3": [115, 100, 60, 100],
        "d4": [100, 206, 60, 60],
        "d5": [100, 100, 100, 76],
        "d6": [0, 50, 50, 50]
      }
    },
  "lhy": {
    "2026-03": {
      "dims": {
        "d1": 100,
        "d2": 100,
        "d3": 100,
        "d4": 100,
        "d5": 100,
        "d6": 100
      },
      "kpis": {
        "d1": [
          100,
          100,
          100,
          100
        ],
        "d2": [
          100,
          100,
          100,
          100
        ],
        "d3": [
          100,
          100,
          100,
          100
        ],
        "d4": [
          100,
          100,
          100,
          100
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          100,
          100,
          100,
          100
        ]
      },
      "_kpiComparison": {
        "title": "3月核心KPI达标率",
        "period": "2026年3月",
        "items": [
          {
            "name": "销售收入(万)",
            "budget": 14758,
            "target": 14758,
            "actual": 14769,
            "unit": "万元"
          },
          {
            "name": "净利润(万)",
            "budget": 1300,
            "target": 1300,
            "actual": 1618,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "budget": 24.3,
            "target": 24.3,
            "actual": 24.3,
            "unit": "%"
          },
          {
            "name": "期间费用率(%)",
            "budget": 9.79,
            "target": 9.79,
            "actual": 8.5,
            "unit": "%"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 51,
            "unit": "天"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "3月品类销售达成",
        "items": [
          {
            "name": "冷却液(万)",
            "budget": 50000,
            "target": 4167,
            "actual": 10410,
            "unit": "万元"
          },
          {
            "name": "汽机油(万)",
            "budget": 40000,
            "target": 3333,
            "actual": 9650,
            "unit": "万元"
          },
          {
            "name": "柴机油(万)",
            "budget": 15000,
            "target": 1250,
            "actual": 4272,
            "unit": "万元"
          },
          {
            "name": "变速箱油(万)",
            "budget": 6000,
            "target": 500,
            "actual": 1080,
            "unit": "万元"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "3月运营效率指标",
        "items": [
          {
            "name": "海外市场(万)",
            "budget": 10000,
            "target": 833,
            "actual": 2045,
            "unit": "万元"
          },
          {
            "name": "工业油(万)",
            "budget": 5000,
            "target": 417,
            "actual": 67,
            "unit": "万元"
          },
          {
            "name": "玻璃水(万)",
            "budget": 7000,
            "target": 583,
            "actual": 380,
            "unit": "万元"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 51,
            "unit": "天"
          }
        ]
      }
    },
    "2026-04": {
      "dims": {
        "d1": 96,
        "d2": 100,
        "d3": 100,
        "d4": 94,
        "d5": 75,
        "d6": 100
      },
      "kpis": {
        "d1": [
          100,
          90,
          94,
          100
        ],
        "d2": [
          100,
          100,
          100,
          100
        ],
        "d3": [
          100,
          100,
          100,
          100
        ],
        "d4": [
          100,
          100,
          100,
          75
        ],
        "d5": [
          100,
          100,
          100,
          0
        ],
        "d6": [
          100,
          100,
          100,
          100
        ]
      },
      "_kpiComparison": {
        "title": "4月核心KPI达标率",
        "period": "2026年4月",
        "items": [
          {
            "name": "销售收入(万)",
            "budget": 8530,
            "target": 8530,
            "actual": 11881,
            "unit": "万元"
          },
          {
            "name": "净利润(万)",
            "budget": 1125,
            "target": 1125,
            "actual": 1007,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "budget": 24.3,
            "target": 24.3,
            "actual": 22.8,
            "unit": "%"
          },
          {
            "name": "期间费用率(%)",
            "budget": 13.67,
            "target": 13.67,
            "actual": 12,
            "unit": "%"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 51,
            "unit": "天"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "4月品类销售达成",
        "items": [
          {
            "name": "冷却液(万)",
            "budget": 50000,
            "target": 4167,
            "actual": 14431,
            "unit": "万元"
          },
          {
            "name": "汽机油(万)",
            "budget": 40000,
            "target": 3333,
            "actual": 14854,
            "unit": "万元"
          },
          {
            "name": "柴机油(万)",
            "budget": 15000,
            "target": 1250,
            "actual": 5902,
            "unit": "万元"
          },
          {
            "name": "变速箱油(万)",
            "budget": 6000,
            "target": 500,
            "actual": 1630,
            "unit": "万元"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "4月运营效率指标",
        "items": [
          {
            "name": "海外市场(万)",
            "budget": 10000,
            "target": 833,
            "actual": 2613,
            "unit": "万元"
          },
          {
            "name": "工业油(万)",
            "budget": 5000,
            "target": 417,
            "actual": 67,
            "unit": "万元"
          },
          {
            "name": "玻璃水(万)",
            "budget": 7000,
            "target": 583,
            "actual": 585,
            "unit": "万元"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 51,
            "unit": "天"
          }
        ]
      }
    },
    "2026-05": {
      "dims": {
        "d1": 98,
        "d2": 98,
        "d3": 83,
        "d4": 85,
        "d5": 80,
        "d6": 65
      },
      "kpis": {
        "d1": [
          10,
          9.79,
          9.3,
          10
        ],
        "d2": [
          10,
          9.79,
          9.3,
          10
        ],
        "d3": [
          10,
          3.19,
          10,
          10
        ],
        "d4": [
          10,
          10,
          8,
          6
        ],
        "d5": [
          10,
          10,
          7,
          5
        ],
        "d6": [
          8,
          5,
          7,
          6
        ]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "5月核心KPI达标率",
        "period": "2026年5月",
        "items": [
          {
            "name": "销售收入(万)",
            "budget": 10865,
            "target": 10865,
            "actual": 11123,
            "unit": "万元"
          },
          {
            "name": "净利润(万)",
            "budget": 1109,
            "target": 1109,
            "actual": 1086,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "budget": 24.3,
            "target": 24.3,
            "actual": 22.6,
            "unit": "%"
          },
          {
            "name": "期间费用率(%)",
            "budget": 11.08,
            "target": 11.08,
            "actual": 9.8,
            "unit": "%"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 50,
            "unit": "天"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "5月品类销售达成",
        "items": [
          {
            "name": "冷却液(万)",
            "budget": 50000,
            "target": 4167,
            "actual": 19591,
            "unit": "万元"
          },
          {
            "name": "汽机油(万)",
            "budget": 40000,
            "target": 3333,
            "actual": 17816,
            "unit": "万元"
          },
          {
            "name": "柴机油(万)",
            "budget": 15000,
            "target": 1250,
            "actual": 6527,
            "unit": "万元"
          },
          {
            "name": "变速箱油(万)",
            "budget": 6000,
            "target": 500,
            "actual": 1994,
            "unit": "万元"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "5月运营效率指标",
        "items": [
          {
            "name": "海外市场(万)",
            "budget": 10000,
            "target": 833,
            "actual": 4015,
            "unit": "万元"
          },
          {
            "name": "工业油(万)",
            "budget": 5000,
            "target": 417,
            "actual": 133,
            "unit": "万元"
          },
          {
            "name": "玻璃水(万)",
            "budget": 7000,
            "target": 583,
            "actual": 788,
            "unit": "万元"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 50,
            "unit": "天"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "5月技术创新力 4月→5月环比",
        "format": "mom",
        "items": [
          {
            "name": "新产品销量(吨)",
            "prev": 580,
            "curr": 615,
            "unit": "吨"
          },
          {
            "name": "采购降本(万)",
            "prev": 168.91,
            "curr": 678.23,
            "unit": "万元"
          },
          {
            "name": "技术服务项目(个)",
            "prev": 0,
            "curr": 4,
            "unit": "个"
          },
          {
            "name": "OEM认证(项)",
            "prev": 0,
            "curr": 1,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "5月风险合规 4月→5月环比",
        "format": "mom",
        "items": [
          {
            "name": "采购及时到货率(%)",
            "prev": 92,
            "curr": 98,
            "unit": "%"
          },
          {
            "name": "客户审核通过(家)",
            "prev": 1,
            "curr": 3,
            "unit": "家"
          },
          {
            "name": "质量体系认证推进",
            "prev": 0,
            "curr": 1,
            "unit": "项"
          },
          {
            "name": "供应商渠道问题(个)",
            "prev": 0,
            "curr": 1,
            "unit": "个"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "5月组织活力 4月→5月环比",
        "format": "mom",
        "items": [
          {
            "name": "新客户开发(家)",
            "prev": 0,
            "curr": 10,
            "unit": "家"
          },
          {
            "name": "AI项目立项(项)",
            "prev": 0,
            "curr": 0,
            "unit": "项"
          },
          {
            "name": "海外客户开发(家)",
            "prev": 0,
            "curr": 2,
            "unit": "家"
          },
          {
            "name": "数字化项目(个)",
            "prev": 0,
            "curr": 1,
            "unit": "个"
          }
        ]
      }
    },
    "2026-06": {
      "dims": {
        "d1": 81,
        "d2": 100,
        "d3": 92,
        "d4": 90,
        "d5": 100,
        "d6": 85
      },
      "kpis": {
        "d1": [
          80.3,
          59.3,
          95.8,
          90
        ],
        "d2": [
          100,
          100,
          100,
          100
        ],
        "d3": [
          100,
          100,
          100,
          80
        ],
        "d4": [
          120,
          120,
          120,
          90
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          100,
          100,
          120,
          120
        ]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "6月核心KPI达标率",
        "period": "2026年6月",
        "items": [
          {
            "name": "销售收入(万)",
            "budget": 12452,
            "target": 12452,
            "actual": 10000,
            "unit": "万元"
          },
          {
            "name": "净利润(万)",
            "budget": 1418,
            "target": 1418,
            "actual": 841,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "budget": 24.3,
            "target": 24.3,
            "actual": 23.29,
            "unit": "%"
          },
          {
            "name": "期间费用率(%)",
            "budget": 10.11,
            "target": 10.11,
            "actual": 11.24,
            "unit": "%"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 49,
            "unit": "天"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "6月品类销售达成",
        "items": [
          {
            "name": "冷却液(万)",
            "budget": 50000,
            "target": 4167,
            "actual": 25820,
            "unit": "万元"
          },
          {
            "name": "汽机油(万)",
            "budget": 40000,
            "target": 3333,
            "actual": 19680,
            "unit": "万元"
          },
          {
            "name": "柴机油(万)",
            "budget": 15000,
            "target": 1250,
            "actual": 7119,
            "unit": "万元"
          },
          {
            "name": "变速箱油(万)",
            "budget": 6000,
            "target": 500,
            "actual": 2325,
            "unit": "万元"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "6月运营效率指标",
        "items": [
          {
            "name": "海外市场(万)",
            "budget": 10000,
            "target": 833,
            "actual": 4597,
            "unit": "万元"
          },
          {
            "name": "工业油(万)",
            "budget": 5000,
            "target": 417,
            "actual": 163,
            "unit": "万元"
          },
          {
            "name": "玻璃水(万)",
            "budget": 7000,
            "target": 583,
            "actual": 970,
            "unit": "万元"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 49,
            "unit": "天"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "6月技术创新力 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "新产品下线(款)",
            "prev": 3,
            "curr": 7,
            "unit": "款"
          },
          {
            "name": "客户审核通过(家)",
            "prev": 3,
            "curr": 6,
            "unit": "家"
          },
          {
            "name": "品牌内容发布(篇)",
            "prev": 15,
            "curr": 24,
            "unit": "篇"
          },
          {
            "name": "华为中试进展",
            "prev": 0,
            "curr": 90,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "6月风险合规 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "安全事故(起)",
            "prev": 0,
            "curr": 0,
            "unit": "起"
          },
          {
            "name": "诉讼案件(件)",
            "prev": 0,
            "curr": 0,
            "unit": "件"
          },
          {
            "name": "零碳工厂认证",
            "prev": 0,
            "curr": 100,
            "unit": "%"
          },
          {
            "name": "安全月活动完成率(%)",
            "prev": 0,
            "curr": 300,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "6月组织活力 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "AI智能体项目(项)",
            "prev": 0,
            "curr": 1,
            "unit": "项"
          },
          {
            "name": "新客户导入(家)",
            "prev": 2,
            "curr": 3,
            "unit": "家"
          },
          {
            "name": "海外市场拓展(国)",
            "prev": 3,
            "curr": 5,
            "unit": "国"
          },
          {
            "name": "数字化项目(项)",
            "prev": 2,
            "curr": 3,
            "unit": "项"
          }
        ]
      }
    },
    "2026-07": {
      "dims": {
        "d1": 92,
        "d2": 88,
        "d3": 90,
        "d4": 68,
        "d5": 83,
        "d6": 82
      },
      "kpis": null
    },
    "2026-08": {
      "dims": {
        "d1": 64,
        "d2": 62,
        "d3": 78,
        "d4": 78,
        "d5": 88,
        "d6": 80
      },
      "kpis": {
        "d1": [
          90,
          26,
          73,
          88
        ],
        "d2": [
          62,
          60,
          65,
          70
        ],
        "d3": [
          80,
          92,
          85,
          82
        ],
        "d4": [
          78,
          80,
          75,
          78
        ],
        "d5": [
          85,
          88,
          90,
          92
        ],
        "d6": [
          80,
          82,
          78,
          80
        ]
      },
      "_kpiComparison": {
        "title": "8月核心KPI达标率",
        "period": "2026年8月",
        "items": [
          {
            "name": "产量(T)",
            "budget": 17188,
            "target": 17188,
            "actual": 12113,
            "unit": "T"
          },
          {
            "name": "营业收入(万)",
            "budget": 10340,
            "target": 10340,
            "actual": 9265,
            "unit": "万元"
          },
          {
            "name": "净利润(万)",
            "budget": 886,
            "target": 886,
            "actual": 225,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "budget": 24.3,
            "target": 24.3,
            "actual": 17.81,
            "unit": "%"
          },
          {
            "name": "资产负债率(%)",
            "budget": 60,
            "target": 60,
            "actual": 57,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "8月品类销售达成（YTD截止8/29）",
        "items": [
          {
            "name": "冷却液(万)",
            "budget": 50000,
            "target": 50000,
            "actual": 34423,
            "unit": "万元"
          },
          {
            "name": "汽机油(万)",
            "budget": 40000,
            "target": 40000,
            "actual": 25760,
            "unit": "万元"
          },
          {
            "name": "柴机油(万)",
            "budget": 15000,
            "target": 15000,
            "actual": 8608,
            "unit": "万元"
          },
          {
            "name": "变速箱油(万)",
            "budget": 6000,
            "target": 6000,
            "actual": 3047,
            "unit": "万元"
          },
          {
            "name": "工业油(万)",
            "budget": 5000,
            "target": 5000,
            "actual": 264,
            "unit": "万元"
          },
          {
            "name": "玻璃水(万)",
            "budget": 7000,
            "target": 7000,
            "actual": 1283,
            "unit": "万元"
          },
          {
            "name": "海外市场(万)",
            "budget": 10000,
            "target": 10000,
            "actual": 8561,
            "unit": "万元"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "8月运营效率指标",
        "items": [
          {
            "name": "单吨生产成本(元)",
            "budget": 4051,
            "target": 4051,
            "actual": 5068,
            "unit": "元"
          },
          {
            "name": "到期应收回收率(%)",
            "budget": 90,
            "target": 90,
            "actual": 92,
            "unit": "%"
          },
          {
            "name": "应收账款天数",
            "budget": 52,
            "target": 52,
            "actual": 51,
            "unit": "天"
          },
          {
            "name": "海外市场YTD(万)",
            "budget": 10000,
            "target": 10000,
            "actual": 8561,
            "unit": "万元"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "8月技术创新（研发项目）",
        "items": [
          {
            "name": "四代低导LC420推进",
            "value": 75,
            "unit": "%"
          },
          {
            "name": "数据中心冷却液D4092",
            "value": 70,
            "unit": "%"
          },
          {
            "name": "浸没式冷却油D4016",
            "value": 70,
            "unit": "%"
          },
          {
            "name": "新能源润滑脂系列",
            "value": 68,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "8月风险合规",
        "items": [
          {
            "name": "ISO三体系再认证",
            "value": 100,
            "unit": "%"
          },
          {
            "name": "GHS/PPWR合规",
            "value": 85,
            "unit": "%"
          },
          {
            "name": "零安全事故",
            "value": 100,
            "unit": "%"
          },
          {
            "name": "到期应收回收率",
            "value": 92,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "8月组织活力",
        "items": [
          {
            "name": "海外展会高价值线索",
            "value": 3,
            "unit": "个"
          },
          {
            "name": "GEO知识库AI引用",
            "value": 1403,
            "unit": "次"
          },
          {
            "name": "电商绿瓜新品",
            "value": 6,
            "unit": "款"
          },
          {
            "name": "校招启动",
            "value": 1,
            "unit": "项"
          }
        ]
      }
    },
    "2026-09": {
      "dims": {
        "d1": 38,
        "d2": 70,
        "d3": 82,
        "d4": 82,
        "d5": 92,
        "d6": 85
      },
      "kpis": {
        "d1": [73, 78, 87, 33],
        "d2": [38788, 43083, 10561],
        "d3": [100, 101, 49],
        "d4": [12, 68, 22],
        "d5": [100, 100, 100, 100, 100],
        "d6": [1, 6, 8]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "9月核心KPI达成率",
        "period": "2026年9月",
        "items": [
          {"name": "营业收入(万元)", "budget": 14241, "target": 14241, "actual": 11115, "unit": "万元"},
          {"name": "产量(吨)", "budget": 23397, "target": 23397, "actual": 17100, "unit": "吨"},
          {"name": "净利润(万元)", "budget": 1295, "target": 1295, "actual": 431, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 22.56, "target": 22.56, "actual": 19.51, "unit": "%"},
          {"name": "单吨生产成本(元/吨)", "budget": 4748, "target": 4748, "actual": 4748, "unit": "元/吨"},
          {"name": "资产负债率(%)", "budget": 55, "target": 55, "actual": 49, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "9月经营效益",
        "format": "mom",
        "items": [
          {"name": "冷却液YTD(万元)", "prev": 30491, "curr": 38788, "unit": "万元"},
          {"name": "油品YTD(万元)", "prev": 22404, "curr": 43083, "unit": "万元"},
          {"name": "海外市场YTD(万元)", "prev": 6471, "curr": 10561, "unit": "万元"},
          {"name": "玻璃水YTD(万元)", "prev": 1165, "curr": 1447, "unit": "万元"},
          {"name": "新客户开发(家)", "prev": 3, "curr": 6, "unit": "家"}
        ]
      },
      "_dimComparison_d3": {
        "title": "9月运营效率",
        "format": "mom",
        "items": [
          {"name": "单吨生产成本(元/吨)", "prev": 5168, "curr": 4748, "unit": "元/吨"},
          {"name": "营业收入(万元)", "prev": 10880, "curr": 11115, "unit": "万元"},
          {"name": "到期回款率(%)", "prev": 88.0, "curr": 91.0, "unit": "%"},
          {"name": "资产负债率(%)", "prev": 49.0, "curr": 49.0, "unit": "%"}
        ]
      },
      "_dimComparison_d4": {
        "title": "9月技术创新力",
        "items": [
          {"name": "在研课题(项)", "value": 12, "unit": "项"},
          {"name": "缓蚀剂库添加剂导入(款)", "value": 68, "unit": "款"},
          {"name": "添加剂性能评估(款)", "value": 22, "unit": "款"},
          {"name": "浸没式冷却油测试项(项)", "value": 4, "unit": "项"},
          {"name": "技术服务项目(个)", "value": 20, "unit": "个"}
        ]
      },
      "_dimComparison_d5": {
        "title": "9月风险合规",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保处罚(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "ISO27001再认证(%)", "value": 100, "unit": "%"},
          {"name": "吉利ESG审核通过(%)", "value": 100, "unit": "%"},
          {"name": "零碳工厂", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "9月组织活力",
        "items": [
          {"name": "研发AI项目(个)", "value": 1, "unit": "个"},
          {"name": "新客户开发(家)", "value": 6, "unit": "家"},
          {"name": "数字化项目(个)", "value": 8, "unit": "个"},
          {"name": "海外意向客户对接(家)", "value": 9, "unit": "家"}
        ]
      }
    },
    "2026-10": {
      "dims": {
        "d1": 60,
        "d2": 68,
        "d3": 72,
        "d4": 82,
        "d5": 95,
        "d6": 80
      },
      "kpis": {
        "d1": [101, 58, 86, 90],
        "d2": [40000, 44000, 11000, 1500],
        "d3": [99, 100, 97, 89],
        "d4": [120, 100, 90, 100],
        "d5": [100, 100, 100, 98],
        "d6": [100, 110, 90, 100]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "10月核心KPI达成率",
        "period": "2026年10月",
        "items": [
          {"name": "营业收入(万元)", "budget": 11789, "target": 11789, "actual": 11859, "unit": "万元"},
          {"name": "产量(吨)", "budget": 23397, "target": 23397, "actual": 8799, "unit": "吨"},
          {"name": "净利润(万元)", "budget": 1184, "target": 1184, "actual": 692, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 24.3, "target": 24.3, "actual": 20.8, "unit": "%"},
          {"name": "经营性现金流(万元)", "budget": 1400, "target": 1400, "actual": 749, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 52, "target": 52, "actual": 50, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "10月经营效益",
        "format": "mom",
        "items": [
          {"name": "冷却液YTD(万元)", "prev": 38788, "curr": 40000, "unit": "万元"},
          {"name": "油品YTD(万元)", "prev": 43083, "curr": 44000, "unit": "万元"},
          {"name": "海外市场YTD(万元)", "prev": 10561, "curr": 11000, "unit": "万元"},
          {"name": "玻璃水YTD(万元)", "prev": 1447, "curr": 1500, "unit": "万元"},
          {"name": "新客户开发(家)", "prev": 6, "curr": 7, "unit": "家"}
        ]
      },
      "_dimComparison_d3": {
        "title": "10月运营效率",
        "format": "mom",
        "items": [
          {"name": "产能利用率(%)", "prev": 37, "curr": 37, "unit": "%"},
          {"name": "存货周转天数(天)", "prev": 50, "curr": 56, "unit": "天"},
          {"name": "产品质量合格率(%)", "prev": 98.5, "curr": 99.33, "unit": "%"},
          {"name": "订单交付及时率(%)", "prev": 85, "curr": 92, "unit": "%"},
          {"name": "应收账款周转天数(天)", "prev": 52, "curr": 49, "unit": "天"},
          {"name": "产销率", "prev": 1.0, "curr": 1.21, "unit": ""}
        ]
      },
      "_dimComparison_d4": {
        "title": "10月技术创新力",
        "items": [
          {"name": "四代低导冷却液验证(项)", "value": 4, "unit": "项"},
          {"name": "五代低导开发推进(项)", "value": 5, "unit": "项"},
          {"name": "新能源汽车配套项目(项)", "value": 8, "unit": "项"},
          {"name": "新产品配方开发(项)", "value": 6, "unit": "项"},
          {"name": "技术服务项目(个)", "value": 20, "unit": "个"}
        ]
      },
      "_dimComparison_d5": {
        "title": "10月风险合规",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保处罚(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "隐患整改率(%)", "value": 100, "unit": "%"},
          {"name": "劳动风险管控率(%)", "value": 100, "unit": "%"},
          {"name": "环保零违规(%)", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "10月组织活力",
        "items": [
          {"name": "人均产值(万元)", "prev": 24.24, "curr": 25.1, "unit": "万元"},
          {"name": "人均销售收入(万元)", "prev": 26, "curr": 28.1, "unit": "万元"},
          {"name": "关键岗位达成率(%)", "prev": 90, "curr": 70, "unit": "%"},
          {"name": "核心人才留存率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "培训完成率(%)", "prev": 100, "curr": 100, "unit": "%"}
        ]
      }
    },
    "2026-11": {
      "dims": {
        "d1": 52,
        "d2": 58,
        "d3": 74,
        "d4": 80,
        "d5": 82,
        "d6": 68
      },
      "kpis": {
        "d1": [85, 82.6, 57.9, 68],
        "d2": [88, 77, 44, 114],
        "d3": [53.9, 74.6, 88, 79],
        "d4": [104, 122, 100, 100],
        "d5": [100, 100, 70.5, 87.6],
        "d6": [92, 76, 63, 109]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "11月核心KPI达标率",
        "period": "2026年11月",
        "items": [
          {"name": "营业收入(万元)", "budget": 13678, "target": 13678, "actual": 11631, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 21.7, "target": 21.7, "actual": 17.95, "unit": "%"},
          {"name": "净利润(万元)", "budget": 1334, "target": 1334, "actual": 772, "unit": "万元"},
          {"name": "净利润率(%)", "budget": 9.8, "target": 9.8, "actual": 6.6, "unit": "%"},
          {"name": "ROE(%)", "budget": 2.0, "target": 2.0, "actual": 1.1, "unit": "%"},
          {"name": "产量(吨)", "budget": 23626, "target": 23626, "actual": 12738, "unit": "吨"},
          {"name": "销量(吨)", "budget": 26442, "target": 26442, "actual": 19738, "unit": "吨"},
          {"name": "经营性现金流(万元)", "budget": 1676, "target": 1676, "actual": -1194, "unit": "万元"}
        ]
      },
      "_dimComparison_d1": {
        "title": "11月核心KPI",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 11859, "curr": 11631, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 692, "curr": 772, "unit": "万元"},
          {"name": "毛利率(%)", "prev": 20.8, "curr": 17.95, "unit": "%"},
          {"name": "资产负债率(%)", "prev": 50, "curr": 48.5, "unit": "%"},
          {"name": "经营性现金流(万元)", "prev": 749, "curr": -1194, "unit": "万元"},
          {"name": "产量(吨)", "prev": 8799, "curr": 12738, "unit": "吨"}
        ]
      },
      "_dimComparison_d2": {
        "title": "11月经营效益",
        "items": [
          {"name": "营业收入(万元)", "value": 11631, "unit": "万元"},
          {"name": "毛利率(%)", "value": 17.95, "unit": "%"},
          {"name": "净利润率(%)", "value": 6.6, "unit": "%"},
          {"name": "边际贡献率(%)", "value": 15, "unit": "%"},
          {"name": "冷却液收入(万元)", "value": 5016, "unit": "万元"},
          {"name": "汽油机油收入(万元)", "value": 2097, "unit": "万元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "11月运营效率",
        "items": [
          {"name": "产量(吨)", "value": 12738, "unit": "吨"},
          {"name": "销量(吨)", "value": 19738, "unit": "吨"},
          {"name": "产能利用率(%)", "value": 53.9, "unit": "%"},
          {"name": "存货周转天数(天)", "value": 57, "unit": "天"},
          {"name": "应收账款周转天数(天)", "value": 54, "unit": "天"},
          {"name": "单吨生产成本(元/吨)", "value": 4266.28, "unit": "元/吨"}
        ]
      },
      "_dimComparison_d4": {
        "title": "11月技术创新力",
        "items": [
          {"name": "五代低导冷却液三方实验(项)", "value": 1, "unit": "项"},
          {"name": "新能源车产品开发(项)", "value": 3, "unit": "项"},
          {"name": "基础油新牌号试用(项)", "value": 1, "unit": "项"},
          {"name": "研发费用(万元)", "value": 145, "unit": "万元"},
          {"name": "研发费用率(%)", "value": 1.25, "unit": "%"}
        ]
      },
      "_dimComparison_d5": {
        "title": "11月风险合规",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保处罚(项)", "value": 0, "unit": "项"},
          {"name": "应收超期未回(万元)", "value": 2595, "unit": "万元"},
          {"name": "其中诉讼金额(万元)", "value": 1475, "unit": "万元"},
          {"name": "存货超6个月(万元)", "value": 2204, "unit": "万元"},
          {"name": "不良品金额(万元)", "value": 369.81, "unit": "万元"}
        ]
      },
      "_dimComparison_d6": {
        "title": "11月组织活力",
        "items": [
          {"name": "平均员工人数(人)", "value": 396, "unit": "人"},
          {"name": "人均销售收入(万元)", "value": 29.4, "unit": "万元"},
          {"name": "人均毛利额(万元)", "value": 5.3, "unit": "万元"},
          {"name": "人均净利润(万元)", "value": 1.9, "unit": "万元"},
          {"name": "人均产值(万元)", "value": 18.4, "unit": "万元"},
          {"name": "人工成本占销售比(%)", "value": 4.6, "unit": "%"}
        ]
      }
    }
  },

  "lvgu": {
    "2026-10": {
      "_isCurrent": true,
      "dims": {
        "d1": 10,
        "d2": 15,
        "d3": 40,
        "d4": 70,
        "d5": 95,
        "d6": 55
      },
      "kpis": {
        "d1": [
          10,
          0,
          10,
          50
        ],
        "d2": [
          20,
          30,
          15,
          10
        ],
        "d3": [
          12,
          73,
          120,
          51
        ],
        "d4": [
          80,
          70,
          75,
          60
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          44,
          45,
          100,
          100
        ]
      },
      "_kpiComparison": {
        "title": "10月核心KPI达成率",
        "period": "2026年10月",
        "items": [
          {
            "name": "营业收入(万元)",
            "budget": 1629,
            "target": 1629,
            "actual": 171,
            "unit": "万元"
          },
          {
            "name": "净利润(万元)",
            "budget": 118,
            "target": 118,
            "actual": -269,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "budget": 45,
            "target": 45,
            "actual": -10,
            "unit": "%"
          },
          {
            "name": "经营性现金流(万元)",
            "budget": 174,
            "target": 174,
            "actual": -413,
            "unit": "万元"
          },
          {
            "name": "资产负债率(%)",
            "budget": 81.5,
            "target": 81.5,
            "actual": 87.71,
            "unit": "%"
          },
          {
            "name": "产能利用率(%)",
            "budget": 25,
            "target": 25,
            "actual": 3,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "10月经营效益",
        "format": "mom",
        "items": [
          {
            "name": "营业收入(万元)",
            "prev": 1629,
            "curr": 171,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "prev": 45,
            "curr": -10,
            "unit": "%"
          },
          {
            "name": "净利润(万元)",
            "prev": 118,
            "curr": -269,
            "unit": "万元"
          },
          {
            "name": "ROE(%)",
            "prev": 4.9,
            "curr": -25.7,
            "unit": "%"
          },
          {
            "name": "资产负债率(%)",
            "prev": 81.5,
            "curr": 87.71,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "10月运营效率",
        "format": "mom",
        "items": [
          {
            "name": "产能利用率(%)",
            "prev": 25,
            "curr": 3,
            "unit": "%"
          },
          {
            "name": "吨人工(元)",
            "prev": 380,
            "curr": 520,
            "unit": "元"
          },
          {
            "name": "单位产品能耗",
            "prev": 15,
            "curr": 12.5,
            "unit": ""
          },
          {
            "name": "成品一次合格率(%)",
            "prev": 99.5,
            "curr": 99.8,
            "unit": "%"
          },
          {
            "name": "呆滞库存处理完成率(%)",
            "prev": 100,
            "curr": 51,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "10月技术创新力",
        "items": [
          {
            "name": "自有品牌新品开发(款)",
            "value": 3,
            "unit": "款"
          },
          {
            "name": "永辉消毒液量产推进(项)",
            "value": 2,
            "unit": "项"
          },
          {
            "name": "绿色环保配方研发(项)",
            "value": 4,
            "unit": "项"
          },
          {
            "name": "石化表活替代(项)",
            "value": 3,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "10月风险合规",
        "items": [
          {
            "name": "安全事故(起)",
            "value": 0,
            "unit": "起"
          },
          {
            "name": "环保处罚(项)",
            "value": 0,
            "unit": "项"
          },
          {
            "name": "诉讼案件(件)",
            "value": 0,
            "unit": "件"
          },
          {
            "name": "隐患整改率(%)",
            "value": 100,
            "unit": "%"
          },
          {
            "name": "劳动风险管控率(%)",
            "value": 100,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "10月组织活力",
        "items": [
          {
            "name": "人均产值(万元)",
            "prev": 11.7,
            "curr": 5.18,
            "unit": "万元"
          },
          {
            "name": "人工成本占销售比(%)",
            "prev": 7,
            "curr": 15.69,
            "unit": "%"
          },
          {
            "name": "员工流失率(%)",
            "prev": 5,
            "curr": 0,
            "unit": "%"
          },
          {
            "name": "培训计划完成率(%)",
            "prev": 100,
            "curr": 100,
            "unit": "%"
          },
          {
            "name": "AI工具使用率(%)",
            "prev": 100,
            "curr": 100,
            "unit": "%"
          }
        ]
      }
    },
    "2026-11": {
      "dims": {
        "d1": 20,
        "d2": 22,
        "d3": 52,
        "d4": 72,
        "d5": 88,
        "d6": 58
      },
      "kpis": {
        "d1": [32, -82, 15, 3],
        "d2": [32, -259, 27, 25],
        "d3": [48, 120, 67, 85.5],
        "d4": [100, 108, 341, 100],
        "d5": [100, 100, 100, 100],
        "d6": [60.5, 11.9, -158, 143.6]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "11月核心KPI达成率",
        "period": "2026年11月",
        "items": [
          {"name": "营业收入(万元)", "budget": 1122, "target": 1122, "actual": 356, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 60, "target": 60, "actual": -49, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 45, "target": 45, "actual": 7, "unit": "%"},
          {"name": "净利润率(%)", "budget": 5, "target": 5, "actual": -14, "unit": "%"},
          {"name": "ROE(%)", "budget": 3, "target": 3, "actual": -4, "unit": "%"},
          {"name": "产量(吨)", "budget": 1877, "target": 1877, "actual": 907, "unit": "吨"},
          {"name": "销量(吨)", "budget": 1877, "target": 1877, "actual": 946, "unit": "吨"},
          {"name": "经营性现金流(万元)", "budget": 116, "target": 116, "actual": 3, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 87.7, "target": 87.7, "actual": 87.7, "unit": "%"}
        ]
      },
      "_dimComparison_d1": {
        "title": "11月核心KPI",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 171, "curr": 356, "unit": "万元"},
          {"name": "净利润(万元)", "prev": -269, "curr": -49, "unit": "万元"},
          {"name": "毛利率(%)", "prev": -10, "curr": 7, "unit": "%"},
          {"name": "资产负债率(%)", "prev": 87.71, "curr": 87.7, "unit": "%"},
          {"name": "经营性现金流(万元)", "prev": -413, "curr": 3, "unit": "万元"},
          {"name": "产能利用率(%)", "prev": 3, "curr": 48, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "11月经营效益",
        "items": [
          {"name": "营业收入(万元)", "value": 356, "unit": "万元"},
          {"name": "毛利率(%)", "value": 7, "unit": "%"},
          {"name": "净利润率(%)", "value": -14, "unit": "%"},
          {"name": "边际贡献率(%)", "value": 3.8, "unit": "%"},
          {"name": "玻璃水收入(万元)", "value": 170, "unit": "万元"},
          {"name": "消杀日化收入(万元)", "value": 71, "unit": "万元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "11月运营效率",
        "items": [
          {"name": "产量(吨)", "value": 907, "unit": "吨"},
          {"name": "销量(吨)", "value": 946, "unit": "吨"},
          {"name": "产能利用率(%)", "value": 48, "unit": "%"},
          {"name": "单吨生产成本(元/吨)", "value": 4782, "unit": "元/吨"},
          {"name": "存货周转天数(天)", "value": 72, "unit": "天"},
          {"name": "采购降本率(%)", "value": 0.35, "unit": "%"}
        ]
      },
      "_dimComparison_d4": {
        "title": "11月技术创新",
        "items": [
          {"name": "新品上市/送检(款)", "value": 3, "unit": "款"},
          {"name": "达人直播场次(场)", "value": 5, "unit": "场"},
          {"name": "自有品牌新品首播(场)", "value": 3, "unit": "场"},
          {"name": "研发费用(万元)", "value": 9, "unit": "万元"},
          {"name": "研发费用率(%)", "value": 3, "unit": "%"}
        ]
      },
      "_dimComparison_d5": {
        "title": "11月风险合规",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保处罚(项)", "value": 0, "unit": "项"},
          {"name": "隐患排查(条)", "value": 673, "unit": "条"},
          {"name": "隐患整改率(%)", "value": 100, "unit": "%"},
          {"name": "环保三废合规率(%)", "value": 100, "unit": "%"},
          {"name": "信用期外应收(万元)", "value": 535, "unit": "万元"}
        ]
      },
      "_dimComparison_d6": {
        "title": "11月组织活力",
        "items": [
          {"name": "平均员工人数(人)", "value": 50, "unit": "人"},
          {"name": "人均销售收入(万元)", "value": 7.11, "unit": "万元"},
          {"name": "人均毛利额(万元)", "value": 0.48, "unit": "万元"},
          {"name": "人均净利润(万元)", "value": -0.98, "unit": "万元"},
          {"name": "人均产值(万元)", "value": 8.02, "unit": "万元"},
          {"name": "人工成本占销售比(%)", "value": 9.87, "unit": "%"}
        ]
      }
    }
  },
  "sjld": {
    "2026-03": {
      "dims": {
        "d1": 85,
        "d2": 1,
        "d3": 15,
        "d4": 56,
        "d5": 1,
        "d6": 32
      },
      "kpis": {
        "d1": [
          54,
          100,
          86,
          100
        ],
        "d2": [
          54,
          100,
          40,
          100
        ],
        "d3": [
          87,
          100,
          32,
          94
        ],
        "d4": [
          80,
          100,
          100,
          93
        ],
        "d5": [
          93,
          100,
          100,
          67
        ],
        "d6": [
          100,
          100,
          100,
          75
        ]
      },
      "_kpiComparison": {
        "title": "3月核心KPI达成率",
        "period": "2026年3月",
        "items": [
          {
            "name": "净利润达成率",
            "budget": 85,
            "target": 85,
            "actual": 85,
            "unit": "%"
          },
          {
            "name": "管理费用控制率",
            "budget": 85,
            "target": 85,
            "actual": 85,
            "unit": "%"
          },
          {
            "name": "主材降本达成率",
            "budget": 85,
            "target": 85,
            "actual": 85,
            "unit": "%"
          },
          {
            "name": "回款率",
            "budget": 85,
            "target": 85,
            "actual": 85,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d1": {
        "title": "3月核心KPI",
        "items": [
          {
            "name": "净利润达成率",
            "value": "85",
            "unit": "%"
          },
          {
            "name": "管理费用控制率",
            "value": "85",
            "unit": "%"
          },
          {
            "name": "主材降本达成率",
            "value": "85",
            "unit": "%"
          },
          {
            "name": "回款率",
            "value": "85",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "3月基建进度",
        "items": [
          {
            "name": "竣工验收进度",
            "value": "1",
            "unit": "%"
          },
          {
            "name": "正常化项目",
            "value": "1",
            "unit": "项"
          },
          {
            "name": "机电板块进度",
            "value": "1",
            "unit": "%"
          },
          {
            "name": "土建板块进度",
            "value": "1",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "3月运营准备",
        "items": [
          {
            "name": "元明粉出售",
            "value": "15",
            "unit": "万"
          },
          {
            "name": "正常化施工",
            "value": "15",
            "unit": "%"
          },
          {
            "name": "代工客户洽谈",
            "value": "15",
            "unit": "家"
          },
          {
            "name": "成本测算",
            "value": "15",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "3月客户开发与技术",
        "items": [
          {
            "name": "Ni93样品交付",
            "value": "56",
            "unit": "批"
          },
          {
            "name": "BTR客户推进",
            "value": "56",
            "unit": "家"
          },
          {
            "name": "GEM代工洽谈",
            "value": "56",
            "unit": "家"
          },
          {
            "name": "LGES客户开发",
            "value": "56",
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "3月竣工验收与合规",
        "items": [
          {
            "name": "竣工验收达成",
            "value": "1",
            "unit": "%"
          },
          {
            "name": "专项报告编制",
            "value": "1",
            "unit": "份"
          },
          {
            "name": "EHS合规整改",
            "value": "1",
            "unit": "项"
          },
          {
            "name": "三体系审核",
            "value": "1",
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "3月组织活力",
        "items": [
          {
            "name": "人员稳定性",
            "value": "32",
            "unit": "%"
          },
          {
            "name": "跨组织支援",
            "value": "32",
            "unit": "人次"
          },
          {
            "name": "数字化项目",
            "value": "32",
            "unit": "项"
          },
          {
            "name": "AI创新项目",
            "value": "32",
            "unit": "项"
          }
        ]
      }
    },
    "2026-04": {
      "dims": {
        "d1": 80,
        "d2": 14,
        "d3": 48,
        "d4": 56,
        "d5": 40,
        "d6": 55
      },
      "kpis": {
        "d1": [
          62,
          100,
          88,
          50
        ],
        "d2": [
          75,
          99,
          88,
          57
        ],
        "d3": [
          99,
          72,
          95,
          62
        ],
        "d4": [
          55,
          50,
          60,
          54
        ],
        "d5": [
          100,
          100,
          100,
          95
        ],
        "d6": [
          65,
          75,
          60,
          70
        ]
      },
      "_kpiComparison": {
        "title": "4月核心KPI达成率",
        "period": "2026年4月",
        "items": [
          {
            "name": "净利润达成率",
            "budget": 80,
            "target": 80,
            "actual": 80,
            "unit": "%"
          },
          {
            "name": "管理费用控制率",
            "budget": 80,
            "target": 80,
            "actual": 80,
            "unit": "%"
          },
          {
            "name": "主材降本达成率",
            "budget": 80,
            "target": 80,
            "actual": 80,
            "unit": "%"
          },
          {
            "name": "回款率",
            "budget": 80,
            "target": 80,
            "actual": 80,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d1": {
        "title": "4月核心KPI",
        "items": [
          {
            "name": "净利润达成率",
            "value": "80",
            "unit": "%"
          },
          {
            "name": "管理费用控制率",
            "value": "80",
            "unit": "%"
          },
          {
            "name": "主材降本达成率",
            "value": "80",
            "unit": "%"
          },
          {
            "name": "回款率",
            "value": "80",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "4月基建进度",
        "items": [
          {
            "name": "竣工验收进度",
            "value": "14",
            "unit": "%"
          },
          {
            "name": "正常化项目",
            "value": "14",
            "unit": "项"
          },
          {
            "name": "机电板块进度",
            "value": "14",
            "unit": "%"
          },
          {
            "name": "土建板块进度",
            "value": "14",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "4月运营准备",
        "items": [
          {
            "name": "元明粉出售",
            "value": "48",
            "unit": "万"
          },
          {
            "name": "正常化施工",
            "value": "48",
            "unit": "%"
          },
          {
            "name": "代工客户洽谈",
            "value": "48",
            "unit": "家"
          },
          {
            "name": "成本测算",
            "value": "48",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "4月客户开发与技术",
        "items": [
          {
            "name": "Ni93样品交付",
            "value": "56",
            "unit": "批"
          },
          {
            "name": "BTR客户推进",
            "value": "56",
            "unit": "家"
          },
          {
            "name": "GEM代工洽谈",
            "value": "56",
            "unit": "家"
          },
          {
            "name": "LGES客户开发",
            "value": "56",
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "4月竣工验收与合规",
        "items": [
          {
            "name": "竣工验收达成",
            "value": "40",
            "unit": "%"
          },
          {
            "name": "专项报告编制",
            "value": "40",
            "unit": "份"
          },
          {
            "name": "EHS合规整改",
            "value": "40",
            "unit": "项"
          },
          {
            "name": "三体系审核",
            "value": "40",
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "4月组织活力",
        "items": [
          {
            "name": "人员稳定性",
            "value": "55",
            "unit": "%"
          },
          {
            "name": "跨组织支援",
            "value": "55",
            "unit": "人次"
          },
          {
            "name": "数字化项目",
            "value": "55",
            "unit": "项"
          },
          {
            "name": "AI创新项目",
            "value": "55",
            "unit": "项"
          }
        ]
      }
    },
    "2026-05": {
      "dims": {
        "d1": 95,
        "d2": 46,
        "d3": 61,
        "d4": 70,
        "d5": 57,
        "d6": 48
      },
      "kpis": {
        "d1": [
          95,
          95,
          95,
          95
        ],
        "d2": [
          46,
          46,
          46,
          46
        ],
        "d3": [
          61,
          61,
          61,
          61
        ],
        "d4": [
          70,
          70,
          70,
          70
        ],
        "d5": [
          57,
          57,
          57,
          57
        ],
        "d6": [
          48,
          48,
          48,
          48
        ]
      },
      "_kpiComparison": {
        "title": "5月核心KPI达成率",
        "period": "2026年5月",
        "items": [
          {
            "name": "净利润达成率",
            "budget": 95,
            "target": 95,
            "actual": 95,
            "unit": "%"
          },
          {
            "name": "管理费用控制率",
            "budget": 95,
            "target": 95,
            "actual": 95,
            "unit": "%"
          },
          {
            "name": "主材降本达成率",
            "budget": 95,
            "target": 95,
            "actual": 95,
            "unit": "%"
          },
          {
            "name": "回款率",
            "budget": 95,
            "target": 95,
            "actual": 95,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d1": {
        "title": "5月核心KPI",
        "items": [
          {
            "name": "净利润达成率",
            "value": "95",
            "unit": "%"
          },
          {
            "name": "管理费用控制率",
            "value": "95",
            "unit": "%"
          },
          {
            "name": "主材降本达成率",
            "value": "95",
            "unit": "%"
          },
          {
            "name": "回款率",
            "value": "95",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "5月基建进度",
        "items": [
          {
            "name": "竣工验收进度",
            "value": "46",
            "unit": "%"
          },
          {
            "name": "正常化项目",
            "value": "46",
            "unit": "项"
          },
          {
            "name": "机电板块进度",
            "value": "46",
            "unit": "%"
          },
          {
            "name": "土建板块进度",
            "value": "46",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "5月运营准备",
        "items": [
          {
            "name": "元明粉出售",
            "value": "61",
            "unit": "万"
          },
          {
            "name": "正常化施工",
            "value": "61",
            "unit": "%"
          },
          {
            "name": "代工客户洽谈",
            "value": "61",
            "unit": "家"
          },
          {
            "name": "成本测算",
            "value": "61",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "5月客户开发与技术",
        "items": [
          {
            "name": "Ni93样品交付",
            "value": "70",
            "unit": "批"
          },
          {
            "name": "BTR客户推进",
            "value": "70",
            "unit": "家"
          },
          {
            "name": "GEM代工洽谈",
            "value": "70",
            "unit": "家"
          },
          {
            "name": "LGES客户开发",
            "value": "70",
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "5月竣工验收与合规",
        "items": [
          {
            "name": "竣工验收达成",
            "value": "57",
            "unit": "%"
          },
          {
            "name": "专项报告编制",
            "value": "57",
            "unit": "份"
          },
          {
            "name": "EHS合规整改",
            "value": "57",
            "unit": "项"
          },
          {
            "name": "三体系审核",
            "value": "57",
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "5月组织活力",
        "items": [
          {
            "name": "人员稳定性",
            "value": "48",
            "unit": "%"
          },
          {
            "name": "跨组织支援",
            "value": "48",
            "unit": "人次"
          },
          {
            "name": "数字化项目",
            "value": "48",
            "unit": "项"
          },
          {
            "name": "AI创新项目",
            "value": "48",
            "unit": "项"
          }
        ]
      },
      "_isCurrent": true
    },
    "2026-06": {
      "dims": {
        "d1": 58,
        "d2": 45,
        "d3": 52,
        "d4": 72,
        "d5": 55,
        "d6": 52
      },
      "kpis": {
        "d1": [
          89,
          76,
          60,
          100
        ],
        "d2": [
          70,
          50,
          45,
          10
        ],
        "d3": [
          65,
          50,
          50,
          55
        ],
        "d4": [
          85,
          80,
          50,
          30
        ],
        "d5": [
          70,
          50,
          95,
          30
        ],
        "d6": [
          55,
          55,
          65,
          40
        ]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "6月核心KPI达成率",
        "period": "2026年6月",
        "items": [
          {
            "name": "净利润(万元)",
            "budget": -518,
            "target": -518,
            "actual": -575,
            "unit": "万元"
          },
          {
            "name": "竣工验收进度(项)",
            "budget": 30,
            "target": 30,
            "actual": 21,
            "unit": "项"
          },
          {
            "name": "销售回款率(%)",
            "budget": 100,
            "target": 100,
            "actual": 100,
            "unit": "%"
          },
          {
            "name": "代加工业务(项)",
            "budget": 2,
            "target": 2,
            "actual": 1,
            "unit": "项"
          },
          {
            "name": "管理费用(万元)",
            "budget": 138,
            "target": 138,
            "actual": 182,
            "unit": "万元"
          },
          {
            "name": "正常化项目(项)",
            "budget": 2,
            "target": 2,
            "actual": 1,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "6月基建进度",
        "items": [
          {
            "name": "竣工验收进度(%)",
            "value": 70,
            "unit": "%"
          },
          {
            "name": "正常化项目(项)",
            "value": 1,
            "unit": "项"
          },
          {
            "name": "机电板块进度(%)",
            "value": 45,
            "unit": "%"
          },
          {
            "name": "土建板块进度(%)",
            "value": 10,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "6月运营准备",
        "items": [
          {
            "name": "前驱体发货(吨)",
            "value": 84,
            "unit": "吨"
          },
          {
            "name": "不良品出售毛利(万元)",
            "value": 278,
            "unit": "万元"
          },
          {
            "name": "代加工达成(项)",
            "value": 1,
            "unit": "项"
          },
          {
            "name": "采购降本洽谈(项)",
            "value": 2,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "6月客户开发与技术",
        "format": "mom",
        "items": [
          {
            "name": "Ni93样品交付(kg)",
            "prev": 10,
            "curr": 30,
            "unit": "kg"
          },
          {
            "name": "Ni95样品交付(kg)",
            "prev": 20,
            "curr": 50,
            "unit": "kg"
          },
          {
            "name": "BTR客户推进(阶段)",
            "prev": 2,
            "curr": 3,
            "unit": "阶段"
          },
          {
            "name": "代工洽谈(家)",
            "prev": 1,
            "curr": 1,
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "6月竣工验收与合规",
        "items": [
          {
            "name": "竣工验收达成率(%)",
            "value": 70,
            "unit": "%"
          },
          {
            "name": "专项报告编制(份)",
            "value": 4,
            "unit": "份"
          },
          {
            "name": "EHS隐患整改率(%)",
            "value": 95,
            "unit": "%"
          },
          {
            "name": "工贸定性进展",
            "value": 40,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "6月组织活力",
        "items": [
          {
            "name": "关键岗位到岗率(%)",
            "value": 80,
            "unit": "%"
          },
          {
            "name": "跨组织支援(人次)",
            "value": 5,
            "unit": "人次"
          },
          {
            "name": "SAP系统上线(%)",
            "value": 60,
            "unit": "%"
          },
          {
            "name": "AI创新项目(项)",
            "value": 0,
            "unit": "项"
          }
        ]
      }
    },
    "2026-07": {
      "dims": {
        "d1": 65,
        "d2": 46,
        "d3": 23,
        "d4": 28,
        "d5": 75,
        "d6": 45
      },
      "kpis": {
        "d1": [
          81,
          0,
          80,
          100
        ],
        "d2": [
          80,
          45,
          35,
          25
        ],
        "d3": [
          0,
          100,
          50,
          40
        ],
        "d4": [
          0,
          0,
          60,
          50
        ],
        "d5": [
          100,
          100,
          99,
          0
        ],
        "d6": [
          80,
          40,
          60,
          0
        ]
      },
      "_kpiComparison": {
        "title": "7月核心KPI达成率",
        "period": "2026年7月",
        "items": [
          {
            "name": "产量(T)",
            "budget": 267,
            "target": 267,
            "actual": 0,
            "unit": "T"
          },
          {
            "name": "营业收入(万元)",
            "budget": 2654,
            "target": 2654,
            "actual": 0,
            "unit": "万元"
          },
          {
            "name": "净利润(万元)",
            "budget": -628,
            "target": -628,
            "actual": -507,
            "unit": "万元"
          },
          {
            "name": "毛利率(%)",
            "budget": -6,
            "target": -6,
            "actual": -14,
            "unit": "%"
          },
          {
            "name": "资产负债率(%)",
            "budget": 91,
            "target": 91,
            "actual": 73,
            "unit": "%"
          },
          {
            "name": "主料降本率-镍(%)",
            "budget": 5,
            "target": 5,
            "actual": 4,
            "unit": "%"
          },
          {
            "name": "主料降本率-钴(%)",
            "budget": 5,
            "target": 5,
            "actual": 12.6,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d1": {
        "title": "7月核心KPI",
        "items": [
          {
            "name": "产量达成率(%)",
            "value": "0",
            "unit": "%"
          },
          {
            "name": "营收达成率(%)",
            "value": "0",
            "unit": "%"
          },
          {
            "name": "净利润达成率(%)",
            "value": "81",
            "unit": "%"
          },
          {
            "name": "资产负债率(%)",
            "value": "73",
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "7月基建进度",
        "items": [
          {
            "name": "竣工验收进度(%)",
            "value": 80,
            "unit": "%"
          },
          {
            "name": "正常化项目(项)",
            "value": 1,
            "unit": "项"
          },
          {
            "name": "机电板块进度(%)",
            "value": 45,
            "unit": "%"
          },
          {
            "name": "土建板块进度(%)",
            "value": 10,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "7月运营准备",
        "items": [
          {
            "name": "前驱体发货(吨)",
            "value": 0,
            "unit": "吨"
          },
          {
            "name": "有毒气体排放(起)",
            "value": 0,
            "unit": "起"
          },
          {
            "name": "代加工达成(项)",
            "value": 1,
            "unit": "项"
          },
          {
            "name": "采购降本洽谈(项)",
            "value": 2,
            "unit": "项"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "7月客户开发与技术",
        "format": "mom",
        "items": [
          {
            "name": "Ni93样品交付(kg)",
            "prev": 30,
            "curr": 0,
            "unit": "kg"
          },
          {
            "name": "Ni95样品交付(kg)",
            "prev": 50,
            "curr": 0,
            "unit": "kg"
          },
          {
            "name": "BTR客户推进(阶段)",
            "prev": 3,
            "curr": 3,
            "unit": "阶段"
          },
          {
            "name": "代工洽谈(家)",
            "prev": 1,
            "curr": 1,
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "7月竣工验收与合规",
        "items": [
          {
            "name": "安全事故(起)",
            "value": 0,
            "unit": "起"
          },
          {
            "name": "环保违规(项)",
            "value": 0,
            "unit": "项"
          },
          {
            "name": "隐患整改率(%)",
            "value": 99.2,
            "unit": "%"
          },
          {
            "name": "新增诉讼(起)",
            "value": 1,
            "unit": "起"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "7月组织活力",
        "items": [
          {
            "name": "关键岗位到岗率(%)",
            "value": 80,
            "unit": "%"
          },
          {
            "name": "跨组织支援(人次)",
            "value": 1,
            "unit": "人次"
          },
          {
            "name": "SAP系统上线(%)",
            "value": 60,
            "unit": "%"
          },
          {
            "name": "AI创新项目(项)",
            "value": 0,
            "unit": "项"
          }
        ]
      },
      "_isCurrent": true
    },
    "2026-08": {
      "dims": {
        "d1": 62,
        "d2": 75,
        "d3": 80,
        "d4": 70,
        "d5": 78,
        "d6": 70
      },
      "kpis": null
    }
  },
  "dhx": {
    "2026-03": {
      "dims": {
        "d1": 86,
        "d2": 78,
        "d3": 82,
        "d4": 80,
        "d5": 80,
        "d6": 78
      },
      "kpis": {
        "d1": [
          62,
          88,
          65,
          90
        ],
        "d2": [
          77,
          98,
          98,
          85
        ],
        "d3": [
          105,
          100,
          96,
          75
        ],
        "d4": [
          58,
          67,
          60,
          58
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          65,
          25,
          60,
          88
        ]
      }
    },
    "2026-04": {
      "dims": {
        "d1": 86,
        "d2": 71,
        "d3": 85,
        "d4": 75,
        "d5": 85,
        "d6": 77
      },
      "kpis": {
        "d1": [
          62,
          88,
          65,
          90
        ],
        "d2": [
          77,
          98,
          98,
          85
        ],
        "d3": [
          105,
          100,
          96,
          75
        ],
        "d4": [
          58,
          67,
          60,
          58
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          65,
          25,
          60,
          88
        ]
      }
    },
    "2026-05": {
      "dims": {
        "d1": 88,
        "d2": 78,
        "d3": 91,
        "d4": 80,
        "d5": 96,
        "d6": 78
      },
      "kpis": {
        "d1": [
          80,
          77,
          96,
          100
        ],
        "d2": [
          75,
          81,
          87,
          67
        ],
        "d3": [
          90,
          83,
          100,
          90
        ],
        "d4": [
          80,
          95,
          60,
          83
        ],
        "d5": [
          100,
          100,
          85,
          100
        ],
        "d6": [
          80,
          80,
          75,
          75
        ]
      }
    },
    "2026-06": {
      "dims": {
        "d1": 68,
        "d2": 72,
        "d3": 88,
        "d4": 85,
        "d5": 95,
        "d6": 82
      },
      "kpis": {
        "d1": [
          123,
          117,
          88,
          133
        ],
        "d2": [
          30491,
          22404,
          6471
        ],
        "d3": [
          80,
          98,
          90
        ],
        "d4": [
          3,
          0,
          12
        ],
        "d5": [
          100,
          100,
          100,
          0,
          100
        ],
        "d6": [
          1,
          9,
          6
        ]
      },
      "_isCurrent": true
    },
    "2026-07": {
      "dims": {
        "d1": 87,
        "d2": 85,
        "d3": 83,
        "d4": 85,
        "d5": 97,
        "d6": 88
      },
      "kpis": {
        "d1": [82, 81, 102, 83],
        "d2": [100, 72, 72, 100],
        "d3": [100, 100, 100, 83],
        "d4": [100, 100, 100, 90],
        "d5": [100, 100, 100, 91],
        "d6": [100, 90, 90, 85]
      },
      "_kpiComparison": {
        "title": "7月核心KPI达成率",
        "period": "2026年7月",
        "items": [
          {"name": "产量(吨)", "budget": 6057, "target": 6057, "actual": 5010, "unit": "吨"},
          {"name": "营业收入(万元)", "budget": 4211, "target": 4211, "actual": 3458, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 500, "target": 500, "actual": 403, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 20.3, "target": 20.3, "actual": 20.8, "unit": "%"},
          {"name": "1-7月累计营收(万元)", "budget": 0, "target": 0, "actual": 25556, "unit": "万元"}
        ]
      },
      "_dimComparison_d1": {
        "title": "7月核心KPI",
        "format": "mom",
        "items": [
          {"name": "产量(吨)", "prev": 0, "curr": 5010, "unit": "吨"},
          {"name": "营业收入(万元)", "prev": 0, "curr": 3458, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 0, "curr": 403, "unit": "万元"},
          {"name": "毛利率(%)", "prev": 0, "curr": 20.8, "unit": "%"},
          {"name": "1-7月累计营收(万元)", "prev": 0, "curr": 25556, "unit": "万元"},
          {"name": "1-7月营收同比(%)", "prev": 0, "curr": 15.47, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "7月经营效益",
        "format": "snapshot",
        "items": [
          {"name": "计划达成率(%)", "value": 99.85, "unit": "%"},
          {"name": "OEE", "value": 72.64, "unit": ""},
          {"name": "单吨制费(元)", "value": 212, "unit": "元"},
          {"name": "首检合格率(%)", "value": 99.67, "unit": "%"},
          {"name": "能源MCU定额(m³/t)", "value": 2.26, "unit": "m³/t"}
        ]
      },
      "_dimComparison_d3": {
        "title": "7月运营效率",
        "format": "snapshot",
        "items": [
          {"name": "周转天数(天)", "value": 41, "unit": "天"},
          {"name": "物流费用率(%)", "value": 4.5, "unit": "%"},
          {"name": "物料齐套率(%)", "value": 99.08, "unit": "%"},
          {"name": "超期库存(万元)", "value": 91.6, "unit": "万元"},
          {"name": "SKU精简(个)", "value": 158, "unit": "个"}
        ]
      },
      "_dimComparison_d4": {
        "title": "7月技术创新",
        "format": "snapshot",
        "items": [
          {"name": "客户审核(家)", "value": 5, "unit": "家"},
          {"name": "Lims系统上线", "value": 100, "unit": "%"},
          {"name": "CNAS整改关闭", "value": 100, "unit": "%"},
          {"name": "AI制动液智能体", "value": 100, "unit": "%"},
          {"name": "公众号发布(篇)", "value": 11, "unit": "篇"}
        ]
      },
      "_dimComparison_d5": {
        "title": "7月风险合规",
        "format": "snapshot",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保违规(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "隐患整改率(%)", "value": 91, "unit": "%"},
          {"name": "零碳工厂", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "7月组织活力",
        "format": "snapshot",
        "items": [
          {"name": "AI工作小组成立", "value": 100, "unit": "%"},
          {"name": "印尼建厂(投委会)", "value": 100, "unit": "%"},
          {"name": "AGV项目调试", "value": 80, "unit": "%"},
          {"name": "26届管培生入职", "value": 100, "unit": "%"},
          {"name": "省级智能工厂认定", "value": 100, "unit": "%"}
        ]
      }
    },
    "2026-08": {
      "dims": {
        "d1": 72,
        "d2": 83,
        "d3": 85,
        "d4": 90,
        "d5": 96,
        "d6": 88
      },
      "kpis": {
        "d1": [71, 100, 70, 98],
        "d2": [100, 95, 98, 85],
        "d3": [94, 92, 98, 100],
        "d4": [100, 100, 90, 85],
        "d5": [100, 100, 100, 100],
        "d6": [85, 100, 90, 90]
      },
      "_kpiComparison": {
        "title": "8月核心KPI达成率",
        "period": "2026年8月",
        "items": [
          {"name": "营业收入(万元)", "budget": 3956, "target": 3956, "actual": 2807, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 23, "target": 23, "actual": 23, "unit": "%"},
          {"name": "净利润(万元)", "budget": 458, "target": 458, "actual": 320, "unit": "万元"},
          {"name": "净利润率(%)", "budget": 11.6, "target": 11.6, "actual": 11.4, "unit": "%"},
          {"name": "现金流(万元)", "budget": 661, "target": 661, "actual": -56, "unit": "万元"},
          {"name": "1-8月累计营收(万元)", "budget": 0, "target": 0, "actual": 28326, "unit": "万元"}
        ]
      },
      "_dimComparison_d1": {
        "title": "8月核心KPI",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 0, "curr": 2807, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 0, "curr": 320, "unit": "万元"},
          {"name": "毛利率(%)", "prev": 0, "curr": 23.0, "unit": "%"},
          {"name": "净利润率(%)", "prev": 0, "curr": 11.4, "unit": "%"},
          {"name": "1-8月累计营收(万元)", "prev": 0, "curr": 28326, "unit": "万元"},
          {"name": "1-8月营收同比(%)", "prev": 0, "curr": 12, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "8月经营效益",
        "format": "snapshot",
        "items": [
          {"name": "毛利率(%)", "value": 23.0, "unit": "%"},
          {"name": "单吨制费(元)", "value": 280, "unit": "元"},
          {"name": "净利润率(%)", "value": 11.4, "unit": "%"},
          {"name": "营收同比(%)", "value": -12, "unit": "%"},
          {"name": "节能降耗(元/吨)", "value": 25.22, "unit": "元/吨"}
        ]
      },
      "_dimComparison_d3": {
        "title": "8月运营效率",
        "format": "snapshot",
        "items": [
          {"name": "周转天数(天)", "value": 37, "unit": "天"},
          {"name": "物流费用率(%)", "value": 4.6, "unit": "%"},
          {"name": "超期库存(万元)", "value": 86, "unit": "万元"},
          {"name": "客户质量投诉(次)", "value": 0, "unit": "次"},
          {"name": "AGV增购批准(台)", "value": 8, "unit": "台"}
        ]
      },
      "_dimComparison_d4": {
        "title": "8月技术创新",
        "format": "snapshot",
        "items": [
          {"name": "华为去离子冷却液中试", "value": 100, "unit": "%"},
          {"name": "TEEC-ITS高潜热验收", "value": 100, "unit": "%"},
          {"name": "数据中心冷却液测试", "value": 90, "unit": "%"},
          {"name": "SGS共建联合实验室", "value": 85, "unit": "%"},
          {"name": "研发降本(万元)", "value": 372, "unit": "万元"}
        ]
      },
      "_dimComparison_d5": {
        "title": "8月风险合规",
        "format": "snapshot",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保违规(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "零碳工厂认定", "value": 100, "unit": "%"},
          {"name": "体系审核通过", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "8月组织活力",
        "format": "snapshot",
        "items": [
          {"name": "液冷销售团队搭建", "value": 85, "unit": "%"},
          {"name": "印尼ODI备案", "value": 100, "unit": "%"},
          {"name": "华为转训", "value": 90, "unit": "%"},
          {"name": "龙小迪智能体二期", "value": 90, "unit": "%"},
          {"name": "省级智能工厂/高企复审", "value": 100, "unit": "%"}
        ]
      }
    },
    "2026-09": {
      "dims": {
        "d1": 68,
        "d2": 70,
        "d3": 82,
        "d4": 90,
        "d5": 100,
        "d6": 100
      },
      "kpis": {
        "d1": [93, 55, 116, 59],
        "d2": [70, 65, 70, 70],
        "d3": [82, 82, 82, 82],
        "d4": [90, 90, 90, 90],
        "d5": [100, 100, 100, 100],
        "d6": [100, 100, 100, 100]
      },
      "_kpiComparison": {
        "title": "9月核心KPI达成率",
        "period": "2026年9月",
        "items": [
          {"name": "营业收入(未税)(万元)", "budget": 3851, "target": 3851, "actual": 3600, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 390, "target": 390, "actual": 216, "unit": "万元"},
          {"name": "经营现金流(万元)", "budget": 562, "target": 562, "actual": 650, "unit": "万元"},
          {"name": "净利润率(%)", "budget": 10.1, "target": 10.1, "actual": 6, "unit": "%"},
          {"name": "1-9月累计营收(万元)", "budget": 0, "target": 0, "actual": 36066, "unit": "万元"},
          {"name": "1-9月营收同比(%)", "budget": 0, "target": 11.2, "actual": 11.2, "unit": "%"}
        ]
      },
      "_dimComparison_d1": {
        "title": "9月核心KPI",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 2807, "curr": 3600, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 320, "curr": 216, "unit": "万元"},
          {"name": "经营现金流(万元)", "prev": -56, "curr": 650, "unit": "万元"},
          {"name": "净利润率(%)", "prev": 11.4, "curr": 6, "unit": "%"},
          {"name": "1-9月累计营收(万元)", "prev": 28326, "curr": 36066, "unit": "万元"},
          {"name": "1-9月营收同比(%)", "prev": 12, "curr": 11.2, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "9月经营效益",
        "format": "snapshot",
        "items": [
          {"name": "毛利率(%)", "value": 23, "unit": "%"},
          {"name": "单吨制费(元)", "value": 12833, "unit": "元"},
          {"name": "净利润率(%)", "value": 6, "unit": "%"},
          {"name": "营收同比(%)", "value": 11.2, "unit": "%"},
          {"name": "320酯降本(元/吨)", "value": 440, "unit": "元"}
        ]
      },
      "_dimComparison_d3": {
        "title": "9月运营效率",
        "format": "snapshot",
        "items": [
          {"name": "周转天数(天)", "value": 37, "unit": "天"},
          {"name": "物流费用率(%)", "value": 0.14, "unit": "%"},
          {"name": "超期库存(万元)", "value": 86, "unit": "万元"},
          {"name": "501酯累计降本(万元)", "value": 108, "unit": "万元"},
          {"name": "三废治理年节约(万元)", "value": 23, "unit": "万元"}
        ]
      },
      "_dimComparison_d4": {
        "title": "9月技术创新",
        "format": "snapshot",
        "items": [
          {"name": "华为去离子冷却液中试", "value": 70, "unit": "%"},
          {"name": "广汽领程MC500验证", "value": 60, "unit": "%"},
          {"name": "寒武纪数据中心冷却液", "value": 75, "unit": "%"},
          {"name": "中航光电冷却液", "value": 80, "unit": "%"},
          {"name": "浸没式冷却液SGS测试", "value": 65, "unit": "%"}
        ]
      },
      "_dimComparison_d5": {
        "title": "9月风险合规",
        "format": "snapshot",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保违规(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "隐患整改率(%)", "value": 93.67, "unit": "%"},
          {"name": "三废排放合规率(%)", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "9月组织活力",
        "format": "snapshot",
        "items": [
          {"name": "液冷销售团队搭建", "value": 95, "unit": "%"},
          {"name": "印尼ODI备案", "value": 85, "unit": "%"},
          {"name": "新加坡公司注册", "value": 100, "unit": "%"},
          {"name": "苏州美名品申报", "value": 100, "unit": "%"},
          {"name": "AI案例分享会", "value": 3, "unit": "次"}
        ]
      }
    },
    "2026-10": {
      "dims": {
        "d1": 65,
        "d2": 72,
        "d3": 85,
        "d4": 92,
        "d5": 98,
        "d6": 95
      },
      "kpis": {
        "d1": [91, 68, 37, 75],
        "d2": [72, 72, 72, 72],
        "d3": [85, 85, 85, 85],
        "d4": [92, 92, 92, 92],
        "d5": [98, 98, 98, 98],
        "d6": [95, 95, 95, 95]
      },
      "_kpiComparison": {
        "title": "10月核心KPI达成率",
        "period": "2026年10月",
        "items": [
          {"name": "营业收入(万元)", "budget": 4535, "target": 4535, "actual": 4118, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 488, "target": 488, "actual": 334, "unit": "万元"},
          {"name": "经营现金流(万元)", "budget": 703, "target": 703, "actual": 260, "unit": "万元"},
          {"name": "净利润率(%)", "budget": 10.8, "target": 10.8, "actual": 8.1, "unit": "%"},
          {"name": "1-10月累计营收(万元)", "budget": 0, "target": 0, "actual": 40184, "unit": "万元"}
        ]
      },
      "_dimComparison_d1": {
        "title": "10月核心KPI",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 3600, "curr": 4118, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 216, "curr": 334, "unit": "万元"},
          {"name": "经营现金流(万元)", "prev": 650, "curr": 260, "unit": "万元"},
          {"name": "净利润率(%)", "prev": 6, "curr": 8.1, "unit": "%"},
          {"name": "1-10月累计营收(万元)", "prev": 36066, "curr": 40184, "unit": "万元"}
        ]
      },
      "_dimComparison_d2": {
        "title": "10月经营效益",
        "format": "snapshot",
        "items": [
          {"name": "毛利率(%)", "value": 20.4, "unit": "%"},
          {"name": "净利润率(%)", "value": 8.1, "unit": "%"},
          {"name": "营收同比(%)", "value": 11.2, "unit": "%"},
          {"name": "资产负债率(%)", "value": 22, "unit": "%"},
          {"name": "ROE(%)", "value": 0.7, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "10月运营效率",
        "format": "snapshot",
        "items": [
          {"name": "存货周转天数(天)", "value": 37, "unit": "天"},
          {"name": "首检中控合格率(%)", "value": 96, "unit": "%"},
          {"name": "设备综合效率OEE(%)", "value": 73, "unit": "%"},
          {"name": "应收账款周转天数(天)", "value": 73, "unit": "天"},
          {"name": "应付账款周转天数(天)", "value": 60, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "10月技术创新",
        "format": "snapshot",
        "items": [
          {"name": "华为去离子冷却液产业化(%)", "value": 75, "unit": "%"},
          {"name": "寒武纪数据中心冷却液(%)", "value": 80, "unit": "%"},
          {"name": "阻燃型低电导率冷却液(%)", "value": 85, "unit": "%"},
          {"name": "浸没式冷却液(%)", "value": 100, "unit": "%"},
          {"name": "高导热纳米流体(%)", "value": 85, "unit": "%"}
        ]
      },
      "_dimComparison_d5": {
        "title": "10月风险合规",
        "format": "snapshot",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保违规(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "隐患整改率(%)", "value": 91, "unit": "%"},
          {"name": "三废排放合规率(%)", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "10月组织活力",
        "format": "snapshot",
        "items": [
          {"name": "印尼建厂推进(%)", "value": 85, "unit": "%"},
          {"name": "新加坡公司注册(%)", "value": 100, "unit": "%"},
          {"name": "江苏精品申报(%)", "value": 100, "unit": "%"},
          {"name": "液冷销售团队(%)", "value": 95, "unit": "%"},
          {"name": "AI应用项目(%)", "value": 80, "unit": "%"}
        ]
      }
    },
    "2026-11": {
      "dims": {
        "d1": 63,
        "d2": 70,
        "d3": 82,
        "d4": 90,
        "d5": 95,
        "d6": 92
      },
      "kpis": {
        "d1": [107, 56, 62, 53],
        "d2": [70, 70, 70, 70],
        "d3": [82, 82, 82, 82],
        "d4": [90, 90, 90, 90],
        "d5": [95, 95, 95, 95],
        "d6": [92, 92, 92, 92]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "11月核心KPI达成率",
        "period": "2026年11月",
        "items": [
          {"name": "营业收入(万元)", "budget": 4721, "target": 4721, "actual": 5043, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 535, "target": 535, "actual": 301, "unit": "万元"},
          {"name": "经营现金流(万元)", "budget": 771, "target": 771, "actual": -482, "unit": "万元"},
          {"name": "净利润率(%)", "budget": 11.3, "target": 11.3, "actual": 6.0, "unit": "%"},
          {"name": "1-11月累计营收(万元)", "budget": 0, "target": 0, "actual": 41786, "unit": "万元"}
        ]
      },
      "_dimComparison_d1": {
        "title": "11月核心KPI环比",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 4016, "curr": 5043, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 334, "curr": 301, "unit": "万元"},
          {"name": "经营现金流(万元)", "prev": 260, "curr": -482, "unit": "万元"},
          {"name": "净利润率(%)", "prev": 8.1, "curr": 6.0, "unit": "%"},
          {"name": "1-11月累计营收(万元)", "prev": 40184, "curr": 41786, "unit": "万元"}
        ]
      },
      "_dimComparison_d2": {
        "title": "11月经营效益",
        "format": "snapshot",
        "items": [
          {"name": "毛利率(%)", "value": 19.2, "unit": "%"},
          {"name": "净利润率(%)", "value": 6.0, "unit": "%"},
          {"name": "营收同比(%)", "value": 29, "unit": "%"},
          {"name": "资产负债率(%)", "value": 24.1, "unit": "%"},
          {"name": "ROE(%)", "value": 0.63, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "11月运营效率",
        "format": "snapshot",
        "items": [
          {"name": "存货周转天数(天)", "value": 27, "unit": "天"},
          {"name": "预付天数(天)", "value": 2, "unit": "天"},
          {"name": "预收天数(天)", "value": 2, "unit": "天"},
          {"name": "应收账款周转天数(天)", "value": 81, "unit": "天"},
          {"name": "应付账款周转天数(天)", "value": 52, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "11月技术创新与产品导入",
        "format": "snapshot",
        "items": [
          {"name": "华为去离子冷却液产业化(%)", "value": 90, "unit": "%"},
          {"name": "寒武纪数据中心冷却液(%)", "value": 85, "unit": "%"},
          {"name": "阻燃型低电导率冷却液(%)", "value": 90, "unit": "%"},
          {"name": "浸没式冷却液(%)", "value": 100, "unit": "%"},
          {"name": "MC500低电导率导入(%)", "value": 90, "unit": "%"}
        ]
      },
      "_dimComparison_d5": {
        "title": "11月风险合规",
        "format": "snapshot",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保违规(项)", "value": 0, "unit": "项"},
          {"name": "诉讼案件(件)", "value": 0, "unit": "件"},
          {"name": "信用期内应收占比(%)", "value": 96.9, "unit": "%"},
          {"name": "三废排放合规率(%)", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "11月组织活力",
        "format": "snapshot",
        "items": [
          {"name": "印尼建厂推进(%)", "value": 90, "unit": "%"},
          {"name": "印尼公司注册(%)", "value": 95, "unit": "%"},
          {"name": "江苏精品申报(%)", "value": 100, "unit": "%"},
          {"name": "液冷销售团队(%)", "value": 98, "unit": "%"},
          {"name": "AI应用项目(%)", "value": 95, "unit": "%"}
        ]
      }
    }
  },
  "lpsd": {
    "2026-04": {
      "dims": {
        "d1": 97,
        "d2": 79,
        "d3": 90,
        "d4": 85,
        "d5": 80,
        "d6": 75
      },
      "kpis": {
        "d1": [
          63,
          90,
          100,
          96
        ],
        "d2": [
          63,
          63,
          63,
          63,
          63,
          63,
          63,
          61
        ],
        "d3": [
          77,
          100,
          96,
          0
        ],
        "d4": [
          100,
          100,
          100,
          100
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          100,
          87,
          87,
          0
        ]
      }
    },
    "2026-05": {
      "dims": {
        "d1": 58,
        "d2": 88,
        "d3": 75,
        "d4": 85,
        "d5": 85,
        "d6": 75
      },
      "kpis": {
        "d1": [
          63,
          90,
          100,
          96
        ],
        "d2": [
          63,
          63,
          63,
          63,
          63,
          63,
          63,
          61
        ],
        "d3": [
          77,
          100,
          96,
          0
        ],
        "d4": [
          100,
          100,
          100,
          100
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          100,
          87,
          87,
          0
        ]
      },
      "_isCurrent": true
    },
    "2026-06": {
      "dims": {
        "d1": 68,
        "d2": 70,
        "d3": 78,
        "d4": 82,
        "d5": 68,
        "d6": 75
      },
      "kpis": null
    },
    "2026-07": {
      "dims": {
        "d1": 88,
        "d2": 61,
        "d3": 81,
        "d4": 95,
        "d5": 100,
        "d6": 91
      },
      "kpis": null
    },
    "2026-08": {
      "dims": {
        "d1": 70,
        "d2": 78,
        "d3": 82,
        "d4": 92,
        "d5": 95,
        "d6": 88
      },
      "kpis": {
        "d1": [58, 75, 129, 102],
        "d2": [58, 85, 70, 80],
        "d3": [95, 100, 88, 102],
        "d4": [95, 85, 90, 88],
        "d5": [90, 100, 100, 95],
        "d6": [90, 85, 75, 85]
      },
      "_isCurrent": true,
      "source": "龙蟠时代8月总结暨9月计划报告V3",
      "_kpiComparison": {
        "title": "2026年8月核心考核指标达成情况",
        "period": "2026年8月",
        "items": [
          {"name": "产量(T)", "budget": 6266, "target": 6266, "actual": 3042, "unit": "吨"},
          {"name": "单吨生产成本(元/吨)", "budget": 31749, "target": 31749, "actual": 34645, "unit": "元/吨"},
          {"name": "营业收入(万元)", "budget": 55455, "target": 55455, "actual": 32140, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 9.30, "target": 9.30, "actual": 12.03, "unit": "%"},
          {"name": "净利润(万元)", "budget": 3179, "target": 3179, "actual": 2400, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 64, "target": 64, "actual": 62.1, "unit": "%"}
        ]
      },
      "_dimComparison_d1": {
        "title": "8月核心考核",
        "items": [
          {"name": "产量达成率(%)", "value": 48.5, "unit": "%"},
          {"name": "营收达成率(%)", "value": 58, "unit": "%"},
          {"name": "净利达成率(%)", "value": 75.5, "unit": "%"},
          {"name": "毛利率(%)", "value": 12.03, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "8月经营效益",
        "items": [
          {"name": "单位全成本(万元/吨)", "budget": 10.93, "target": 10.93, "actual": 11.23, "unit": "万元/吨"},
          {"name": "冶炼加工成本(万元/吨)", "budget": 3.25, "target": 3.25, "actual": 3.46, "unit": "万元/吨"},
          {"name": "单吨物流费用(元/吨)", "budget": 190, "target": 190, "actual": 175.4, "unit": "元/吨"},
          {"name": "存货周转天数(天)", "budget": 15, "target": 15, "actual": 14.66, "unit": "天"},
          {"name": "采购降本(万元)", "value": 102.73, "unit": "万元"},
          {"name": "收率(%)", "value": 78.47, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "8月运营效率",
        "items": [
          {"name": "产出(吨)", "budget": 3200, "target": 3200, "actual": 3042, "unit": "吨"},
          {"name": "出货(吨)", "budget": 2862, "target": 2862, "actual": 2862, "unit": "吨"},
          {"name": "焙烧转化率(%)", "value": 88.91, "unit": "%"},
          {"name": "浸出率(%)", "value": 97.81, "unit": "%"},
          {"name": "收率(%)", "value": 78.47, "unit": "%"}
        ]
      },
      "_dimComparison_d4": {
        "title": "8月技术创新",
        "items": [
          {"name": "硫化锂纯度(%)", "value": 99.9, "unit": "%"},
          {"name": "已授权专利(件)", "value": 31, "unit": "件"},
          {"name": "8月提交发明专利(篇)", "value": 3, "unit": "篇"},
          {"name": "研发样品处理(批次)", "value": 43, "unit": "批次"}
        ]
      },
      "_dimComparison_d5": {
        "title": "8月风险合规",
        "items": [
          {"name": "安全事故(起)", "value": 0, "unit": "起"},
          {"name": "环保处罚(项)", "value": 0, "unit": "项"},
          {"name": "隐患整改率(%)", "value": 95.28, "unit": "%"},
          {"name": "磁异合格率(%)", "value": 100, "unit": "%"},
          {"name": "成品一次性合格率(%)", "value": 100, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "8月组织活力",
        "items": [
          {"name": "节能月排名", "value": 4, "unit": "名"},
          {"name": "储能净收益(万元)", "value": 7.7, "unit": "万元"},
          {"name": "技改项目(个)", "value": 10, "unit": "个"},
          {"name": "AI项目(个)", "value": 9, "unit": "个"},
          {"name": "专利受理(件)", "value": 22, "unit": "件"}
        ]
      }
    },
    "2026-09": {
      "dims": {
        "d1": 67,
        "d2": 58,
        "d3": 78,
        "d4": 88,
        "d5": 98,
        "d6": 88
      },
      "kpis": {
        "d1": [83, 100, 100, 75],
        "d2": [89, 54, 31, 76],
        "d3": [83, 100, 94, 66],
        "d4": [100, 114, 109, 100],
        "d5": [100, 100, 100, 100],
        "d6": [108, 100, 108, 114]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "9月核心KPI达成率",
        "period": "2026年9月",
        "items": [
          {"name": "产量(吨)", "budget": 3005.5, "target": 3005.5, "actual": 2495.31, "unit": "吨"},
          {"name": "发货量(吨)", "budget": 2541.81, "target": 2541.81, "actual": 2541.81, "unit": "吨"},
          {"name": "一次合格率(%)", "budget": 99.0, "target": 99.0, "actual": 100.0, "unit": "%"},
          {"name": "单吨成本(元/吨)", "budget": 23661, "target": 23661, "actual": 31402, "unit": "元/吨"}
        ]
      },
      "_dimComparison_d2": {
        "title": "9月经营效益",
        "format": "mom",
        "items": [
          {"name": "出货量(吨)", "prev": 2862, "curr": 2541.81, "unit": "吨"},
          {"name": "营业收入(万元)", "prev": 32185, "curr": 17383, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 2415, "curr": 743, "unit": "万元"},
          {"name": "库存周转天数(天)", "prev": 17.0, "curr": 19.62, "unit": "天"}
        ]
      },
      "_dimComparison_d3": {
        "title": "9月运营效率",
        "format": "mom",
        "items": [
          {"name": "产出达成率(%)", "prev": 95.1, "curr": 83.0, "unit": "%"},
          {"name": "一次合格率(%)", "prev": 100.0, "curr": 100.0, "unit": "%"},
          {"name": "单吨生产成本(元/吨)", "prev": 33425, "curr": 31402, "unit": "元/吨"},
          {"name": "单吨物流费用(元/吨)", "prev": 85.0, "curr": 79.8, "unit": "元/吨"}
        ]
      },
      "_dimComparison_d4": {
        "title": "9月技术创新力",
        "format": "mom",
        "items": [
          {"name": "当月专利提交(件)", "prev": 7, "curr": 7, "unit": "件"},
          {"name": "研发项目(项)", "prev": 7, "curr": 8, "unit": "项"},
          {"name": "在研课题(项)", "prev": 11, "curr": 12, "unit": "项"},
          {"name": "技改项目(项)", "prev": 3, "curr": 4, "unit": "项"}
        ]
      },
      "_dimComparison_d5": {
        "title": "9月风险合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "废气小时超标(条)", "prev": 0, "curr": 0, "unit": "条"},
          {"name": "磁颗合格率(%)", "prev": 100, "curr": 100, "unit": "%"},
          {"name": "客户投诉(次)", "prev": 0, "curr": 0, "unit": "次"}
        ]
      },
      "_dimComparison_d6": {
        "title": "9月组织活力",
        "format": "mom",
        "items": [
          {"name": "AI应用案例(个)", "prev": 65, "curr": 70, "unit": "个"},
          {"name": "数字化项目(项)", "prev": 3, "curr": 3, "unit": "项"},
          {"name": "专项培训(周)", "prev": 13, "curr": 14, "unit": "周"},
          {"name": "新客户开发(家)", "prev": 7, "curr": 8, "unit": "家"}
        ]
      }
    },
    "2026-10": {
      "dims": {
        "d1": 15,
        "d2": 18,
        "d3": 45,
        "d4": 82,
        "d5": 88,
        "d6": 55
      },
      "kpis": {
        "d1": [29, 0, 0, 30],
        "d2": [30, 50, 55, 60],
        "d3": [47, 100, 100, 100],
        "d4": [100, 100, 100, 100],
        "d5": [100, 100, 98, 60],
        "d6": [100, 60, 80, 100]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "10月核心KPI达成率",
        "period": "2026年10月",
        "items": [
          {"name": "营业收入(万元)", "budget": 55455, "target": 55455, "actual": 16072, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 3559, "target": 3559, "actual": -4824, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 9.3, "target": 9.3, "actual": -20.48, "unit": "%"},
          {"name": "产能利用率(%)", "budget": 100, "target": 100, "actual": 47.05, "unit": "%"},
          {"name": "碳酸锂产量(吨)", "budget": 2850, "target": 2850, "actual": 1564, "unit": "吨"},
          {"name": "经营性现金流(万元)", "budget": 2574, "target": 2574, "actual": 2613, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 61.7, "target": 61.7, "actual": 64.81, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "10月经营效益",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 17383, "curr": 16072, "unit": "万元"},
          {"name": "净利润(万元)", "prev": 743, "curr": -4824, "unit": "万元"},
          {"name": "碳酸锂产量(吨)", "prev": 2495.31, "curr": 1564, "unit": "吨"},
          {"name": "经营性现金流(万元)", "prev": 2435, "curr": 2613, "unit": "万元"},
          {"name": "资产负债率(%)", "prev": 62.5, "curr": 64.81, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "10月运营效率",
        "format": "mom",
        "items": [
          {"name": "产能利用率(%)", "prev": 83.0, "curr": 47.05, "unit": "%"},
          {"name": "收率(%)", "prev": 78.5, "curr": 80.02, "unit": "%"},
          {"name": "转化率(%)", "prev": 89.2, "curr": 88.15, "unit": "%"},
          {"name": "一次合格率(%)", "prev": 100, "curr": 99.36, "unit": "%"},
          {"name": "磁颗(颗/kg)", "prev": 28.5, "curr": 34.93, "unit": "颗/kg"},
          {"name": "产销率(%)", "prev": 102, "curr": 110.4, "unit": "%"},
          {"name": "存货周转天数(天)", "prev": 19.62, "curr": 13.27, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "10月技术创新",
        "format": "mom",
        "items": [
          {"name": "专利提交(件)", "prev": 7, "curr": 7, "unit": "件"},
          {"name": "研发项目(项)", "prev": 8, "curr": 8, "unit": "项"},
          {"name": "在研课题(项)", "prev": 12, "curr": 12, "unit": "项"},
          {"name": "技改项目(项)", "prev": 4, "curr": 5, "unit": "项"}
        ]
      },
      "_dimComparison_d5": {
        "title": "10月风险合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "环保违规(项)", "prev": 0, "curr": 0, "unit": "项"},
          {"name": "磁颗合格率(%)", "prev": 100, "curr": 99.36, "unit": "%"},
          {"name": "五根红线事件(起)", "prev": 0, "curr": 4, "unit": "起"}
        ]
      },
      "_dimComparison_d6": {
        "title": "10月组织活力",
        "format": "mom",
        "items": [
          {"name": "万吨人数(人)", "prev": 260, "curr": 330, "unit": "人"},
          {"name": "人均产值(吨)", "prev": 5.2, "curr": 2.71, "unit": "吨"},
          {"name": "人工成本占销售比(%)", "prev": 3.2, "curr": 4.41, "unit": "%"},
          {"name": "项目按期完成率(%)", "prev": 90, "curr": 80, "unit": "%"},
          {"name": "培训完成率(%)", "prev": 100, "curr": 100, "unit": "%"}
        ]
      }
    },
    "2026-11": {
      "dims": {
        "d1": 19,
        "d2": 45,
        "d3": 62,
        "d4": 70,
        "d5": 92,
        "d6": 68
      },
      "kpis": {
        "d1": [33, 5, 57, 60],
        "d2": [45, 40, 35, 50],
        "d3": [88, 80, 90, 70],
        "d4": [70, 80, 100, 60],
        "d5": [100, 100, 60, 55],
        "d6": [70, 55, 70, 35]
      },
      "_isCurrent": true,
      "_kpiComparison": {
        "title": "11月核心KPI达成率",
        "period": "2026年11月",
        "items": [
          {"name": "营业收入(万元)", "budget": 55732, "target": 55732, "actual": 18214, "unit": "万元"},
          {"name": "净利润(万元)", "budget": 3758, "target": 3758, "actual": 200, "unit": "万元"},
          {"name": "毛利率(%)", "budget": 9.7, "target": 9.7, "actual": 5.5, "unit": "%"},
          {"name": "产能利用率(%)", "budget": 100, "target": 100, "actual": 88.1, "unit": "%"},
          {"name": "碳酸锂产量(吨)", "budget": 2850, "target": 2850, "actual": 2512, "unit": "吨"},
          {"name": "经营性现金流(万元)", "budget": 3836, "target": 3836, "actual": 1646, "unit": "万元"},
          {"name": "资产负债率(%)", "budget": 61.7, "target": 61.7, "actual": 63.4, "unit": "%"}
        ]
      },
      "_dimComparison_d2": {
        "title": "11月经营效益",
        "format": "mom",
        "items": [
          {"name": "营业收入(万元)", "prev": 16072, "curr": 18214, "unit": "万元"},
          {"name": "净利润(万元)", "prev": -4824, "curr": 200, "unit": "万元"},
          {"name": "碳酸锂产量(吨)", "prev": 1564, "curr": 2512, "unit": "吨"},
          {"name": "经营性现金流(万元)", "prev": 2613, "curr": 1646, "unit": "万元"},
          {"name": "资产负债率(%)", "prev": 64.81, "curr": 63.4, "unit": "%"}
        ]
      },
      "_dimComparison_d3": {
        "title": "11月运营效率",
        "format": "mom",
        "items": [
          {"name": "产能利用率(%)", "prev": 47.05, "curr": 88.1, "unit": "%"},
          {"name": "收率(%)", "prev": 80.02, "curr": 79.52, "unit": "%"},
          {"name": "转化率(%)", "prev": 88.15, "curr": 90.18, "unit": "%"},
          {"name": "单吨完全成本(元/吨)", "value": 84486, "unit": "元/吨"},
          {"name": "单吨加工成本(元/吨)", "value": 35393, "unit": "元/吨"},
          {"name": "产销率(%)", "prev": 110.4, "curr": 94.9, "unit": "%"},
          {"name": "存货周转天数(天)", "prev": 13.27, "curr": 12, "unit": "天"}
        ]
      },
      "_dimComparison_d4": {
        "title": "11月技术创新与项目推进",
        "format": "snapshot",
        "items": [
          {"name": "重点推进项目(项)", "value": 4, "unit": "项"},
          {"name": "能源降本项目(项)", "value": 8, "unit": "项"},
          {"name": "27年储备项目(项)", "value": 8, "unit": "项"},
          {"name": "收率提升专项(项)", "value": 3, "unit": "项"}
        ]
      },
      "_dimComparison_d5": {
        "title": "11月风险合规",
        "format": "mom",
        "items": [
          {"name": "安全事故(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "环保违规(起)", "prev": 0, "curr": 0, "unit": "起"},
          {"name": "环保治理推进项目(项)", "value": 3, "unit": "项"},
          {"name": "信用期外应收占比(%)", "value": 52, "unit": "%"}
        ]
      },
      "_dimComparison_d6": {
        "title": "11月组织活力与人效",
        "format": "mom",
        "items": [
          {"name": "平均员工人数(人)", "value": 795, "unit": "人"},
          {"name": "人均产值(吨/人)", "prev": 2.71, "curr": 3.2, "unit": "吨/人"},
          {"name": "人工成本占销售比(%)", "prev": 4.41, "curr": 4.4, "unit": "%"},
          {"name": "人均销售收入(万元/人)", "value": 22.9, "unit": "万元/人"},
          {"name": "人均净利润(万元/人)", "value": 0.3, "unit": "万元/人"}
        ]
      }
    }
  },
  "kls": {
    "2026-03": {
      "dims": {
        "d1": 84,
        "d2": 72,
        "d3": 68,
        "d4": 70,
        "d5": 76,
        "d6": 70
      },
      "kpis": null
    },
    "2026-04": {
      "dims": {
        "d1": 89,
        "d2": 75,
        "d3": 70,
        "d4": 72,
        "d5": 78,
        "d6": 68
      },
      "kpis": null
    },
    "2026-05": {
      "dims": {
        "d1": 82,
        "d2": 80,
        "d3": 75,
        "d4": 76,
        "d5": 80,
        "d6": 72
      },
      "kpis": {
        "d1": [
          62,
          88,
          65,
          90
        ],
        "d2": [
          77,
          98,
          98,
          85
        ],
        "d3": [
          105,
          100,
          96,
          75
        ],
        "d4": [
          58,
          67,
          60,
          58
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          65,
          25,
          60,
          88
        ]
      }
    },
    "2026-06": {
      "dims": {
        "d1": 75,
        "d2": 85,
        "d3": 83,
        "d4": 70,
        "d5": 75,
        "d6": 60
      },
      "kpis": {
        "d1": [
          52,
          67,
          33,
          100
        ],
        "d2": [
          38,
          52,
          65,
          96
        ],
        "d3": [
          62,
          84,
          59,
          96
        ],
        "d4": [
          116,
          86,
          100,
          54
        ],
        "d5": [
          100,
          100,
          100,
          100
        ],
        "d6": [
          0,
          50,
          50,
          0
        ]
      },
      "_kpiComparison": {
        "title": "6月核心KPI达标率",
        "period": "2026年6月",
        "items": [
          {
            "name": "收入达成率(%)",
            "budget": 7247,
            "target": 7247,
            "actual": 5069,
            "unit": "%"
          },
          {
            "name": "净利润达成率(%)",
            "budget": 825,
            "target": 825,
            "actual": 606,
            "unit": "%"
          },
          {
            "name": "毛利率(%)",
            "budget": 26.27,
            "target": 26.27,
            "actual": 23.27,
            "unit": "%"
          },
          {
            "name": "期间费用率(%)",
            "budget": 14.16,
            "target": 14.16,
            "actual": 14.99,
            "unit": "%"
          },
          {
            "name": "回款率(%)",
            "budget": 100,
            "target": 100,
            "actual": 90,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d2": {
        "title": "6月经营效益",
        "items": [
          {
            "name": "尿素溶液销售(万)",
            "budget": 7247,
            "target": 603.9,
            "actual": 5069,
            "unit": "万元"
          },
          {
            "name": "一卡通网点(家)",
            "budget": 20000,
            "target": 1667,
            "actual": 18335,
            "unit": "家"
          },
          {
            "name": "加注机累计(台)",
            "budget": 3000,
            "target": 250,
            "actual": 2765,
            "unit": "台"
          },
          {
            "name": "OEM配套(家)",
            "budget": 0,
            "target": 0,
            "actual": 0,
            "unit": "家"
          }
        ]
      },
      "_dimComparison_d3": {
        "title": "6月运营效率",
        "items": [
          {
            "name": "产能利用率(%)",
            "budget": 80,
            "target": 80,
            "actual": 56.4,
            "unit": "%"
          },
          {
            "name": "一次合格率(%)",
            "budget": 100,
            "target": 100,
            "actual": 80,
            "unit": "%"
          },
          {
            "name": "单吨能耗(元/吨)",
            "budget": 37.7,
            "target": 37.7,
            "actual": 32.6,
            "unit": "元/吨"
          },
          {
            "name": "配送时效(小时)",
            "budget": 0,
            "target": 0,
            "actual": 0,
            "unit": "小时"
          }
        ]
      },
      "_dimComparison_d4": {
        "title": "6月技术创新力 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "新产品配方数",
            "prev": 0,
            "curr": 1,
            "unit": "个"
          },
          {
            "name": "OEM认证取得(家)",
            "prev": 0,
            "curr": 0,
            "unit": "家"
          },
          {
            "name": "国六适配型号数",
            "prev": 0,
            "curr": 0,
            "unit": "个"
          },
          {
            "name": "技术服务项目",
            "prev": 3,
            "curr": 5,
            "unit": "个"
          }
        ]
      },
      "_dimComparison_d5": {
        "title": "6月风险合规",
        "items": [
          {
            "name": "环保合规",
            "budget": 1,
            "target": 1,
            "actual": 1,
            "unit": "项"
          },
          {
            "name": "安全培训完成(次)",
            "budget": 2,
            "target": 2,
            "actual": 2,
            "unit": "次"
          },
          {
            "name": "绿色工厂认证",
            "budget": 1,
            "target": 1,
            "actual": 0,
            "unit": "项"
          },
          {
            "name": "客户投诉率(%)",
            "budget": 0,
            "target": 0,
            "actual": 0,
            "unit": "%"
          }
        ]
      },
      "_dimComparison_d6": {
        "title": "6月组织活力 5月→6月环比",
        "format": "mom",
        "items": [
          {
            "name": "AI项目立项(个)",
            "prev": 0,
            "curr": 1,
            "unit": "个"
          },
          {
            "name": "星推官(人)",
            "prev": 0,
            "curr": 4244,
            "unit": "人"
          },
          {
            "name": "新市场开拓(个)",
            "prev": 0,
            "curr": 3,
            "unit": "个"
          },
          {
            "name": "数字化项目(个)",
            "prev": 0,
            "curr": 6,
            "unit": "个"
          }
        ]
      },
      "_isCurrent": true
    },
    "2026-07": {
      "dims": {
        "d1": 87,
        "d2": 85,
        "d3": 80,
        "d4": 100,
        "d5": 100,
        "d6": 85
      },
      "kpis": null
    },
    "2026-08": {
      "dims": {
        "d1": 71,
        "d2": 80,
        "d3": 88,
        "d4": 95,
        "d5": 100,
        "d6": 88
      },
      "kpis": null
    }
  }
};

/**
 * 验证数据块的 kpis 数组是否与配置一致
 * @param {string} buId - BU ID
 * @param {object} kpis - kpis 对象 { d1: [...], d2: [...], ... }
 * @returns {object} { valid: boolean, errors: string[] }
 */
function validateKpis(buId, kpis) {
    var cfg = BU_CONFIG[buId];
    if (!cfg) return { valid: false, errors: ['未知 BU: ' + buId] };
    if (!kpis) return { valid: false, errors: ['kpis 未定义（该BU暂无明细KPI数据）'] };
    var errors = [];
    var DIM_KEYS = ['d1', 'd2', 'd3', 'd4', 'd5', 'd6'];
    DIM_KEYS.forEach(function(dimId) {
        var expectedLabels = cfg.kpiLabels[dimId];
        var actualArr = kpis[dimId];
        if (!expectedLabels) return;
        if (!actualArr) {
            errors.push(dimId + ': 缺少 kpis.' + dimId + ' 数组');
            return;
        }
        if (actualArr.length !== expectedLabels.length) {
            errors.push(dimId + ': kpis.' + dimId + ' 应有 ' + expectedLabels.length + ' 个值，实际 ' + actualArr.length + ' 个');
        }
        actualArr.forEach(function(v, i) {
            if (typeof v !== 'number' || v < 0 || v > 999) {
                errors.push(dimId + '[' + i + ']: 值 "' + v + '" 不是合理的达成率（应为 0-999 的数字）');
            }
        });
    });
    return { valid: errors.length === 0, errors: errors };
}

/**
 * 获取 BU 的维度定义（供 radar_detail_*.html 渲染 Tab2 柱状图标签）
 * @param {string} buId
 * @returns {array} DIMS_DEF 格式的数组
 */
function getDimsDef(buId) {
    var cfg = BU_CONFIG[buId];
    if (!cfg) return null;
    var DIM_KEYS = ['d1', 'd2', 'd3', 'd4', 'd5', 'd6'];
    return DIM_KEYS.map(function(id, i) {
        return {
            id: id,
            name: cfg.dimNames[i],
            kpis: cfg.kpiLabels[id] || [],
            color: cfg.color,
        };
    });
}

/**
 * 获取默认权重（用于新 BU 或未配置的情况）
 */
var DEFAULT_WEIGHTS = [20, 20, 18, 17, 13, 12];
