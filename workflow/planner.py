"""
选题策划模块 (Planner)
使用 DeepSeek 生成选题 Brief，包括标题、大纲、核心观点
"""
import json
from typing import Optional

from .config import Config
from .llm_client import LLMClient


# ── 内容类型定义 ──
CONTENT_TYPES = {
    "1": {
        "id": "product_review",
        "name": "产品评测",
        "description": "数码产品深度评测，从开箱到性能实测",
        "icon": "📱",
        "prompt_template": """你是一个资深科技数码编辑。请为以下产品生成一份详细的评测 Brief。

产品关键词/主题：{topic}

请按以下 JSON 格式输出（不要加 markdown 标记，纯 JSON）：
{{
    "title": "吸引眼球的标题（30字以内）",
    "alternative_titles": ["备选标题1", "备选标题2"],
    "subtitle": "一句话副标题（15字以内）",
    "target_audience": "目标读者群体描述",
    "outline": [
        {{"section": "开篇引入", "points": ["痛点/场景引入", "产品定位"]}},
        {{"section": "外观设计", "points": ["第一印象", "材质做工", "手感/便携性"]}},
        {{"section": "性能体验", "points": ["核心参数", "实际表现", "对比上代/竞品"]}},
        {{"section": "屏幕/影音", "points": ["显示效果", "扬声器", "日常体验"]}},
        {{"section": "续航/充电", "points": ["续航实测", "充电速度"]}},
        {{"section": "拍照/影像", "points": ["样张表现", "视频能力"]}},
        {{"section": "总结与购买建议", "points": ["优缺点总结", "适合人群", "购买建议"]}}
    ],
    "key_points": ["3-5个核心卖点/观点"],
    "estimated_read_time": "阅读时长（分钟）",
    "reference_keywords": ["标签1", "标签2", "标签3"],
    "cover_description": "封面图描述，用于后续 DALL-E 配图"
}}""",
    },
    "2": {
        "id": "tech_news",
        "name": "科技快讯",
        "description": "最新科技资讯速递，简洁有料",
        "icon": "⚡",
        "prompt_template": """你是一个科技资讯编辑。请围绕以下话题生成一篇科技快讯的 Brief。

话题：{topic}

请按以下 JSON 格式输出（纯 JSON，不要 markdown 标记）：
{{
    "title": "资讯标题（25字以内，有冲击力）",
    "alternative_titles": ["备选标题1", "备选标题2"],
    "subtitle": "一句话概括核心信息",
    "news_summary": "事件核心内容（100字以内）",
    "background": "背景信息",
    "impact_analysis": "对行业/用户的影响分析",
    "key_data": ["关键数据点1", "关键数据点2"],
    "source_credit": "信息来源",
    "reference_keywords": ["标签1", "标签2"],
    "cover_description": "封面图描述"
}}""",
    },
    "3": {
        "id": "tutorial",
        "name": "数码教程",
        "description": "实用的数码产品使用技巧和教程",
        "icon": "🔧",
        "prompt_template": """你是一个科技数码教程编辑。请围绕以下主题生成一份教程 Brief。

教程主题：{topic}

请按以下 JSON 格式输出（纯 JSON，不要 markdown 标记）：
{{
    "title": "教程标题（30字以内，包含数字更好）",
    "alternative_titles": ["备选标题1", "备选标题2"],
    "subtitle": "一句话说明教程价值",
    "difficulty": "难度（入门/进阶/高手）",
    "estimated_time": "预计操作时间",
    "target_audience": "适用人群",
    "prerequisites": ["前置条件1", "前置条件2"],
    "steps": [
        {{"step": 1, "title": "步骤名称", "detail": "详细操作说明"}},
        {{"step": 2, "title": "步骤名称", "detail": "详细操作说明"}}
    ],
    "tips": ["实用小技巧1", "实用小技巧2"],
    "common_mistakes": ["常见错误1", "常见错误2"],
    "reference_keywords": ["标签1", "标签2"],
    "cover_description": "封面图描述"
}}""",
    },
    "4": {
        "id": "industry_analysis",
        "name": "行业观察",
        "description": "科技行业趋势分析、深度解读",
        "icon": "📊",
        "prompt_template": """你是一个资深科技行业分析师。请围绕以下主题生成一份行业观察 Brief。

主题：{topic}

请按以下 JSON 格式输出（纯 JSON，不要 markdown 标记）：
{{
    "title": "分析标题（30字以内）",
    "alternative_titles": ["备选标题1", "备选标题2"],
    "subtitle": "一句话点明核心观点",
    "thesis": "核心论点",
    "outline": [
        {{"section": "现状概述", "points": ["当前市场/行业状态"]}},
        {{"section": "核心变化", "points": ["关键变化点"]}},
        {{"section": "深层原因分析", "points": ["原因1", "原因2"]}},
        {{"section": "影响与展望", "points": ["短期影响", "长期趋势"]}},
        {{"section": "给读者的建议", "points": ["建议1", "建议2"]}}
    ],
    "key_data_points": ["数据1", "数据2"],
    "reference_keywords": ["标签1", "标签2"],
    "cover_description": "封面图描述"
}}""",
    },
}


class Planner:
    """选题策划器：根据内容类型和主题，生成完整选题 Brief"""

    def __init__(self):
        self.llm = LLMClient()

    def list_content_types(self) -> str:
        """返回内容类型菜单"""
        menu = "\n可选的内容类型：\n"
        for key, ct in CONTENT_TYPES.items():
            menu += f"  {key}. {ct['icon']} {ct['name']} — {ct['description']}\n"
        return menu

    def generate_brief(self, content_type_key: str, topic: str) -> Optional[dict]:
        """
        根据内容类型和主题，生成选题 Brief
        返回 dict 或 None（失败时）
        """
        ct = CONTENT_TYPES.get(content_type_key)
        if not ct:
            print(f"❌ 未知内容类型：{content_type_key}")
            return None

        prompt = ct["prompt_template"].format(topic=topic)

        print(f"  🤖 正在使用 DeepSeek 策划选题...")
        response = self.llm.chat(prompt, temperature=0.8)

        if not response:
            print("  ❌ 选题策划失败，请检查 API Key 和网络连接")
            return None

        # 解析 JSON
        try:
            # 清理可能的 markdown 代码块标记
            cleaned = response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1]
            if cleaned.endswith("```"):
                cleaned = cleaned.rsplit("\n", 1)[0]
            if cleaned.startswith("json"):
                cleaned = cleaned[4:].strip()
            brief = json.loads(cleaned)
            brief["_type"] = ct["id"]
            brief["_type_name"] = ct["name"]
            brief["_type_icon"] = ct["icon"]
            brief["_topic_raw"] = topic
            return brief
        except json.JSONDecodeError as e:
            print(f"  ⚠️ JSON 解析失败：{e}")
            print(f"  📄 原始响应：\n{response[:500]}...")
            return None
