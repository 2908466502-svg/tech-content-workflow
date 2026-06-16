"""
内容撰写模块 (Writer)
根据 Planner 生成的 Brief，使用 DeepSeek 撰写完整文章
"""
from typing import Optional

from .config import Config
from .llm_client import LLMClient


# ── 各内容类型的写作提示词模板 ──

WRITER_PROMPTS = {
    "product_review": """你是一个资深科技数码博主，文风专业但不枯燥，有理有据有态度。
请根据以下 Brief 写一篇完整的产品评测文章。

要求：
1. 开篇有场景引入，让读者产生共鸣
2. 核心体验部分要有真实感，避免空洞的"体验出色"
3. 数据要具体（具体到数字、时长、百分比）
4. 优缺点都要写，客观公正
5. 结尾给出明确的购买建议
6. 全文 800-1200 字
7. 不要使用"总的来说""综上所述"等空洞总结词

Brief：
{ brief_json }""",

    "tech_news": """你是一个科技资讯编辑，文风简洁有力，信息密度高。
请根据以下 Brief 写一篇科技快讯。

要求：
1. 标题要抓人眼球
2. 开头一句话概括核心信息
3. 正文结构：事件 → 背景 → 影响 → 观点
4. 全文 300-500 字
5. 语言精炼，不说废话
6. 可适当加入编辑点评

Brief：
{ brief_json }""",

    "tutorial": """你是一个数码产品教程作者，擅长把复杂操作讲得简单易懂。
请根据以下 Brief 写一篇完整的教程。

要求：
1. 开头说明教程价值和最终效果
2. 每一步都要清晰，包含"在哪里操作""怎么做""效果是什么"
3. 步骤之间要用过渡语连接，不要生硬罗列
4. 合适的时机加入小贴士
5. 全文 600-1000 字
6. 语言口语化，像朋友在教你

Brief：
{ brief_json }""",

    "industry_analysis": """你是一个科技行业分析师，观察敏锐，观点犀利。
请根据以下 Brief 写一篇行业分析文章。

要求：
1. 开篇直接抛出核心观点
2. 论据要充分，引用数据或具体案例
3. 分析要有层次：现象 → 原因 → 影响 → 趋势
4. 给出明确的判断和预测
5. 全文 1000-1500 字
6. 语言专业但不晦涩，让普通读者也能理解

Brief：
{ brief_json }""",
}


class Writer:
    """内容撰写器：根据 Brief 生成完整文章"""

    def __init__(self):
        self.llm = LLMClient()

    def generate_article(self, brief: dict) -> Optional[str]:
        """
        根据选题 Brief 生成完整文章
        返回文章文本或 None
        """
        content_type = brief.get("_type", "product_review")
        prompt_template = WRITER_PROMPTS.get(content_type, WRITER_PROMPTS["product_review"])

        # 把 brief 转为格式化的 JSON 字符串
        import json
        brief_str = json.dumps(brief, ensure_ascii=False, indent=2)
        prompt = prompt_template.format(brief_json=brief_str)

        print(f"  🤖 正在使用 DeepSeek 撰写文章...")
        article = self.llm.chat(prompt, temperature=0.7)

        if not article:
            print("  ❌ 文章生成失败")
            return None

        # 后处理：清理多余空行
        lines = article.strip().split("\n")
        cleaned = []
        blank_count = 0
        for line in lines:
            if line.strip() == "":
                blank_count += 1
                if blank_count <= 1:
                    cleaned.append("")
            else:
                blank_count = 0
                cleaned.append(line)

        return "\n".join(cleaned)
