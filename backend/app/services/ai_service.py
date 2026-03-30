import httpx
import json
from typing import List, Dict, Optional
from app.core.config import settings


class AIService:
    """AI服务 - 调用大模型生成方案"""
    
    # 模块名称映射
    MODULE_NAMES = {
        "idea_validation": "Idea验证",
        "brand_positioning": "品牌定位",
        "product_planning": "产品规划",
        "pricing_strategy": "定价策略",
        "value_chain": "价值链与供应链规划",
        "channel_layout": "渠道布局",
        "marketing_plan": "营销策划",
        "content_marketing": "内容营销",
        "launch_plan": "上市落地",
        "operation_iteration": "运营迭代",
    }

    def __init__(self):
        self.deepseek_api_key = settings.DEEPSEEK_API_KEY
        self.tongyi_api_key = settings.TONGYI_API_KEY
        self.kimi_api_key = settings.KIMI_API_KEY
        self.default_model = settings.DEFAULT_AI_MODEL
    
    async def generate_solutions(
        self, 
        module_type: str, 
        answers: Dict,
        model: Optional[str] = None
    ) -> List[Dict]:
        """生成3版差异化方案"""
        model = model or self.default_model
        prompt = self._build_prompt(module_type, answers)
        
        if model == "kimi" and self.kimi_api_key:
            return await self._call_kimi(prompt)
        elif model == "deepseek" and self.deepseek_api_key:
            return await self._call_deepseek(prompt)
        elif model == "tongyi" and self.tongyi_api_key:
            return await self._call_tongyi(prompt)
        else:
            return self._generate_mock_solutions(module_type, answers)
    
    # ========================
    #  Prompt 构建
    # ========================
    def _build_prompt(self, module_type: str, answers: Dict) -> str:
        """根据模块类型构建对应的 Prompt"""
        builder = {
            "idea_validation": self._prompt_idea_validation,
            "brand_positioning": self._prompt_brand_positioning,
            "product_planning": self._prompt_product_planning,
            "pricing_strategy": self._prompt_pricing_strategy,
            "value_chain": self._prompt_value_chain,
            "channel_layout": self._prompt_channel_layout,
            "marketing_plan": self._prompt_marketing_plan,
            "content_marketing": self._prompt_content_marketing,
            "launch_plan": self._prompt_launch_plan,
            "operation_iteration": self._prompt_operation_iteration,
        }
        fn = builder.get(module_type, self._prompt_generic)
        return fn(answers)

    def _json_schema(self) -> str:
        return '''请以如下 JSON 格式输出，不要输出 JSON 以外的任何内容：
{
  "solutions": [
    {
      "type": "conservative",
      "title": "方案标题",
      "content": "详细方案内容（Markdown格式）",
      "difficulty": 5,
      "cost": 4,
      "effect": 7,
      "cycle": 6
    },
    {
      "type": "innovative",
      "title": "方案标题",
      "content": "详细方案内容（Markdown格式）",
      "difficulty": 8,
      "cost": 7,
      "effect": 9,
      "cycle": 8
    },
    {
      "type": "cost_optimized",
      "title": "方案标题",
      "content": "详细方案内容（Markdown格式）",
      "difficulty": 4,
      "cost": 2,
      "effect": 6,
      "cycle": 4
    }
  ]
}
说明：difficulty/cost/effect/cycle 评分范围 1-10；content 使用 Markdown 格式，需包含具体步骤和执行建议；三版方案必须有明显差异。'''

    def _prompt_idea_validation(self, answers: Dict) -> str:
        return f"""你是一位资深创业顾问和品牌战略专家，拥有15年以上帮助新品牌从0到1落地的经验。

请根据以下用户提供的 Idea 信息，生成3版差异化的「Idea验证方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 市场可行性评估（赛道规模、竞争格局、机会点）
2. 目标用户验证方法（如何快速验证用户需求真实性）
3. 最小可行产品（MVP）设计建议
4. 竞品差异化分析
5. 核心风险识别与规避建议
6. 验证周期与里程碑
7. 建议验证预算分配

三版方案的侧重：
- 保守型：低成本快速验证，优先数据说话，降低试错成本
- 创新型：大胆押注差异化赛道，快速占位，寻求颠覆性机会
- 成本优化型：最小预算验证核心假设，资源极度精简

{self._json_schema()}"""

    def _prompt_brand_positioning(self, answers: Dict) -> str:
        return f"""你是一位资深品牌咨询专家，拥有15年以上品牌定位经验，服务过众多知名品牌。

请根据以下用户提供的品牌信息，生成3版差异化的「品牌定位方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 品牌定位陈述（一句话定位）
2. 目标人群深度画像（年龄/消费习惯/需求痛点）
3. 核心价值主张
4. 品牌人格与调性
5. Slogan建议（3-5条）
6. 品牌视觉方向建议
7. 具体落地步骤（含时间节点）
8. 注意事项与风险点

三版方案的定位：
- 保守型：稳健务实，适合预算有限、追求确定性的品牌
- 创新型：大胆突破，适合追求差异化、愿意承担风险的品牌
- 成本优化型：注重投入产出比，适合资源紧张但需要快速验证的品牌

{self._json_schema()}"""

    def _prompt_product_planning(self, answers: Dict) -> str:
        return f"""你是一位资深产品战略专家，擅长帮助新品牌设计产品矩阵和规划产品路线图。

请根据以下用户提供的信息，生成3版差异化的「产品规划方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 核心产品定义（爆品策略）
2. 产品矩阵设计（引流款/利润款/形象款）
3. 核心功能优先级排序
4. 竞品对比与差异化突破口
5. 产品迭代路线图（V1.0 → V2.0 → V3.0）
6. 产品定价区间建议
7. 包装与呈现方案
8. 关键执行节点

三版方案的侧重：
- 保守型：单点突破，集中资源打造一款爆品，稳健验证后再扩展
- 创新型：差异化产品矩阵，抢占细分赛道，形成壁垒
- 成本优化型：最小SKU启动，轻库存，快速试错迭代

{self._json_schema()}"""

    def _prompt_pricing_strategy(self, answers: Dict) -> str:
        return f"""你是一位资深定价策略专家，熟悉各行业定价模型，帮助众多品牌制定最优定价方案。

请根据以下用户提供的信息，生成3版差异化的「定价策略方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 定价策略核心逻辑
2. 产品线定价结构（引流款/标准款/高端款）
3. 竞品定价对标分析
4. 促销定价机制（折扣、满减、会员价）
5. 动态调价策略
6. 利润率预测与成本拆解
7. 市场接受度评估
8. 执行建议与注意事项

三版方案的侧重：
- 保守型：性价比定价，稳健进入市场，先量后价
- 创新型：高端溢价或价格颠覆，打造价格认知锚点
- 成本优化型：严格成本控制，确保每一单均有利润，快速回本

{self._json_schema()}"""

    def _prompt_value_chain(self, answers: Dict) -> str:
        return f"""你是一位资深供应链与商业模式专家，擅长帮助品牌设计高效价值链和可持续盈利模式。

请根据以下用户提供的信息，生成3版差异化的「价值链与供应链规划方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 供应链模式设计（自建/OEM/代工等）
2. 成本结构优化建议
3. 盈利模式设计（主营+增值）
4. 增值服务体系规划
5. 业务闭环逻辑
6. 供应链风险与应对预案
7. 关键合作方识别与管理
8. 资金流转与现金流规划

三版方案的侧重：
- 保守型：轻资产模式，外包供应链，降低前期投入
- 创新型：自建核心供应链，打造差异化壁垒，长期控成本
- 成本优化型：极致精简供应链，零库存或一件代发，快速启动

{self._json_schema()}"""

    def _prompt_channel_layout(self, answers: Dict) -> str:
        return f"""你是一位资深渠道运营专家，深度了解线上电商和线下零售的渠道生态，帮助品牌制定最优渠道布局。

请根据以下用户提供的信息，生成3版差异化的「渠道布局方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 渠道矩阵设计（优先级排序）
2. 核心平台选择与入驻策略
3. 渠道合作模式（直营/经销/联营）
4. 各渠道运营SOP
5. 渠道预算分配
6. 渠道考核指标
7. 渠道扩展路径
8. 渠道冲突管理

三版方案的侧重：
- 保守型：聚焦1-2个核心渠道，精耕细作，稳健增长
- 创新型：全渠道布局，抢占多平台流量，快速铺货
- 成本优化型：低成本渠道优先（如社群、私域），规避平台高额佣金

{self._json_schema()}"""

    def _prompt_marketing_plan(self, answers: Dict) -> str:
        return f"""你是一位资深营销策划专家，擅长整合营销传播，帮助新品牌快速建立品牌认知和实现销售转化。

请根据以下用户提供的信息，生成3版差异化的「营销策划方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 营销策略核心逻辑
2. 营销节奏与阶段规划（预热/爆发/持续）
3. 核心营销活动设计
4. 投放策略与平台选择
5. KOL/KOC合作方案
6. 预算分配（各渠道占比）
7. 效果监测指标（KPI）
8. ROI预测与风险点

三版方案的侧重：
- 保守型：口碑营销为主，精准人群投放，低成本获客
- 创新型：话题营销+爆款打造，集中引爆，快速破圈
- 成本优化型：私域流量优先，极低CAC，最大化ROI

{self._json_schema()}"""

    def _prompt_content_marketing(self, answers: Dict) -> str:
        return f"""你是一位资深内容营销专家，深度理解各平台内容生态，帮助品牌通过内容建立长效流量护城河。

请根据以下用户提供的信息，生成3版差异化的「内容营销方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 内容战略定位（内容品牌调性）
2. 平台矩阵规划（各平台角色分工）
3. 内容类型与选题方向
4. 内容日历（发布频率与节奏）
5. 内容生产SOP
6. 爆款内容打造策略
7. 内容效果评估指标
8. 团队配置与成本预算

三版方案的侧重：
- 保守型：1-2个平台精耕，稳定输出优质内容，慢慢积累粉丝
- 创新型：多平台矩阵爆破，追热点+创意内容，快速涨粉破圈
- 成本优化型：AI辅助内容生产+UGC激励，极低成本高产出

{self._json_schema()}"""

    def _prompt_launch_plan(self, answers: Dict) -> str:
        return f"""你是一位资深品牌上市策划专家，主导过众多新品牌从0到1的市场爆发，深谙冷启动与上市节奏。

请根据以下用户提供的信息，生成3版差异化的「上市落地方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 上市时机选择与节奏规划
2. 冷启动策略（种子用户获取）
3. 上市活动方案设计
4. 品牌物料清单与制作计划
5. 媒体发布与PR策略
6. 上市期投放策略
7. 首批库存与供应预案
8. 上市效果评估标准

三版方案的侧重：
- 保守型：小范围测试，种子用户验证，逐步扩大规模
- 创新型：话题引爆+媒体矩阵，集中资源造势，快速冷启动
- 成本优化型：社群裂变为主，最低预算完成冷启动验证

{self._json_schema()}"""

    def _prompt_operation_iteration(self, answers: Dict) -> str:
        return f"""你是一位资深品牌运营专家，擅长用户增长、用户留存和数据驱动的迭代优化，帮助品牌从上市到持续增长。

请根据以下用户提供的信息，生成3版差异化的「运营迭代方案」：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

每版方案需包含：
1. 运营体系架构设计
2. 用户分层与精细化运营
3. 留存与复购提升策略
4. 会员/积分体系设计
5. 数据监测指标体系
6. 迭代优化流程（数据→洞察→优化）
7. 危机应对预案
8. 团队成长与组织支撑

三版方案的侧重：
- 保守型：稳健运营，聚焦老用户留存，口碑驱动自然增长
- 创新型：裂变增长+社区运营，用户共创，快速扩大规模
- 成本优化型：自动化运营工具+数据驱动，以最小团队实现最大效能

{self._json_schema()}"""

    def _prompt_generic(self, answers: Dict) -> str:
        return f"""你是一位资深品牌咨询专家，拥有15年以上经验。

请根据以下用户提供的信息，生成3版差异化的品牌方案：

用户输入信息：
{json.dumps(answers, ensure_ascii=False, indent=2)}

请生成保守型、创新型、成本优化型三版方案，内容详细可执行。

{self._json_schema()}"""

    # ========================
    #  API 调用
    # ========================
    async def _call_kimi(self, prompt: str) -> List[Dict]:
        """调用 Kimi (Moonshot AI) API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.KIMI_API_URL,
                headers={
                    "Authorization": f"Bearer {self.kimi_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "moonshot-v1-32k",
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是一位专业的品牌咨询专家，擅长帮助新品牌从0到1落地。请用中文回答，输出必须是合法的JSON格式，不要输出JSON以外的任何内容。"
                        },
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 8000
                },
                timeout=120.0
            )
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                return self._parse_solutions(content)
            else:
                raise Exception(f"Kimi API调用失败: {response.status_code}, {response.text}")

    async def _call_deepseek(self, prompt: str) -> List[Dict]:
        """调用DeepSeek API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.DEEPSEEK_API_URL,
                headers={
                    "Authorization": f"Bearer {self.deepseek_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是一位专业的品牌咨询专家，擅长帮助新品牌从0到1落地。请用中文回答，输出必须是合法的JSON格式，不要输出JSON以外的任何内容。"
                        },
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 8000
                },
                timeout=120.0
            )
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                return self._parse_solutions(content)
            else:
                raise Exception(f"DeepSeek API调用失败: {response.status_code}")

    async def _call_tongyi(self, prompt: str) -> List[Dict]:
        """调用通义千问 API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.TONGYI_API_URL,
                headers={
                    "Authorization": f"Bearer {self.tongyi_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "qwen-max",
                    "input": {
                        "messages": [
                            {
                                "role": "system",
                                "content": "你是一位专业的品牌咨询专家，擅长帮助新品牌从0到1落地。请用中文回答，输出必须是合法的JSON格式，不要输出JSON以外的任何内容。"
                            },
                            {"role": "user", "content": prompt}
                        ]
                    },
                    "parameters": {"temperature": 0.7, "max_tokens": 8000}
                },
                timeout=120.0
            )
            if response.status_code == 200:
                result = response.json()
                content = result["output"]["text"]
                return self._parse_solutions(content)
            else:
                raise Exception(f"通义千问API调用失败: {response.status_code}")

    def _parse_solutions(self, content: str) -> List[Dict]:
        """解析AI返回的方案JSON"""
        # 去除可能的 markdown 代码块包裹
        content = content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
        try:
            data = json.loads(content)
            return data.get("solutions", [])
        except json.JSONDecodeError:
            # 尝试找到 JSON 片段
            import re
            match = re.search(r'\{.*\}', content, re.DOTALL)
            if match:
                try:
                    data = json.loads(match.group())
                    return data.get("solutions", [])
                except Exception:
                    pass
            return self._generate_mock_solutions("generic", {})

    # ========================
    #  Mock 方案生成
    # ========================
    def _generate_mock_solutions(self, module_type: str, answers: Dict) -> List[Dict]:
        """生成Mock方案（用于测试或API不可用时）"""
        module_name = self.MODULE_NAMES.get(module_type, "品牌")
        brand_name = answers.get("brand_name", "新品牌")
        industry = answers.get("industry", "消费品")

        templates = {
            "idea_validation": self._mock_idea_validation,
            "brand_positioning": self._mock_brand_positioning,
            "product_planning": self._mock_product_planning,
            "pricing_strategy": self._mock_pricing_strategy,
            "value_chain": self._mock_value_chain,
            "channel_layout": self._mock_channel_layout,
            "marketing_plan": self._mock_marketing_plan,
            "content_marketing": self._mock_content_marketing,
            "launch_plan": self._mock_launch_plan,
            "operation_iteration": self._mock_operation_iteration,
        }
        fn = templates.get(module_type, self._mock_generic)
        return fn(brand_name, industry)

    def _mock_idea_validation(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【低成本验证】{brand_name} Idea可行性方案",
                "content": f"""## Idea验证方案（保守型）\n\n### 一、市场可行性评估\n{industry}市场规模持续增长，竞争格局分散，存在差异化机会。\n\n### 二、MVP设计\n- 最小可行产品：核心功能，简单包装，快速出货\n- 验证周期：4-6周\n- 核心假设：用户愿意为解决痛点付费\n\n### 三、验证步骤\n1. **第1周**：用户访谈10-20人，验证痛点真实性\n2. **第2周**：制作产品原型或小批量测试品\n3. **第3-4周**：在小范围用户中测试，收集反馈\n4. **第5-6周**：数据分析，决定是否推进\n\n### 四、核心风险\n- 用户需求不够强烈 → 应对：扩大访谈样本\n- 竞品已占据市场 → 应对：寻找细分切入点\n\n### 五、验证预算建议\n- 用户调研：500-1000元\n- MVP制作：3000-8000元\n- 测试推广：1000-3000元""",
                "difficulty": 3, "cost": 2, "effect": 6, "cycle": 4
            },
            {
                "type": "innovative",
                "title": f"【颠覆性验证】{brand_name} 市场机会方案",
                "content": f"""## Idea验证方案（创新型）\n\n### 一、差异化机会识别\n{industry}市场存在被忽视的细分人群，具备颠覆性机会。\n\n### 二、创新MVP设计\n- 颠覆性产品概念，解决行业痛点\n- 强调用户体验差异化\n- 快速构建用户社区\n\n### 三、验证步骤\n1. **第1-2周**：发布预热内容，积累种子用户\n2. **第3周**：众测活动，收集100+真实用户反馈\n3. **第4-6周**：快速迭代，推出改良版\n4. **第7-8周**：小规模正式销售验证付费意愿\n\n### 四、核心风险\n- 概念超前，用户教育成本高 → 应对：降低认知门槛\n- 执行复杂度高 → 应对：聚焦1个核心差异点\n\n### 五、验证预算建议\n- 内容制作：5000-10000元\n- 用户获取：5000-15000元\n- 产品测试：10000-20000元""",
                "difficulty": 7, "cost": 6, "effect": 9, "cycle": 6
            },
            {
                "type": "cost_optimized",
                "title": f"【极限精简】{brand_name} 零成本验证方案",
                "content": f"""## Idea验证方案（成本优化型）\n\n### 一、核心假设梳理\n聚焦最关键的一个假设进行验证，避免浪费资源。\n\n### 二、零成本验证策略\n- 利用现有平台（小红书/微信群）发布内容测试反应\n- 手工模拟产品（Wizard of Oz测试）\n- 预售模式验证付费意愿\n\n### 三、验证步骤\n1. **第1周**：发布10篇测试内容，观察自然流量反应\n2. **第2周**：建立种子用户微信群（目标50人）\n3. **第3周**：预售测试（0成本制作），看订单量\n4. **第4周**：数据复盘，决定方向\n\n### 四、核心风险\n- 验证样本太小，数据不可靠 → 应对：多渠道交叉验证\n\n### 五、验证预算建议\n- 几乎零成本，主要是时间投入\n- 如需推广：500-2000元""",
                "difficulty": 2, "cost": 1, "effect": 5, "cycle": 3
            }
        ]

    def _mock_brand_positioning(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【稳健务实】{brand_name}品牌定位方案",
                "content": f"""## 品牌定位方案（保守型）\n\n### 一、品牌定位陈述\n{brand_name}定位为"{industry}领域值得信赖的品质之选"。\n\n### 二、目标人群画像\n- 年龄：25-45岁，注重品质、追求稳定\n- 核心需求：可靠、省心、有保障\n\n### 三、核心价值主张\n"品质为先，值得信赖"\n\n### 四、Slogan建议\n1. 品质之选，值得信赖\n2. 稳健前行，品质相伴\n\n### 五、执行步骤\n1. **第1-2周**：完善品牌VI系统\n2. **第3-4周**：建立品牌基础物料\n3. **第5-8周**：小范围测试市场反馈\n4. **第9-12周**：逐步扩大推广""",
                "difficulty": 5, "cost": 4, "effect": 7, "cycle": 6
            },
            {
                "type": "innovative",
                "title": f"【大胆突破】{brand_name}品牌定位方案",
                "content": f"""## 品牌定位方案（创新型）\n\n### 一、品牌定位陈述\n{brand_name}定位为"{industry}领域的颠覆者和新生代之选"。\n\n### 二、目标人群画像\n- 年龄：18-35岁，追求新鲜，愿意尝试\n- 核心需求：独特、有趣、能表达自我\n\n### 三、核心价值主张\n"打破常规，引领潮流"\n\n### 四、Slogan建议\n1. 不一样，才精彩\n2. 打破常规，定义未来\n\n### 五、执行步骤\n1. **第1周**：发布悬念式预热内容\n2. **第2-3周**：制造话题，引发讨论\n3. **第4-6周**：正式亮相，集中爆发\n4. **第7-10周**：持续内容输出""",
                "difficulty": 8, "cost": 8, "effect": 9, "cycle": 7
            },
            {
                "type": "cost_optimized",
                "title": f"【精益启动】{brand_name}品牌定位方案",
                "content": f"""## 品牌定位方案（成本优化型）\n\n### 一、品牌定位陈述\n{brand_name}定位为"高性价比的{industry}新选择"。\n\n### 二、目标人群画像\n- 年龄：22-40岁，理性消费，注重性价比\n- 核心需求：实惠、好用、不花冤枉钱\n\n### 三、核心价值主张\n"聪明消费，品质不打折"\n\n### 四、Slogan建议\n1. 好品质，不用贵\n2. 聪明人的选择\n\n### 五、执行步骤\n1. **第1周**：确定最小可行品牌方案\n2. **第2-3周**：快速制作核心物料\n3. **第4-5周**：小成本测试核心卖点\n4. **第6-8周**：根据反馈快速迭代""",
                "difficulty": 4, "cost": 2, "effect": 6, "cycle": 4
            }
        ]

    def _mock_product_planning(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【单点突破】{brand_name}产品规划方案",
                "content": f"""## 产品规划方案（保守型）\n\n### 一、核心产品策略\n集中资源打造1款明星爆品，验证成功后再扩线。\n\n### 二、产品矩阵\n- **爆品**：核心SKU，最高性价比，主攻流量\n- 暂不铺设其他产品线\n\n### 三、功能优先级\n1. 核心功能（必须做）\n2. 差异化功能（重要）\n3. 增值功能（后续迭代）\n\n### 四、迭代路线\n- V1.0：核心功能上线\n- V1.5：根据用户反馈优化\n- V2.0：增加增值功能""",
                "difficulty": 4, "cost": 3, "effect": 7, "cycle": 5
            },
            {
                "type": "innovative",
                "title": f"【矩阵布局】{brand_name}产品规划方案",
                "content": f"""## 产品规划方案（创新型）\n\n### 一、产品矩阵策略\n同时布局引流款+利润款+形象款，快速占领用户心智。\n\n### 二、产品矩阵\n- **引流款**：低价高频，获取流量\n- **利润款**：核心盈利，品质标杆\n- **形象款**：高端旗舰，拉升品牌调性\n\n### 三、差异化突破\n- 技术/原料创新\n- 体验设计颠覆\n- 服务模式创新\n\n### 四、迭代路线\n- V1.0：引流款+利润款\n- V2.0：形象款+系列延伸\n- V3.0：生态产品布局""",
                "difficulty": 8, "cost": 7, "effect": 9, "cycle": 8
            },
            {
                "type": "cost_optimized",
                "title": f"【极简SKU】{brand_name}产品规划方案",
                "content": f"""## 产品规划方案（成本优化型）\n\n### 一、极简产品策略\n1-2个SKU启动，零库存或轻库存模式，快速验证。\n\n### 二、产品选择\n- 选择市场已验证的品类\n- 微创新差异化（包装/功能/定位）\n- 预售模式，先收钱再生产\n\n### 三、成本控制\n- OEM代工，降低生产门槛\n- 简约包装，节省物料成本\n- 按需备货，减少库存压力\n\n### 四、迭代路线\n- 第1阶段：1款核心产品验证\n- 第2阶段：畅销款扩大规模\n- 第3阶段：基于数据新增SKU""",
                "difficulty": 3, "cost": 2, "effect": 6, "cycle": 3
            }
        ]

    def _mock_pricing_strategy(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【性价比定价】{brand_name}定价策略方案",
                "content": f"""## 定价策略方案（保守型）\n\n### 一、定价策略\n参考竞品均价，略低10-15%，以性价比打开市场。\n\n### 二、产品线定价\n- 引流款：竞品均价×0.7\n- 标准款：竞品均价×0.9\n\n### 三、促销机制\n- 新品上市：8折优惠\n- 会员：9折\n- 满减：满100减10\n\n### 四、注意事项\n- 避免过度降价损害品牌形象\n- 保证基本毛利率≥40%""",
                "difficulty": 4, "cost": 3, "effect": 7, "cycle": 4
            },
            {
                "type": "innovative",
                "title": f"【高端溢价】{brand_name}定价策略方案",
                "content": f"""## 定价策略方案（创新型）\n\n### 一、定价策略\n高端定价，比竞品均价高20-50%，强化品牌溢价。\n\n### 二、溢价支撑\n- 材料/技术差异化\n- 设计感与包装品质\n- 品牌故事与价值观\n\n### 三、产品线定价\n- 标准款：竞品均价×1.3\n- 高端款：竞品均价×1.8\n\n### 四、促销机制\n- 严控折扣（不低于8.5折）\n- 限量版策略制造稀缺感""",
                "difficulty": 7, "cost": 5, "effect": 9, "cycle": 7
            },
            {
                "type": "cost_optimized",
                "title": f"【成本导向定价】{brand_name}定价策略方案",
                "content": f"""## 定价策略方案（成本优化型）\n\n### 一、定价策略\n成本加成定价，确保每单盈利，以量补价。\n\n### 二、定价公式\n售价 = 成本×（1+目标毛利率）\n建议毛利率：50-60%\n\n### 三、成本控制\n- 精简包装降低物料成本\n- 批量采购降低单位成本\n- 直接渠道减少中间环节\n\n### 四、促销机制\n- 仅在大促节点做折扣\n- 日常保持稳定价格""",
                "difficulty": 3, "cost": 2, "effect": 6, "cycle": 3
            }
        ]

    def _mock_value_chain(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【轻资产模式】{brand_name}价值链规划方案",
                "content": f"""## 价值链规划方案（保守型）\n\n### 一、供应链模式\n轻资产外包模式：OEM代工+第三方仓储物流。\n\n### 二、成本结构\n- 原材料/采购：40%\n- 生产（外包）：20%\n- 物流：15%\n- 营销：15%\n- 其他：10%\n\n### 三、盈利模式\n- 主营：产品销售利润\n- 增值：售后服务费\n\n### 四、风险预案\n- 备用2-3家供应商，避免断供""",
                "difficulty": 4, "cost": 3, "effect": 7, "cycle": 4
            },
            {
                "type": "innovative",
                "title": f"【自建壁垒】{brand_name}价值链规划方案",
                "content": f"""## 价值链规划方案（创新型）\n\n### 一、供应链模式\n核心环节自建，打造差异化壁垒。\n\n### 二、自建方向\n- 核心原材料直采\n- 关键工艺自主掌握\n- 仓储物流自建\n\n### 三、盈利模式\n- 主营：产品销售\n- 增值：会员订阅+定制服务\n- 延伸：供应链对外赋能\n\n### 四、风险预案\n- 分散采购风险\n- 建立安全库存""",
                "difficulty": 8, "cost": 8, "effect": 9, "cycle": 9
            },
            {
                "type": "cost_optimized",
                "title": f"【零库存模式】{brand_name}价值链规划方案",
                "content": f"""## 价值链规划方案（成本优化型）\n\n### 一、供应链模式\n一件代发+预售，实现零库存启动。\n\n### 二、成本控制\n- 零库存：不压资金\n- 预售模式：先收款再生产\n- 物流外包：按单计费\n\n### 三、盈利模式\n- 差价利润\n- 大客户批发\n\n### 四、扩展路径\n验证成功后逐步建立自有仓储""",
                "difficulty": 2, "cost": 1, "effect": 5, "cycle": 2
            }
        ]

    def _mock_channel_layout(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【聚焦核心渠道】{brand_name}渠道布局方案",
                "content": f"""## 渠道布局方案（保守型）\n\n### 一、核心渠道\n优先聚焦天猫/淘宝，稳健运营。\n\n### 二、渠道策略\n- 旗舰店精细化运营\n- SEO/直通车精准投放\n- 评价体系建立\n\n### 三、预算分配\n- 平台运营：60%\n- 推广投放：30%\n- 其他：10%\n\n### 四、扩展路径\n天猫站稳后，逐步拓展京东、抖音""",
                "difficulty": 4, "cost": 4, "effect": 7, "cycle": 5
            },
            {
                "type": "innovative",
                "title": f"【全渠道布局】{brand_name}渠道布局方案",
                "content": f"""## 渠道布局方案（创新型）\n\n### 一、全渠道矩阵\n天猫+京东+抖音+小红书+微信小程序同步布局。\n\n### 二、各平台角色\n- 天猫/京东：稳定销售\n- 抖音：引爆流量\n- 小红书：品牌种草\n- 微信小程序：私域沉淀\n\n### 三、预算分配\n- 抖音投流：40%\n- 天猫运营：30%\n- 小红书：20%\n- 其他：10%""",
                "difficulty": 8, "cost": 8, "effect": 9, "cycle": 7
            },
            {
                "type": "cost_optimized",
                "title": f"【私域优先】{brand_name}渠道布局方案",
                "content": f"""## 渠道布局方案（成本优化型）\n\n### 一、私域优先策略\n微信私域+社群为主，规避平台高额佣金。\n\n### 二、渠道选择\n- 微信社群：0佣金，强关系\n- 朋友圈广告：精准低价\n- 口碑裂变：用户推荐\n\n### 三、成本优势\n- 平台佣金：0%（vs平台的5-20%）\n- 用户获取成本低\n\n### 四、扩展路径\n私域积累后，开设平台旗舰店""",
                "difficulty": 3, "cost": 1, "effect": 6, "cycle": 4
            }
        ]

    def _mock_marketing_plan(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【口碑营销】{brand_name}营销策划方案",
                "content": f"""## 营销策划方案（保守型）\n\n### 一、核心策略\n口碑营销+精准投放，稳健获客。\n\n### 二、营销节奏\n- 预热期（第1-2周）：内容铺垫\n- 爆发期（第3-4周）：集中投放\n- 持续期（第5-12周）：口碑维护\n\n### 三、活动设计\n- 新品体验官招募\n- 买家秀激励活动\n\n### 四、预算分配\n- KOC投放：40%\n- 精准广告：40%\n- 活动执行：20%""",
                "difficulty": 5, "cost": 4, "effect": 7, "cycle": 6
            },
            {
                "type": "innovative",
                "title": f"【话题引爆】{brand_name}营销策划方案",
                "content": f"""## 营销策划方案（创新型）\n\n### 一、核心策略\n话题营销+KOL矩阵，快速破圈。\n\n### 二、爆款活动设计\n- 社交挑战赛\n- 联名跨界合作\n- 限量发售制造稀缺\n\n### 三、KOL策略\n- 头部KOL：1-2个背书\n- 腰部KOL：5-10个种草\n- 素人KOC：50+真实口碑\n\n### 四、预算分配\n- KOL合作：50%\n- 话题运营：30%\n- 投放推广：20%""",
                "difficulty": 8, "cost": 8, "effect": 9, "cycle": 6
            },
            {
                "type": "cost_optimized",
                "title": f"【私域增长】{brand_name}营销策划方案",
                "content": f"""## 营销策划方案（成本优化型）\n\n### 一、核心策略\n私域流量+裂变增长，极低CAC。\n\n### 二、裂变活动\n- 老带新：推荐奖励\n- 拼团活动：低价拼团\n- 内容裂变：好内容自然传播\n\n### 三、成本控制\n- CAC目标：≤行业均值50%\n- 主靠口碑和内容\n\n### 四、预算分配\n- 内容制作：50%\n- 裂变奖励：30%\n- 小额投放：20%""",
                "difficulty": 3, "cost": 2, "effect": 6, "cycle": 5
            }
        ]

    def _mock_content_marketing(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【深耕1-2平台】{brand_name}内容营销方案",
                "content": f"""## 内容营销方案（保守型）\n\n### 一、平台选择\n聚焦微信公众号+小红书，精耕细作。\n\n### 二、内容策略\n- 微信：深度干货文章，建立专业形象\n- 小红书：种草笔记，真实分享\n\n### 三、发布频率\n- 公众号：每周1-2篇\n- 小红书：每周3-5篇\n\n### 四、内容SOP\n选题→策划→创作→审核→发布→数据分析""",
                "difficulty": 4, "cost": 3, "effect": 7, "cycle": 6
            },
            {
                "type": "innovative",
                "title": f"【全平台矩阵】{brand_name}内容营销方案",
                "content": f"""## 内容营销方案（创新型）\n\n### 一、平台矩阵\n抖音+小红书+公众号+B站全覆盖。\n\n### 二、各平台策略\n- 抖音：短视频，娱乐化展示\n- 小红书：图文种草，生活方式\n- 公众号：深度内容，品牌沉淀\n- B站：品牌纪录片/测评\n\n### 三、爆款内容策略\n- 追热点+品牌结合\n- 用户故事UGC\n- 系列化内容IP\n\n### 四、发布频率\n每天至少1条内容更新""",
                "difficulty": 8, "cost": 7, "effect": 9, "cycle": 7
            },
            {
                "type": "cost_optimized",
                "title": f"【AI辅助内容】{brand_name}内容营销方案",
                "content": f"""## 内容营销方案（成本优化型）\n\n### 一、AI辅助策略\n用AI工具提升内容生产效率，降低人力成本。\n\n### 二、工具使用\n- 文案：ChatGPT/Kimi辅助撰写\n- 图片：Midjourney/即梦生成\n- 视频：剪映一键成片\n\n### 三、UGC激励\n- 买家晒单有奖\n- 内容共创活动\n\n### 四、成本目标\n- 月均内容成本：＜2000元\n- 产出内容量：≥20条/月""",
                "difficulty": 3, "cost": 2, "effect": 6, "cycle": 4
            }
        ]

    def _mock_launch_plan(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【稳健上市】{brand_name}上市落地方案",
                "content": f"""## 上市落地方案（保守型）\n\n### 一、上市节奏\n小范围测试→反馈优化→逐步扩大。\n\n### 二、冷启动\n- 种子用户招募：100人内测群\n- 免费试用换评价\n\n### 三、物料清单\n- Logo+VI基础套件\n- 产品详情页\n- 朋友圈素材\n\n### 四、效果评估\n- 首周销量目标\n- NPS评分目标\n- 复购率目标""",
                "difficulty": 4, "cost": 3, "effect": 7, "cycle": 5
            },
            {
                "type": "innovative",
                "title": f"【爆发式上市】{brand_name}上市落地方案",
                "content": f"""## 上市落地方案（创新型）\n\n### 一、上市节奏\n预热造势→集中引爆→持续发酵。\n\n### 二、预热期（-2周）\n- 悬念视频发布\n- KOL提前种草\n- 预约注册送福利\n\n### 三、爆发期（上市当天）\n- 直播首发\n- 限时折扣\n- 媒体矩阵同步\n\n### 四、物料清单\n- 品牌宣传片\n- 全套VI物料\n- H5/落地页\n- 发布会现场布置""",
                "difficulty": 8, "cost": 8, "effect": 9, "cycle": 6
            },
            {
                "type": "cost_optimized",
                "title": f"【社群裂变上市】{brand_name}上市落地方案",
                "content": f"""## 上市落地方案（成本优化型）\n\n### 一、冷启动策略\n社群裂变为主，极低成本冷启动。\n\n### 二、步骤\n1. 建立20个目标社群（200人/群）\n2. 产品免费试用换真实评价\n3. 裂变活动：老带新有奖\n4. 私域积累后开启电商\n\n### 三、物料清单（极简版）\n- Logo设计：500-1000元\n- 产品主图+详情页：1000-2000元\n- 朋友圈素材：自制\n\n### 四、预算目标\n上市总费用控制在5000元以内""",
                "difficulty": 2, "cost": 1, "effect": 5, "cycle": 3
            }
        ]

    def _mock_operation_iteration(self, brand_name, industry):
        return [
            {
                "type": "conservative",
                "title": f"【留存优先】{brand_name}运营迭代方案",
                "content": f"""## 运营迭代方案（保守型）\n\n### 一、运营核心\n老用户留存优先，口碑驱动自然增长。\n\n### 二、留存策略\n- 会员体系：积分+等级\n- 复购优惠：回购折扣券\n- 用户关怀：生日专属福利\n\n### 三、数据监测\n- 月留存率目标：≥60%\n- 复购率目标：≥30%\n- NPS目标：≥40\n\n### 四、迭代节奏\n每月复盘，每季度大迭代""",
                "difficulty": 4, "cost": 3, "effect": 7, "cycle": 6
            },
            {
                "type": "innovative",
                "title": f"【增长飞轮】{brand_name}运营迭代方案",
                "content": f"""## 运营迭代方案（创新型）\n\n### 一、增长飞轮模型\n获客→激活→留存→变现→裂变形成正循环。\n\n### 二、核心运营动作\n- 用户社区建设\n- 用户共创产品迭代\n- 品牌大使计划\n\n### 三、数据驱动\n- 建立完整用户行为追踪\n- A/B测试驱动决策\n- 实时数据看板\n\n### 四、迭代速度\n双周迭代，快速响应用户反馈""",
                "difficulty": 8, "cost": 7, "effect": 9, "cycle": 8
            },
            {
                "type": "cost_optimized",
                "title": f"【自动化运营】{brand_name}运营迭代方案",
                "content": f"""## 运营迭代方案（成本优化型）\n\n### 一、自动化策略\n工具替代人工，以最小团队实现最大效能。\n\n### 二、自动化工具\n- CRM：自动触发消息\n- 自动回复：FAQ机器人\n- 数据报表：自动生成\n\n### 三、精简团队\n- 1人运营+工具矩阵\n- 外包客服\n\n### 四、效率目标\n人均运营用户数：＞500人""",
                "difficulty": 3, "cost": 2, "effect": 6, "cycle": 4
            }
        ]

    def _mock_generic(self, brand_name, industry):
        return self._mock_brand_positioning(brand_name, industry)


# 创建服务实例
ai_service = AIService()
