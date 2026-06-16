"""
配图生成模块 (Illustrator)
使用 DALL-E 3 生成文章封面图和配图
"""
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config import Config
from .llm_client import ImageClient


class Illustrator:
    """配图生成器：根据文章 Brief 生成封面和配图"""

    COVER_STYLE_PROMPT = """
Create a modern tech/digital product photography style image.
The image should look like a high-quality tech media cover (similar to The Verge, 36Kr, or iFanr style).
Use clean composition, rich colors, good lighting.
Do NOT include any text, watermark, or logo.
16:9 aspect ratio suitable for article cover.
""".strip()

    def __init__(self):
        self.client = ImageClient()

    def generate_cover(self, brief: dict, article_text: str = "") -> Optional[str]:
        """
        根据 Brief 生成封面图
        返回图片保存路径或 None
        """
        # 从 Brief 中获取封面描述
        cover_desc = brief.get("cover_description", "")
        title = brief.get("title", "")
        content_type = brief.get("_type_name", "")

        # 构造提示词
        if cover_desc:
            prompt = f"{cover_desc}\n\nStyle: {self.COVER_STYLE_PROMPT}"
        else:
            prompt = (
                f"A tech review cover image for: {title}. "
                f"{content_type} style. "
                f"{self.COVER_STYLE_PROMPT}"
            )

        # 文件名
        now = datetime.now()
        safe_title = self._safe_filename(title)[:30]
        filename = f"{now.strftime('%Y%m%d_%H%M%S')}_{safe_title}_cover.png"
        output_path = str(Config.IMAGES_DIR / filename)

        print(f"  🎨 正在生成封面图...")
        print(f"  📝 提示词：{prompt[:100]}...")

        result = self.client.generate(
            prompt=prompt,
            output_path=output_path,
        )

        if result:
            print(f"  ✅ 封面图已保存：{result}")
        else:
            print(f"  ⚠️ 封面图生成失败（可跳过）")

        return result

    @staticmethod
    def _safe_filename(text: str) -> str:
        """安全的文件名"""
        import re
        safe = re.sub(r"[^\w\u4e00-\u9fff\-]", "_", text)
        safe = re.sub(r"_+", "_", safe)
        return safe.strip("_") or "cover"
