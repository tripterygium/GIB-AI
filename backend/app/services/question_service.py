from typing import List, Dict


class QuestionService:
    """问卷服务 - 管理各模块的问答内容"""
    
    # ========== 1. Idea验证模块 ==========
    IDEA_VALIDATION_QUESTIONS = [
        {
            "id": "industry",
            "type": "select",
            "question": "品牌所属行业是什么？",
            "options": [
                "食品饮料", "美妆护肤", "服装配饰", "家居生活", 
                "数码科技", "母婴用品", "健康保健", "教育培训",
                "文化娱乐", "运动健身", "宠物用品", "其他"
            ],
            "required": True,
            "tips": "选择最符合的主营业务行业"
        },
        {
            "id": "core_product",
            "type": "textarea",
            "question": "核心产品/服务是什么？",
            "placeholder": "请详细描述你的产品或服务，解决什么问题...",
            "required": True,
            "tips": "清晰描述产品功能和价值主张"
        },
        {
            "id": "target_user",
            "type": "textarea",
            "question": "目标用户群体是谁？",
            "placeholder": "例如：25-35岁一线城市白领女性，注重生活品质...",
            "required": True,
            "tips": "描述用户画像越清晰越好"
        },
        {
            "id": "core_competitiveness",
            "type": "textarea",
            "question": "核心竞争力设想是什么？",
            "placeholder": "例如：独家技术、供应链优势、团队背景等...",
            "required": True,
            "tips": "思考与现有竞品相比的独特优势"
        },
        {
            "id": "market_research",
            "type": "select",
            "question": "是否做过市场调研？",
            "options": ["已做过详细调研", "有初步了解", "完全没做过"],
            "required": True,
            "tips": "了解市场对验证Idea很重要"
        },
        {
            "id": "budget_range",
            "type": "select",
            "question": "预算范围是多少？",
            "options": ["1万以下", "1-5万", "5-10万", "10-30万", "30-100万", "100万以上"],
            "required": True,
            "tips": "预算决定启动规模和节奏"
        },
        {
            "id": "timeline",
            "type": "select",
            "question": "期望的落地周期？",
            "options": ["1个月内", "1-3个月", "3-6个月", "6-12个月", "1年以上"],
            "required": True,
            "tips": "合理的时间预期有助于制定可行方案"
        },
        {
            "id": "team_background",
            "type": "textarea",
            "question": "团队背景和经验？",
            "placeholder": "例如：创始人有10年行业经验，技术合伙人来自大厂...",
            "required": False,
            "tips": "团队能力是Idea落地的重要保障"
        }
    ]
    
    # ========== 2. 品牌定位模块 ==========
    BRAND_POSITIONING_QUESTIONS = [
        {
            "id": "brand_name",
            "type": "text",
            "question": "品牌名称是什么？",
            "placeholder": "请输入您的品牌名称",
            "required": True,
            "tips": "建议使用2-4个汉字，易记易传播"
        },
        {
            "id": "industry",
            "type": "select",
            "question": "品牌所属行业是什么？",
            "options": [
                "食品饮料", "美妆护肤", "服装配饰", "家居生活", 
                "数码科技", "母婴用品", "健康保健", "教育培训",
                "文化娱乐", "运动健身", "宠物用品", "其他"
            ],
            "required": True,
            "tips": "选择最符合的主营业务行业"
        },
        {
            "id": "target_age",
            "type": "select",
            "question": "目标用户的年龄段是？",
            "options": ["18-25岁", "26-35岁", "36-45岁", "46-55岁", "55岁以上", "全年龄段"],
            "required": True,
            "tips": "选择最核心的目标人群年龄段"
        },
        {
            "id": "target_gender",
            "type": "select",
            "question": "目标用户的性别偏向？",
            "options": ["男性为主", "女性为主", "男女均衡", "不限"],
            "required": True,
            "tips": "明确性别偏向有助于精准定位"
        },
        {
            "id": "target_income",
            "type": "select",
            "question": "目标用户的收入水平？",
            "options": [
                "低收入（月入5000以下）", "中等收入（月入5000-15000）",
                "中高收入（月入15000-30000）", "高收入（月入30000以上）"
            ],
            "required": True,
            "tips": "收入水平直接影响定价策略和渠道选择"
        },
        {
            "id": "core_product",
            "type": "textarea",
            "question": "核心产品/服务是什么？请简要描述",
            "placeholder": "例如：一款主打天然成分的护肤精华，针对敏感肌人群...",
            "required": True,
            "tips": "描述产品的核心功能、特点和解决的问题"
        },
        {
            "id": "pain_points",
            "type": "textarea",
            "question": "目标用户的核心痛点是什么？",
            "placeholder": "例如：敏感肌用户找不到安全有效的护肤品...",
            "required": True,
            "tips": "痛点越具体，品牌定位越精准"
        },
        {
            "id": "differentiation",
            "type": "textarea",
            "question": "与竞品相比，您的核心差异化优势是什么？",
            "placeholder": "例如：独家配方、更低价格、更好服务、独特设计等...",
            "required": True,
            "tips": "差异化是品牌立足的关键"
        },
        {
            "id": "brand_personality",
            "type": "multi_select",
            "question": "希望品牌呈现什么样的人格特质？（可多选）",
            "options": [
                "专业可靠", "年轻活力", "高端奢华", "亲和温暖",
                "创新前卫", "自然健康", "有趣好玩", "简约纯粹"
            ],
            "required": True,
            "tips": "选择2-3个最符合的特质"
        },
        {
            "id": "slogan_style",
            "type": "select",
            "question": "偏好什么风格的Slogan？",
            "options": [
                "简洁有力型（如：Just Do It）",
                "情感共鸣型（如：因为爱情）",
                "功能诉求型（如：怕上火喝王老吉）",
                "价值主张型（如：让天下没有难做的生意）"
            ],
            "required": True,
            "tips": "不同风格传达不同的品牌调性"
        },
        {
            "id": "budget_range",
            "type": "select",
            "question": "品牌推广的预算范围？",
            "options": ["1万以下", "1-5万", "5-10万", "10-30万", "30-100万", "100万以上"],
            "required": True,
            "tips": "预算决定推广策略和渠道选择"
        },
        {
            "id": "timeline",
            "type": "select",
            "question": "期望的品牌落地周期？",
            "options": ["1个月内", "1-3个月", "3-6个月", "6-12个月", "1年以上"],
            "required": True,
            "tips": "周期影响方案的可执行性"
        },
        {
            "id": "additional_info",
            "type": "textarea",
            "question": "还有其他需要补充的信息吗？（选填）",
            "placeholder": "例如：品牌故事、创始人背景、已有资源等...",
            "required": False,
            "tips": "补充信息有助于生成更精准的方案"
        }
    ]
    
    # ========== 3. 产品规划模块 ==========
    PRODUCT_PLANNING_QUESTIONS = [
        {
            "id": "existing_products",
            "type": "textarea",
            "question": "现有产品/服务有哪些？",
            "placeholder": "请列出目前已有的产品或服务...",
            "required": True,
            "tips": "梳理现有产品线是规划的基础"
        },
        {
            "id": "core_product_direction",
            "type": "textarea",
            "question": "核心产品打造方向是什么？",
            "placeholder": "例如：打造一款爆品作为流量入口...",
            "required": True,
            "tips": "明确核心产品的战略定位"
        },
        {
            "id": "product_matrix",
            "type": "select",
            "question": "期望的产品矩阵结构？",
            "options": [
                "单一爆品策略", "高低搭配策略", "多SKU矩阵",
                "金字塔结构（引流款+利润款+形象款）", "其他"
            ],
            "required": True,
            "tips": "不同的矩阵结构适合不同的发展阶段"
        },
        {
            "id": "feature_priority",
            "type": "textarea",
            "question": "产品功能优先级如何排序？",
            "placeholder": "例如：1.核心功能 2.差异化功能 3.增值功能...",
            "required": True,
            "tips": "MVP阶段要聚焦核心功能"
        },
        {
            "id": "competitor_comparison",
            "type": "textarea",
            "question": "主要竞品产品对比分析？",
            "placeholder": "列出3-5个主要竞品及其产品特点...",
            "required": True,
            "tips": "知己知彼，找到差异化空间"
        },
        {
            "id": "iteration_roadmap",
            "type": "textarea",
            "question": "产品迭代路线图设想？",
            "placeholder": "例如：V1.0基础版→V1.5优化版→V2.0完整版...",
            "required": True,
            "tips": "清晰的迭代计划有助于资源分配"
        },
        {
            "id": "product_quality",
            "type": "select",
            "question": "产品质量定位？",
            "options": ["高端精品", "中端品质", "性价比优先", "大众平价"],
            "required": True,
            "tips": "质量定位要与目标用户和价格策略匹配"
        },
        {
            "id": "packaging_requirement",
            "type": "select",
            "question": "对产品包装的要求？",
            "options": ["高端礼盒", "简约环保", "功能实用", "创意吸睛", "成本优先"],
            "required": True,
            "tips": "包装是产品的第一印象"
        }
    ]
    
    # ========== 4. 定价策略模块 ==========
    PRICING_STRATEGY_QUESTIONS = [
        {
            "id": "product_cost",
            "type": "text",
            "question": "产品成本是多少？",
            "placeholder": "例如：单件成本50元，包含原材料、生产、包装等...",
            "required": True,
            "tips": "准确核算成本是定价的基础"
        },
        {
            "id": "target_profit",
            "type": "select",
            "question": "期望的毛利率？",
            "options": ["30%以下", "30-50%", "50-70%", "70-100%", "100%以上"],
            "required": True,
            "tips": "不同行业合理的毛利率范围不同"
        },
        {
            "id": "price_range",
            "type": "text",
            "question": "目标定价区间？",
            "placeholder": "例如：零售价99-199元...",
            "required": True,
            "tips": "价格区间要符合目标用户的消费能力"
        },
        {
            "id": "pricing_strategy",
            "type": "select",
            "question": "主要定价策略？",
            "options": [
                "高端定价（溢价策略）", "引流定价（低价获客）",
                "性价比定价（质价均衡）", "渗透定价（快速占领市场）",
                "撇脂定价（先高后低）"
            ],
            "required": True,
            "tips": "定价策略要与品牌定位一致"
        },
        {
            "id": "competitor_pricing",
            "type": "textarea",
            "question": "竞品定价情况？",
            "placeholder": "列出主要竞品及其价格...",
            "required": True,
            "tips": "了解竞品定价有助于找到价格空白带"
        },
        {
            "id": "promotion_plan",
            "type": "textarea",
            "question": "促销定价方案设想？",
            "placeholder": "例如：新品上市8折、满减活动、会员价等...",
            "required": True,
            "tips": "促销是拉动销售的重要手段"
        },
        {
            "id": "price_adjustment",
            "type": "select",
            "question": "价格调整灵活性？",
            "options": ["价格固定，不轻易调整", "可根据市场灵活调整", "定期促销调价", "跟随竞品调价"],
            "required": True,
            "tips": "价格策略要有一定的灵活性"
        }
    ]
    
    # ========== 5. 价值链规划模块 ==========
    VALUE_CHAIN_QUESTIONS = [
        {
            "id": "supply_chain_source",
            "type": "select",
            "question": "供应链来源？",
            "options": [
                "自有工厂生产", "OEM代工", "ODM贴牌", "批发采购",
                "一件代发", "海外进口", "其他"
            ],
            "required": True,
            "tips": "供应链模式影响成本和品控"
        },
        {
            "id": "cost_structure",
            "type": "textarea",
            "question": "成本结构分析？",
            "placeholder": "例如：原材料40%、生产20%、物流15%、营销15%、其他10%...",
            "required": True,
            "tips": "清晰的成本结构有助于优化利润"
        },
        {
            "id": "profit_model",
            "type": "multi_select",
            "question": "盈利模式有哪些？（可多选）",
            "options": [
                "产品销售利润", "会员订阅费", "增值服务收费",
                "广告收入", "数据变现", "渠道佣金", "其他"
            ],
            "required": True,
            "tips": "多元化盈利增强抗风险能力"
        },
        {
            "id": "value_added_service",
            "type": "textarea",
            "question": "增值服务设计？",
            "placeholder": "例如：售后服务、定制服务、会员特权等...",
            "required": True,
            "tips": "增值服务是提升客单价的重要手段"
        },
        {
            "id": "business_loop",
            "type": "textarea",
            "question": "业务闭环逻辑是什么？",
            "placeholder": "描述从获客到复购的完整业务逻辑...",
            "required": True,
            "tips": "清晰的业务闭环确保可持续发展"
        },
        {
            "id": "supply_risk",
            "type": "textarea",
            "question": "供应链风险预判？",
            "placeholder": "例如：原材料涨价、供应商断供、质量问题等...",
            "required": True,
            "tips": "提前识别风险，制定应对预案"
        },
        {
            "id": "inventory_strategy",
            "type": "select",
            "question": "库存管理策略？",
            "options": ["零库存（按需生产）", "轻库存（少量备货）", "安全库存（正常备货）", "大量囤货（成本优先）"],
            "required": True,
            "tips": "库存策略影响资金占用和响应速度"
        }
    ]
    
    # ========== 6. 渠道布局模块 ==========
    CHANNEL_LAYOUT_QUESTIONS = [
        {
            "id": "channel_preference",
            "type": "multi_select",
            "question": "渠道偏好？（可多选）",
            "options": ["纯线上", "纯线下", "线上为主线下为辅", "线下为主线上为辅", "全渠道布局"],
            "required": True,
            "tips": "渠道选择要与产品特性和目标用户匹配"
        },
        {
            "id": "online_channels",
            "type": "multi_select",
            "question": "线上渠道选择？（可多选）",
            "options": [
                "天猫/淘宝", "京东", "拼多多", "抖音电商", "小红书",
                "微信小程序", "自建官网", "亚马逊/跨境", "其他"
            ],
            "required": True,
            "tips": "不同平台用户群体和成本不同"
        },
        {
            "id": "offline_channels",
            "type": "multi_select",
            "question": "线下渠道选择？（可多选）",
            "options": [
                "直营门店", "加盟连锁", "百货商场", "超市便利店",
                "批发市场", "展会活动", "地推团队", "其他"
            ],
            "required": False,
            "tips": "线下渠道适合体验型产品"
        },
        {
            "id": "channel_budget",
            "type": "select",
            "question": "渠道成本预算？",
            "options": ["1万以下", "1-5万", "5-10万", "10-30万", "30万以上"],
            "required": True,
            "tips": "渠道投入要与预期产出匹配"
        },
        {
            "id": "cooperation_model",
            "type": "select",
            "question": "渠道合作模式？",
            "options": [
                "直营（自建团队）", "经销（区域代理）", "分销（多级分销）",
                "联营（利润分成）", "寄售（按销结算）"
            ],
            "required": True,
            "tips": "不同模式对资金和管理要求不同"
        },
        {
            "id": "channel_steps",
            "type": "textarea",
            "question": "渠道落地步骤？",
            "placeholder": "例如：1.入驻平台 2.搭建店铺 3.上架产品 4.推广引流...",
            "required": True,
            "tips": "清晰的步骤确保渠道顺利落地"
        },
        {
            "id": "channel_maintenance",
            "type": "textarea",
            "question": "渠道维护方案？",
            "placeholder": "例如：定期促销、客服响应、库存管理、数据分析等...",
            "required": True,
            "tips": "渠道维护是持续经营的关键"
        }
    ]
    
    # ========== 7. 营销策划模块 ==========
    MARKETING_PLAN_QUESTIONS = [
        {
            "id": "marketing_goal",
            "type": "multi_select",
            "question": "营销目标？（可多选）",
            "options": [
                "品牌曝光", "获客引流", "销售转化", "用户留存",
                "口碑传播", "市场份额", "其他"
            ],
            "required": True,
            "tips": "明确目标是制定策略的前提"
        },
        {
            "id": "marketing_budget",
            "type": "select",
            "question": "营销预算？",
            "options": ["1万以下", "1-5万", "5-10万", "10-30万", "30-100万", "100万以上"],
            "required": True,
            "tips": "预算决定营销手段的选择范围"
        },
        {
            "id": "target_channels",
            "type": "multi_select",
            "question": "目标人群触达渠道？（可多选）",
            "options": [
                "抖音/快手", "小红书", "微信公众号", "微博",
                "B站", "知乎", "百度/SEM", "线下广告", "KOL合作", "其他"
            ],
            "required": True,
            "tips": "选择用户聚集的渠道投放"
        },
        {
            "id": "campaign_design",
            "type": "textarea",
            "question": "营销活动设计？",
            "placeholder": "例如：新品首发活动、节日促销、联名合作等...",
            "required": True,
            "tips": "创意活动能有效吸引用户关注"
        },
        {
            "id": "placement_strategy",
            "type": "textarea",
            "question": "投放策略？",
            "placeholder": "例如：分阶段投放、A/B测试、精准定向等...",
            "required": True,
            "tips": "科学的投放策略提升ROI"
        },
        {
            "id": "kpi_indicators",
            "type": "multi_select",
            "question": "效果监测指标？（可多选）",
            "options": [
                "曝光量", "点击率", "转化率", "ROI", "CAC（获客成本）",
                "LTV（用户终身价值）", "复购率", "品牌搜索指数"
            ],
            "required": True,
            "tips": "数据驱动营销优化"
        },
        {
            "id": "marketing_timeline",
            "type": "select",
            "question": "营销活动周期？",
            "options": ["短期爆发（1周内）", "中期持续（1个月内）", "长期运营（3个月以上）"],
            "required": True,
            "tips": "不同周期适合不同的营销打法"
        }
    ]
    
    # ========== 8. 内容营销模块 ==========
    CONTENT_MARKETING_QUESTIONS = [
        {
            "id": "content_matrix",
            "type": "multi_select",
            "question": "内容矩阵设计？（可多选）",
            "options": [
                "微信公众号", "视频号", "抖音", "小红书",
                "B站", "知乎", "微博", "播客/音频", "其他"
            ],
            "required": True,
            "tips": "多平台布局扩大内容触达"
        },
        {
            "id": "content_style",
            "type": "select",
            "question": "内容风格定位？",
            "options": [
                "专业干货", "轻松娱乐", "情感共鸣", "实用教程",
                "故事叙述", "视觉美学", "搞笑幽默", "其他"
            ],
            "required": True,
            "tips": "风格要与品牌调性一致"
        },
        {
            "id": "content_topics",
            "type": "textarea",
            "question": "选题方向？",
            "placeholder": "例如：产品使用教程、行业知识科普、用户故事分享等...",
            "required": True,
            "tips": "好的选题是内容成功的一半"
        },
        {
            "id": "content_calendar",
            "type": "select",
            "question": "内容发布频率？",
            "options": ["日更", "周三更", "周更", "双周更", "月更"],
            "required": True,
            "tips": "保持稳定的更新节奏"
        },
        {
            "id": "content_sop",
            "type": "textarea",
            "question": "内容生产SOP？",
            "placeholder": "例如：选题→策划→创作→审核→发布→数据分析...",
            "required": True,
            "tips": "标准化流程提升内容产出效率"
        },
        {
            "id": "content_team",
            "type": "select",
            "question": "内容团队配置？",
            "options": [
                "创始人亲自做", "专职内容运营", "外包给MCN",
                "UGC用户生产", "AI辅助创作"
            ],
            "required": True,
            "tips": "根据预算选择合适的生产方式"
        },
        {
            "id": "content_metrics",
            "type": "multi_select",
            "question": "内容效果指标？（可多选）",
            "options": [
                "阅读量/播放量", "点赞数", "评论数", "转发数",
                "粉丝增长", "引流转化", "品牌提及度"
            ],
            "required": True,
            "tips": "数据反馈指导内容优化"
        }
    ]
    
    # ========== 9. 上市落地模块 ==========
    LAUNCH_PLAN_QUESTIONS = [
        {
            "id": "launch_time",
            "type": "select",
            "question": "计划上市时间？",
            "options": [
                "1个月内", "1-3个月", "3-6个月", "6-12个月",
                "配合特定节日（如双11、618）"
            ],
            "required": True,
            "tips": "选择合适的时机上市事半功倍"
        },
        {
            "id": "launch_event",
            "type": "textarea",
            "question": "上市活动方案？",
            "placeholder": "例如：新品发布会、线上直播、限时优惠等...",
            "required": True,
            "tips": "上市活动制造声量，吸引关注"
        },
        {
            "id": "brand_materials",
            "type": "multi_select",
            "question": "品牌物料需求？（可多选）",
            "options": [
                "品牌Logo/VI", "产品海报", "宣传视频", "详情页",
                "官网/落地页", "包装物料", "展会物料", "其他"
            ],
            "required": True,
            "tips": "完整的物料支持品牌呈现"
        },
        {
            "id": "press_conference",
            "type": "select",
            "question": "是否需要发布会？",
            "options": ["线上直播发布会", "线下实体发布会", "媒体沟通会", "不需要"],
            "required": True,
            "tips": "发布会是集中曝光的好机会"
        },
        {
            "id": "cold_start",
            "type": "textarea",
            "question": "冷启动策略？",
            "placeholder": "例如：种子用户招募、社群运营、KOL种草等...",
            "required": True,
            "tips": "冷启动是品牌从0到1的关键"
        },
        {
            "id": "launch_evaluation",
            "type": "multi_select",
            "question": "上市效果评估指标？（可多选）",
            "options": [
                "首日销售额", "首周用户量", "媒体曝光量",
                "社交讨论度", "渠道入驻数", "首批库存消化率"
            ],
            "required": True,
            "tips": "设定目标便于评估上市效果"
        },
        {
            "id": "risk_plan",
            "type": "textarea",
            "question": "上市风险预案？",
            "placeholder": "例如：库存不足、负面舆情、技术故障等应对措施...",
            "required": True,
            "tips": "未雨绸缪，确保上市顺利进行"
        }
    ]
    
    # ========== 10. 运营迭代模块 ==========
    OPERATION_ITERATION_QUESTIONS = [
        {
            "id": "operation_goal",
            "type": "multi_select",
            "question": "运营目标？（可多选）",
            "options": [
                "用户增长", "销售增长", "用户留存", "品牌口碑",
                "市场份额", "盈利能力", "其他"
            ],
            "required": True,
            "tips": "明确运营的核心目标"
        },
        {
            "id": "retention_strategy",
            "type": "textarea",
            "question": "用户留存策略？",
            "placeholder": "例如：会员体系、积分系统、社群运营、定期回访等...",
            "required": True,
            "tips": "留存比获客更重要"
        },
        {
            "id": "repurchase_plan",
            "type": "textarea",
            "question": "复购提升方案？",
            "placeholder": "例如：订阅制、复购优惠、新品推荐、售后服务等...",
            "required": True,
            "tips": "提升复购率增加用户LTV"
        },
        {
            "id": "data_metrics",
            "type": "multi_select",
            "question": "数据监测指标？（可多选）",
            "options": [
                "DAU/MAU", "留存率", "转化率", "客单价",
                "复购率", "NPS（净推荐值）", "用户生命周期", "其他"
            ],
            "required": True,
            "tips": "数据是运营决策的基础"
        },
        {
            "id": "iteration_direction",
            "type": "textarea",
            "question": "迭代优化方向？",
            "placeholder": "例如：产品功能优化、用户体验提升、新市场拓展等...",
            "required": True,
            "tips": "持续迭代保持竞争力"
        },
        {
            "id": "crisis_plan",
            "type": "textarea",
            "question": "危机应对方案？",
            "placeholder": "例如：产品质量问题、负面舆情、供应链中断等应对措施...",
            "required": True,
            "tips": "危机预案保护品牌声誉"
        },
        {
            "id": "team_growth",
            "type": "textarea",
            "question": "团队成长计划？",
            "placeholder": "例如：人员扩充、技能培训、组织架构调整等...",
            "required": False,
            "tips": "团队是运营的核心支撑"
        }
    ]
    
    # 模块配置
    MODULES = {
        "idea_validation": {
            "name": "Idea验证",
            "description": "验证品牌想法的可行性和市场机会",
            "icon": "Lightbulb",
            "questions": IDEA_VALIDATION_QUESTIONS,
            "cost": 30
        },
        "brand_positioning": {
            "name": "品牌定位",
            "description": "明确品牌核心价值、目标人群、差异化优势",
            "icon": "Position",
            "questions": BRAND_POSITIONING_QUESTIONS,
            "cost": 50
        },
        "product_planning": {
            "name": "产品规划",
            "description": "规划产品矩阵和核心功能",
            "icon": "Box",
            "questions": PRODUCT_PLANNING_QUESTIONS,
            "cost": 40
        },
        "pricing_strategy": {
            "name": "定价策略",
            "description": "制定合理的定价方案",
            "icon": "PriceTag",
            "questions": PRICING_STRATEGY_QUESTIONS,
            "cost": 30
        },
        "value_chain": {
            "name": "价值链规划",
            "description": "设计供应链和盈利模式",
            "icon": "Link",
            "questions": VALUE_CHAIN_QUESTIONS,
            "cost": 40
        },
        "channel_layout": {
            "name": "渠道布局",
            "description": "规划线上线下销售渠道",
            "icon": "Shop",
            "questions": CHANNEL_LAYOUT_QUESTIONS,
            "cost": 40
        },
        "marketing_plan": {
            "name": "营销策划",
            "description": "制定营销推广方案",
            "icon": "TrendCharts",
            "questions": MARKETING_PLAN_QUESTIONS,
            "cost": 50
        },
        "content_marketing": {
            "name": "内容营销",
            "description": "规划内容矩阵和传播策略",
            "icon": "Document",
            "questions": CONTENT_MARKETING_QUESTIONS,
            "cost": 40
        },
        "launch_plan": {
            "name": "上市落地",
            "description": "制定品牌上市执行方案",
            "icon": "Rocket",
            "questions": LAUNCH_PLAN_QUESTIONS,
            "cost": 50
        },
        "operation_iteration": {
            "name": "运营迭代",
            "description": "规划品牌运营和数据优化",
            "icon": "Refresh",
            "questions": OPERATION_ITERATION_QUESTIONS,
            "cost": 40
        }
    }
    
    @classmethod
    def get_module_list(cls) -> List[Dict]:
        """获取模块列表"""
        return [
            {
                "id": key,
                "name": value["name"],
                "description": value["description"],
                "icon": value["icon"],
                "cost": value["cost"],
                "is_available": len(value["questions"]) > 0
            }
            for key, value in cls.MODULES.items()
        ]
    
    @classmethod
    def get_module_questions(cls, module_type: str) -> List[Dict]:
        """获取指定模块的问题列表"""
        module = cls.MODULES.get(module_type)
        if module:
            return module["questions"]
        return []
    
    @classmethod
    def validate_answers(cls, module_type: str, answers: Dict) -> tuple[bool, str]:
        """验证用户答案是否完整"""
        questions = cls.get_module_questions(module_type)
        
        for question in questions:
            if question.get("required", False):
                qid = question["id"]
                if qid not in answers or not answers[qid]:
                    return False, f"请回答必填问题：{question['question']}"
        
        return True, ""


# 创建服务实例
question_service = QuestionService()
