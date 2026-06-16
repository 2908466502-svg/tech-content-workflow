"""
配置管理模块
从环境变量读取 API 密钥和模型参数
"""
import os
import json
from pathlib import Path


class Config:
    """工作流全局配置"""

    # 项目根目录
    ROOT_DIR = Path(__file__).resolve().parent.parent

    # 输出目录
    OUTPUT_DIR = ROOT_DIR / "output"
    ARTICLES_DIR = OUTPUT_DIR / "articles"
    IMAGES_DIR = OUTPUT_DIR / "images"
    TEMPLATES_DIR = ROOT_DIR / "templates"

    # ── DeepSeek 配置 ──
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL = "deepseek-chat"

    # ── OpenAI (DALL-E) 配置 ──
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = "https://api.openai.com/v1"
    IMAGE_MODEL = "dall-e-3"
    IMAGE_SIZE = "1792x1024"  # 适合公众号封面比例
    IMAGE_QUALITY = "standard"

    # ── 内容参数 ──
    MAX_TOKENS = 4096
    TEMPERATURE = 0.7

    # ── 平台格式 ──
    PLATFORMS = {
        "weixin": {"name": "公众号", "emoji": True, "max_length": 5000},
        "xiaohongshu": {"name": "小红书", "emoji": True, "max_length": 1500},
        "zhihu": {"name": "知乎", "emoji": False, "max_length": 8000},
    }

    @classmethod
    def check_api_keys(cls):
        """检查 API Key 是否配置"""
        missing = []
        if not cls.DEEPSEEK_API_KEY:
            missing.append("DEEPSEEK_API_KEY (DeepSeek API 密钥)")
        if not cls.OPENAI_API_KEY:
            missing.append("OPENAI_API_KEY (OpenAI / DALL-E API 密钥, 如不需要配图可跳过)")
        return missing

    @classmethod
    def save(cls):
        """保存当前配置预览到文件"""
        info = {
            "deepseek_model": cls.DEEPSEEK_MODEL,
            "image_model": cls.IMAGE_MODEL,
            "image_size": cls.IMAGE_SIZE,
            "output_dir": str(cls.OUTPUT_DIR),
            "deepseek_key_configured": bool(cls.DEEPSEEK_API_KEY),
            "openai_key_configured": bool(cls.OPENAI_API_KEY),
        }
        return info
