#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
科技数码 AI 内容生产工作流 (主入口)
==================================
一键生成可发布的高质量科技数码内容

使用方式：
  python workflow/main.py

流程：选题策划 → 内容撰写 → 配图生成 → 格式美化 → 导出发布
"""

import sys
import os
from pathlib import Path

# 确保能找到 workflow 包
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workflow.config import Config
from workflow.planner import Planner, CONTENT_TYPES
from workflow.writer import Writer
from workflow.illustrator import Illustrator
from workflow.formatter import Formatter
from workflow.exporter import Exporter


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    """显示启动横幅"""
    banner = """
╔══════════════════════════════════════════╗
║     📱 科技数码 AI 内容生产工作流        ║
║        Tech Content AI Pipeline          ║
╚══════════════════════════════════════════╝
    """
    print(banner)


def check_environment():
    """检查运行环境"""
    print("\n🔍 检查环境配置...")

    missing = Config.check_api_keys()
    if missing:
        print("  ⚠️  以下 API 密钥未配置：")
        for m in missing:
            print(f"     - {m}")
        print()
        if "DEEPSEEK_API_KEY" in str(missing):
            print("  💡 DeepSeek API 密钥获取：https://platform.deepseek.com/api_keys")
            print("  💡 设置方式（PowerShell）：")
            print('     $env:DEEPSEEK_API_KEY = "sk-xxxxxxxxxxxxxxxx"')
            print('     $env:OPENAI_API_KEY = "sk-xxxxxxxxxxxxxxxx"')
            print()
            cont = input("  是否继续？(y/n): ").strip().lower()
            if cont != "y":
                print("  👋 退出。配置好 API 密钥后再来！")
                sys.exit(0)
    else:
        print("  ✅ API 密钥已配置")

    # 确保输出目录存在
    Config.ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    Config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    print("  ✅ 输出目录就绪")


def interactive_mode():
    """交互式主菜单"""
    planner = Planner()
    writer = Writer()
    illustrator = Illustrator()
    formatter = Formatter()
    exporter = Exporter()

    while True:
        clear_screen()
        print_banner()
        print(f"  输出目录：{Config.ARTICLES_DIR}")
        print()

        print("📋 主菜单：")
        print("  1. 🚀 一键生成内容（选题 → 写作 → 配图 → 导出）")
        print("  2. 📝 自定义主题生成")
        print("  3. 📂 查看已生成的内容")
        print("  4. 📖 查看支持的发布格式")
        print("  5. ❌ 退出")

        choice = input("\n  请选择 [1-5]: ").strip()

        if choice == "1":
            one_click_pipeline(planner, writer, illustrator, formatter, exporter)
            input("\n  ⏎ 按回车返回主菜单...")
        elif choice == "2":
            custom_topic_pipeline(planner, writer, illustrator, formatter, exporter)
            input("\n  ⏎ 按回车返回主菜单...")
        elif choice == "3":
            view_articles()
            input("\n  ⏎ 按回车返回主菜单...")
        elif choice == "4":
            show_platforms()
            input("\n  ⏎ 按回车返回主菜单...")
        elif choice == "5":
            print("\n  👋 再见！已生成的内容在 output/ 目录下")
            sys.exit(0)
        else:
            print("  ❌ 无效选择")
            input("  ⏎ 按回车继续...")


def one_click_pipeline(planner, writer, illustrator, formatter, exporter):
    """一键生成：自动选题 → 撰写 → 配图 → 格式化 → 导出"""
    print("\n🚀 一键内容生成")
    print("─" * 40)

    # 步骤 1：选择内容类型
    print(planner.list_content_types())
    type_choice = input("请选择内容类型 [1-4]: ").strip()
    if type_choice not in CONTENT_TYPES:
        print("  ❌ 无效选择，使用默认：产品评测")
        type_choice = "1"

    ct = CONTENT_TYPES[type_choice]

    # 步骤 2：输入主题
    default_topics = {
        "1": "iPhone 16 Pro Max",
        "2": "英伟达 RTX 5090 发布",
        "3": "Mac 效率工具推荐",
        "4": "AI 手机 2025 趋势",
    }
    default_topic = default_topics.get(type_choice, "")
    print(f"\n  💡 建议主题：{default_topic}")

    topic = input("  输入主题（留空使用建议主题）: ").strip()
    if not topic:
        topic = default_topic

    print(f"\n📋 选题：{ct['icon']} {ct['name']} — {topic}")
    print("─" * 40)

    # 步骤 3：生成 Brief
    input("\n  ⏎ 按回车开始策划选题...")
    brief = planner.generate_brief(type_choice, topic)
    if not brief:
        print("\n  ❌ 选题策划失败")
        return

    title = brief.get("title", topic)
    print(f"\n  📌 标题：{title}")
    print(f"  📄 大纲：{len(brief.get('outline', []))} 个章节")

    # 步骤 4：撰写文章
    input("\n  ⏎ 按回车开始撰写文章...")
    article = writer.generate_article(brief)
    if not article:
        print("\n  ❌ 文章撰写失败")
        return

    print(f"\n  ✍️  文章已生成（{len(article)} 字）")

    # 步骤 5：生成配图
    print("\n🎨 配图生成")
    print("─" * 40)
    gen_image = input("  是否生成封面图？(y/n, 默认 y): ").strip().lower()
    image_path = None
    if gen_image != "n":
        image_path = illustrator.generate_cover(brief, article)
    else:
        print("  ⏭ 跳过配图")

    # 步骤 6：选择发布平台
    print("\n📤 选择发布格式")
    print("─" * 40)
    print("  1. 公众号 (推荐)")
    print("  2. 小红书")
    print("  3. 知乎")
    print("  4. 全部生成")
    plat_choice = input("  请选择 [1-4]: ").strip()

    platforms = []
    if plat_choice == "1":
        platforms = ["weixin"]
    elif plat_choice == "2":
        platforms = ["xiaohongshu"]
    elif plat_choice == "3":
        platforms = ["zhihu"]
    elif plat_choice == "4":
        platforms = ["weixin", "xiaohongshu", "zhihu"]
    else:
        platforms = ["weixin"]

    # 步骤 7：格式化 + 导出
    print(f"\n📦 正在导出...")
    print("─" * 40)

    for platform in platforms:
        print(f"\n  📍 {Config.PLATFORMS[platform]['name']}格式：")
        formatted = formatter.format_for_platform(article, platform, title)
        if formatted:
            formatted_with_header = formatter.add_metadata_header(
                formatted, brief, platform
            )
            filepath = exporter.export_article(
                formatted_with_header, brief, platform, image_path
            )
        else:
            print(f"  ⚠️  格式适配失败，保存原文")
            exporter.export_article(article, brief, platform, image_path)

    # 保存 Brief 备份
    exporter.export_brief(brief)

    print(f"\n  ✅ 全部完成！文件保存在：")
    print(f"     📄 文章：{Config.ARTICLES_DIR}")
    print(f"     🖼️  图片：{Config.IMAGES_DIR}")


def custom_topic_pipeline(planner, writer, illustrator, formatter, exporter):
    """自定义主题生成"""
    print("\n📝 自定义内容生成")
    print("─" * 40)

    # 选择内容类型
    print(planner.list_content_types())
    type_choice = input("请选择内容类型 [1-4]: ").strip()
    if type_choice not in CONTENT_TYPES:
        print("  ❌ 无效选择")
        return

    ct = CONTENT_TYPES[type_choice]

    topic = input(f"请输入{ct['name']}的主题/产品/关键词: ").strip()
    if not topic:
        print("  ❌ 主题不能为空")
        return

    print(f"\n📋 选题：{ct['icon']} {ct['name']} — {topic}")
    print("─" * 40)

    # 生成 Brief
    brief = planner.generate_brief(type_choice, topic)
    if not brief:
        return

    title = brief.get("title", topic)
    print(f"\n  📌 标题：{title}")

    # 生成文章
    article = writer.generate_article(brief)
    if not article:
        return

    print(f"\n  ✍️  文章已生成（{len(article)} 字）")

    # 配图
    gen_image = input("\n  是否生成封面图？(y/n, 默认 y): ").strip().lower()
    image_path = None
    if gen_image != "n":
        image_path = illustrator.generate_cover(brief, article)

    # 选择平台
    print("\n📤 选择发布格式：")
    print("  1. 公众号  2. 小红书  3. 知乎  4. 全部")
    plat_choice = input("  请选择 [1-4]: ").strip()

    platforms = {"1": ["weixin"], "2": ["xiaohongshu"], "3": ["zhihu"], "4": ["weixin", "xiaohongshu", "zhihu"]}.get(plat_choice, ["weixin"])

    for platform in platforms:
        formatted = formatter.format_for_platform(article, platform, title)
        if formatted:
            formatted_with_header = formatter.add_metadata_header(formatted, brief, platform)
            exporter.export_article(formatted_with_header, brief, platform, image_path)

    exporter.export_brief(brief)
    print(f"\n  ✅ 全部完成！")


def view_articles():
    """查看已生成的内容"""
    print("\n📂 已生成的内容")
    print("─" * 40)

    articles = Exporter.list_articles()
    if not articles:
        print("  📭 还没有生成任何内容")
        return

    for i, a in enumerate(articles, 1):
        print(f"  {i}. {a['name']}")
        print(f"     📅 {a['modified']}  |  {a['size']} 字节")
        print(f"     📍 {a['path']}")
        print()


def show_platforms():
    """显示支持的发布平台格式"""
    print("\n📖 支持的发布格式")
    print("─" * 40)
    print("""
  📱 小红书 (xiaohongshu)
     • 口语化、姐妹聊天风格
     • 适量 emoji，短段落
     • 话题标签，互动引导
     • 适合 500-1000 字

  📊 公众号 (weixin)
     • 专业媒体风格
     • 清晰的小标题分段
     • 适量 emoji 点缀
     • 适合 1000-3000 字

  💡 知乎 (zhihu)
     • 专业客观，有理有据
     • 引用格式突出观点
     • 可以加入个人见解
     • 适合 1500-5000 字
    """)


def main():
    """主入口"""
    clear_screen()
    print_banner()
    check_environment()
    interactive_mode()


if __name__ == "__main__":
    main()
