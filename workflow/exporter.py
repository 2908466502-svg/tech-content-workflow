"""
导出模块 (Exporter)
将生成的文章和配图导出为可直接发布的文件
"""
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config import Config


class Exporter:
    """内容导出器：保存文章和配图到本地"""

    def __init__(self):
        # 确保目录存在
        Config.ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
        Config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    def export_article(
        self,
        article: str,
        brief: dict,
        platform: str = "weixin",
        image_path: Optional[str] = None,
    ) -> Optional[Path]:
        """
        导出文章为 Markdown 文件
        返回文件路径或 None
        """
        now = datetime.now()
        date_str = now.strftime("%Y%m%d")
        timestamp = now.strftime("%H%M%S")

        # 从标题生成文件名
        title = brief.get("title", "untitled")
        safe_title = self._safe_filename(title)[:40]
        filename = f"{date_str}_{safe_title}_{platform}.md"

        filepath = Config.ARTICLES_DIR / filename

        # 构建元数据
        metadata = {
            "title": title,
            "type": brief.get("_type_name", ""),
            "type_id": brief.get("_type", ""),
            "platform": platform,
            "platform_name": Config.PLATFORMS.get(platform, {}).get("name", platform),
            "keywords": brief.get("reference_keywords", []),
            "created": now.strftime("%Y-%m-%d %H:%M:%S"),
            "topic": brief.get("_topic_raw", ""),
        }

        # 写入文件
        with open(filepath, "w", encoding="utf-8") as f:
            # YAML 风格元数据头
            f.write("---\n")
            for k, v in metadata.items():
                if isinstance(v, list):
                    f.write(f"{k}: [{', '.join(v)}]\n")
                else:
                    f.write(f"{k}: {v}\n")
            f.write("---\n\n")

            # 正文
            f.write(article)
            f.write("\n\n")

            # 配图引用
            if image_path:
                rel_path = Path(image_path).relative_to(Config.ROOT_DIR)
                f.write(f"![封面图]({rel_path.as_posix()})\n")

        print(f"  ✅ 文章已保存：{filepath}")
        return filepath

    def export_brief(self, brief: dict) -> Optional[Path]:
        """导出选题 Brief 为 JSON 文件（备份）"""
        now = datetime.now()
        date_str = now.strftime("%Y%m%d")
        title = brief.get("title", "brief")
        safe_title = self._safe_filename(title)[:30]

        filename = f"{date_str}_brief_{safe_title}.json"
        filepath = Config.ARTICLES_DIR / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(brief, f, ensure_ascii=False, indent=2)

        return filepath

    @staticmethod
    def list_articles() -> list:
        """列出已生成的文章"""
        articles = []
        if not Config.ARTICLES_DIR.exists():
            return articles

        for f in sorted(Config.ARTICLES_DIR.glob("*.md"), reverse=True):
            articles.append({
                "path": str(f),
                "name": f.name,
                "size": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).strftime(
                    "%Y-%m-%d %H:%M"
                ),
            })
        return articles

    @staticmethod
    def _safe_filename(text: str) -> str:
        """将文本转为安全的文件名"""
        safe = re.sub(r"[^\w\u4e00-\u9fff\-]", "_", text)
        safe = re.sub(r"_+", "_", safe)
        safe = safe.strip("_")
        return safe or "untitled"
