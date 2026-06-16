"""
Streamlit 网页应用 — 科技数码 AI 内容生产工作流
启动方式：streamlit run app.py
"""
import sys
import os
import json
from pathlib import Path
from datetime import datetime

import streamlit as st

# 确保能找到工作流模块
sys.path.insert(0, str(Path(__file__).resolve().parent))

from workflow.config import Config
from workflow.planner import Planner, CONTENT_TYPES
from workflow.writer import Writer
from workflow.illustrator import Illustrator
from workflow.formatter import Formatter
from workflow.exporter import Exporter

# ── 页面配置 ──
st.set_page_config(
    page_title="科技数码 AI 内容生产",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 样式 ──
st.markdown("""
<style>
    /* 主色调 */
    .stApp { background: #0f172a; }
    .stApp header { background: #1e293b; }
    
    /* 卡片效果 */
    div[data-testid="stBlock"] {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.5rem;
    }
    
    /* 标题 */
    h1, h2, h3 { color: #f1f5f9 !important; }
    
    /* 按钮 */
    .stButton button {
        background: #38bdf8 !important;
        color: #0f172a !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.5rem 2rem !important;
    }
    .stButton button:hover { opacity: 0.85; }
    
    /* 成功/信息框 */
    .stAlert { border-radius: 8px; }
    
    /* 代码块 */
    .stCodeBlock { background: #0c1929 !important; border: 1px solid #334155; border-radius: 8px; }
    
    /* 选择器 */
    div[data-testid="stSelectbox"] > div { background: #1e293b; border-color: #334155; }
    
    /* 文本输入 */
    div[data-testid="stTextInput"] input { background: #1e293b; border-color: #334155; color: #f1f5f9; }
    
    /* 多行文本 */
    div[data-testid="stTextArea"] textarea { background: #1e293b; border-color: #334155; color: #f1f5f9; }
    
    /* 分割线 */
    hr { border-color: #334155; }
    
    /* pipeline 步骤条 */
    .step-row { display: flex; gap: 0.5rem; margin: 1.5rem 0; flex-wrap: wrap; }
    .step-item {
        flex: 1; min-width: 100px;
        background: #1e293b; border: 1px solid #334155;
        border-radius: 8px; padding: 0.75rem;
        text-align: center; font-size: 0.8rem;
    }
    .step-item.active { border-color: #38bdf8; background: rgba(56,189,248,0.1); }
    .step-item.done { border-color: #34d399; background: rgba(52,211,153,0.1); }
    .step-icon { font-size: 1.5rem; }
    .step-label { color: #94a3b8; margin-top: 0.25rem; }
    
    /* 侧边栏 */
    section[data-testid="stSidebar"] { background: #1e293b; border-right: 1px solid #334155; }
    section[data-testid="stSidebar"] .stMarkdown { color: #94a3b8; }
</style>
""", unsafe_allow_html=True)


# ── 初始化 Session State ──
if "generated" not in st.session_state:
    st.session_state.generated = False
    st.session_state.article = ""
    st.session_state.brief = None
    st.session_state.image_path = None
    st.session_state.step = 0  # 0=未开始, 1=brief, 2=文章, 3=配图, 4=完成


# ── 侧边栏：配置 ──
with st.sidebar:
    st.markdown("### ⚙️ 配置")
    
    deepseek_key = st.text_input(
        "DeepSeek API 密钥",
        type="password",
        value=os.getenv("DEEPSEEK_API_KEY", ""),
        help="从 https://platform.deepseek.com/api_keys 获取",
    )
    openai_key = st.text_input(
        "OpenAI API 密钥（可选）",
        type="password",
        value=os.getenv("OPENAI_API_KEY", ""),
        help="用于 DALL-E 配图，从 https://platform.openai.com/api-keys 获取",
    )
    
    if deepseek_key:
        os.environ["DEEPSEEK_API_KEY"] = deepseek_key
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key
    
    st.markdown("---")
    st.markdown("### 📤 导出格式")
    export_platform = st.selectbox(
        "发布平台",
        options=["xiaohongshu", "weixin", "zhihu", "all"],
        format_func=lambda x: {
            "xiaohongshu": "📕 小红书", "weixin": "📊 公众号", "zhihu": "💡 知乎", "all": "📦 全部生成"
        }[x],
    )
    
    st.markdown("---")
    st.markdown("### 🎨 配图")
    gen_image = st.toggle("生成封面图", value=True, help="需要 OpenAI API 密钥")


# ── 主界面 ──
st.markdown("# 📱 科技数码 AI 内容生产")
st.markdown("##### 从选题到发布，一键生成高质量科技数码内容", unsafe_allow_html=True)

# ── 管线进度条 ──
step_names = ["📋 选题策划", "✍️ 内容撰写", "🎨 配图生成", "📤 导出发布"]
step = st.session_state.step

cols = st.columns(4)
for i, (col, (name, icon)) in enumerate(zip(cols, [
    ("选题策划", "📋"), ("内容撰写", "✍️"), ("配图生成", "🎨"), ("导出发布", "📤")
])):
    status = "done" if i < step else ("active" if i == step else "")
    col.markdown(
        f'<div style="background:#1e293b;border:1px solid {"#34d399" if i<step else "#38bdf8" if i==step else "#334155"};'
        f'border-radius:8px;padding:0.75rem;text-align:center;'
        f'background:{"rgba(52,211,153,0.1)" if i<step else "rgba(56,189,248,0.1)" if i==step else ""};">'
        f'<div style="font-size:1.5rem;">{icon}</div>'
        f'<div style="color:{"#34d399" if i<step else "#38bdf8" if i==step else "#94a3b8"};font-size:0.85rem;margin-top:0.25rem;">{name}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

st.markdown("---")

# ── 内容类型选择 ──
col1, col2 = st.columns([1, 1])
with col1:
    content_type = st.selectbox(
        "选择内容类型",
        options=list(CONTENT_TYPES.keys()),
        format_func=lambda k: f"{CONTENT_TYPES[k]['icon']} {CONTENT_TYPES[k]['name']} — {CONTENT_TYPES[k]['description']}",
    )

with col2:
    default_topics = {
        "1": "iPhone 16 Pro Max",
        "2": "英伟达 RTX 5090 正式发布",
        "3": "Mac 效率提升 10 倍的宝藏工具",
        "4": "2025 AI 手机大战：谁在领跑",
    }
    topic = st.text_input(
        "输入主题 / 产品 / 关键词",
        value=default_topics.get(content_type, ""),
        help="可以自行修改",
    )

# ── 生成按钮 ──
if st.button("🚀 一键生成内容", type="primary", use_container_width=True):
    if not deepseek_key:
        st.error("❌ 请先在左侧边栏配置 DeepSeek API 密钥")
        st.stop()
    
    planner = Planner()
    writer = Writer()
    illustrator = Illustrator()
    formatter = Formatter()
    exporter = Exporter()
    
    # 步骤 1：选题策划
    st.session_state.step = 0
    with st.status("📋 正在策划选题...", expanded=True) as status:
        st.write(f"主题：{topic}")
        st.write(f"类型：{CONTENT_TYPES[content_type]['name']}")
        
        brief = planner.generate_brief(content_type, topic)
        if not brief:
            st.error("❌ 选题策划失败，请检查 API 密钥")
            st.stop()
        
        title = brief.get("title", topic)
        st.success(f"✅ 选题完成：{title}")
        with st.expander("📄 查看 Brief 详情"):
            st.json(brief)
        
        st.session_state.brief = brief
        st.session_state.step = 1
        status.update(label="✅ 选题策划完成", state="complete")
    
    # 步骤 2：内容撰写
    st.session_state.step = 1
    with st.status("✍️ 正在撰写文章...", expanded=True) as status:
        article = writer.generate_article(brief)
        if not article:
            st.error("❌ 文章撰写失败")
            st.stop()
        
        st.success(f"✅ 文章已生成（{len(article)} 字）")
        st.session_state.article = article
        st.session_state.step = 2
        status.update(label="✅ 内容撰写完成", state="complete")
    
    # 步骤 3：配图生成
    st.session_state.step = 2
    image_path = None
    if gen_image and openai_key:
        with st.status("🎨 正在生成封面图...", expanded=True) as status:
            image_path = illustrator.generate_cover(brief, article)
            if image_path:
                st.success(f"✅ 封面图已生成")
                st.image(image_path, caption="封面图预览", use_container_width=True)
            else:
                st.warning("⚠️ 配图生成失败（可跳过）")
            st.session_state.step = 3
            status.update(label="✅ 配图生成完成", state="complete")
    else:
        st.session_state.step = 3
    
    # 步骤 4：导出
    st.session_state.step = 3
    with st.status("📤 正在导出...", expanded=True) as status:
        platforms = (
            export_platform if export_platform != "all"
            else ["xiaohongshu", "weixin", "zhihu"]
        )
        if isinstance(platforms, str):
            platforms = [platforms]
        
        for pf in platforms:
            st.write(f"  适配 {Config.PLATFORMS[pf]['name']} 格式...")
            formatted = formatter.format_for_platform(article, pf, title)
            if formatted:
                formatted = formatter.add_metadata_header(formatted, brief, pf)
                path = exporter.export_article(formatted, brief, pf, image_path)
                st.success(f"  ✅ {Config.PLATFORMS[pf]['name']} → {path.name}")
        
        exporter.export_brief(brief)
        st.session_state.step = 4
        status.update(label="✅ 全部完成！", state="complete")

    st.balloons()

# ── 显示生成结果 ──
if st.session_state.article:
    st.markdown("---")
    st.markdown("### 📄 生成结果")
    
    tab1, tab2, tab3 = st.tabs(["📝 文章预览", "📋 选题 Brief", "📂 文件列表"])
    
    with tab1:
        st.markdown(st.session_state.article)
        
        col1, col2 = st.columns([1, 4])
        with col1:
            # 下载按钮
            if st.session_state.brief:
                title = st.session_state.brief.get("title", "article")
                st.download_button(
                    label="💾 下载 Markdown",
                    data=st.session_state.article,
                    file_name=f"{title}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
    
    with tab2:
        if st.session_state.brief:
            st.json(st.session_state.brief)
    
    with tab3:
        articles = Exporter.list_articles()
        if articles:
            for a in articles[:10]:
                st.markdown(f"- 📄 **{a['name']}** — {a['modified']}")
        else:
            st.info("📭 文件列表刷新中，请查看 output/articles/ 目录")

# ── 底部信息 ──
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("**🔧 技术栈**")
    st.markdown("DeepSeek Chat · DALL-E 3 · Python · Streamlit")
with col2:
    st.markdown("**📦 内容类型**")
    st.markdown("产品评测 · 科技快讯 · 数码教程 · 行业观察")
with col3:
    st.markdown("**📤 发布平台**")
    st.markdown("小红书 · 公众号 · 知乎")
