"""
格式美化模块 (Formatter)
将文章适配不同平台格式：小红书、微信公众号、知乎
"""
import re
from typing import Optional

from .config import Config
from .llm_client import LLMClient


PLATFORM_INSTRUCTIONS = {
    "xiaohongshu": """请将下面的文章改写成小红书风格的笔记。

小红书风格要求：
1. 标题要吸引眼球，可以用数字和感叹号
2. 正文用口语化、姐妹聊天式的语气
3. 适当使用 emoji（每个段落 1-2 个）
4. 段落要短，2-3 句一段
5. 加话题标签（#科技数码 #产品名 等），3-5 个
6. 可以在开头加"姐妹们""家人们"等称呼
7. 注意小红书 1000 字以内的限制
8. 结尾可以加互动引导（"你们觉得呢？"）
9. 重要的内容用 **加粗** 标出

原文：
{article}""",

    "weixin": """请将下面的文章改写成微信公众号推文格式。

公众号推文要求：
1. 标题要有吸引力和传播性
2. 正文结构清晰，有小标题分段
3. 适当使用 emoji 点缀，但不要过多
4. 开头要有引入，让读者有代入感
5. 段落之间留空行
6. 重点内容可以加粗突出
7. 文末可以加"喜欢这篇文章的话，欢迎点赞在看分享"
8. 不需要额外的话题标签

原文：
{article}""",

    "zhihu": """请将下面的文章改写成知乎回答/文章的格式。

知乎格式要求：
1. 标题专业但不刻板
2. 正文以"谢邀"或直接切入观点开头
3. 论证要有逻辑层次，数据要准确
4. 适当使用引用格式 > 来突出关键观点
5. 可以使用小标题来组织长文
6. 文风专业客观，有理有据
7. 可以适当加入个人见解和经验
8. 结尾可以总结核心观点

原文：
{article}""",
}


class Formatter:
    """格式美化器：适配不同发布平台"""

    def __init__(self):
        self.llm = LLMClient()

    def format_for_platform(
        self, article: str, platform: str, title: str = ""
    ) -> Optional[str]:
        """
        将文章适配指定平台格式
        platform: xiaohongshu / weixin / zhihu
        """
        instruction = PLATFORM_INSTRUCTIONS.get(platform)
        if not instruction:
            print(f"  ❌ 未知平台：{platform}")
            return None

        prompt = instruction.format(article=article)

        # 对于小红书，使用稍高的 temperature 让风格更灵活
        temp = 0.8 if platform == "xiaohongshu" else 0.6

        print(f"  🤖 正在适配 {Config.PLATFORMS[platform]['name']} 格式...")
        formatted = self.llm.chat(prompt, temperature=temp)

        if not formatted:
            print(f"  ⚠️ 格式适配失败，使用原文")
            formatted = article

        # 添加标题
        if title:
            formatted = f"# {title}\n\n{formatted}"

        return formatted

    @staticmethod
    def add_metadata_header(article: str, brief: dict, platform: str = "weixin") -> str:
        """添加元数据头部（SEO / 摘要信息）"""
        keywords = brief.get("reference_keywords", [])
        tags_str = ", ".join(keywords) if isinstance(keywords, list) else keywords

        header = f"""---
title: {brief.get('title', '')}
type: {brief.get('_type_name', '')}
platform: {platform}
tags: [{tags_str}]
created: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}
---

"""
        return header + article
