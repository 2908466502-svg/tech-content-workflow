# 📱 科技数码 AI 内容生产工作流

一个完整的 AI 驱动内容生产管线，专为科技数码账号运营设计。

---

## 🔄 工作流全景

```
选题策划 (Planner)         内容撰写 (Writer)         配图生成 (Illustrator)
   │                            │                          │
   │ DeepSeek 生成 Brief        │ DeepSeek 撰写正文        │ DALL-E 3 生成封面
   ▼                            ▼                          ▼
┌──────────┐              ┌──────────┐              ┌──────────┐
│ 标题/大纲 │  ──────────→  │ 完整文章  │  ──────────→  │ 封面配图  │
│ 核心观点  │              │ 800-1500字│              │ 科技风格  │
└──────────┘              └──────────┘              └──────────┘
                                │                          │
                                ▼                          ▼
                         格式美化 (Formatter)          导出发布 (Exporter)
                                │                          │
                                ▼                          ▼
                         公众号/小红书/知乎          Markdown 文件 + 图片
```

---

## ✨ 功能

| 内容类型 | 说明 | 示例主题 | 字数 |
|----------|------|----------|------|
| 📱 产品评测 | 深度评测文章 | iPhone 16 Pro Max 评测 | 800-1200 |
| ⚡ 科技快讯 | 最新资讯速递 | RTX 5090 发布 | 300-500 |
| 🔧 数码教程 | 实用技巧教程 | Mac 效率工具推荐 | 600-1000 |
| 📊 行业观察 | 趋势分析解读 | AI 手机 2025 趋势 | 1000-1500 |

| 发布平台 | 风格 |
|----------|------|
| 📕 小红书 | 口语化 + emoji + 短段落 + 话题标签 |
| 📊 公众号 | 专业推文风格，小标题分段 |
| 💡 知乎 | 专业客观，有理有据 |

---

## 🚀 快速开始（适用于新用户）

### 第一步：运行设置脚本

双击 `setup.bat`，按提示输入 API 密钥即可。

### 第二步：配置 API 密钥

**方式 A — 临时配置（每次打开新窗口都需要设置）**
```powershell
$env:DEEPSEEK_API_KEY = "sk-你的DeepSeek密钥"
$env:OPENAI_API_KEY   = "sk-你的OpenAI密钥"
```

**方式 B — 永久配置（推荐）**
1. 打开「系统属性」→「环境变量」
2. 新建系统变量：
   - 变量名：`DEEPSEEK_API_KEY`
   - 变量值：你的 DeepSeek API 密钥
3. 同样添加 `OPENAI_API_KEY`
4. 确定保存，重启终端

### 第三步：启动工作流

**方式一：** 双击 `start.bat`

**方式二：**
```bash
python workflow/main.py
```

---

## 🖥️ 可视化看板

双击 `dashboard/index.html` 打开浏览器看板，可以看到：
- 完整工作流管线图
- 各模块说明
- 技术栈信息
- 项目结构
- 快速启动指南

---

## 📦 输出目录结构

```
output/
├── articles/       # 生成的文章 (.md 文件)
│   ├── 20260616_iPhone_16_Pro_Max_评测_weixin.md
│   ├── 20260616_iPhone_16_Pro_Max_评测_xiaohongshu.md
│   └── 20260616_RTX5090_快讯_zhihu.md
└── images/          # 生成的配图
    └── 20260616_iphone_cover.png
```

生成的文件可以直接复制内容发布到对应平台。

---

## 📁 项目文件结构

```
E:\文档\作业4\
├── workflow/           # 工作流核心代码
│   ├── main.py         # 主入口 — 交互式菜单
│   ├── config.py       # 配置管理
│   ├── planner.py      # 选题策划（DeepSeek）
│   ├── writer.py       # 内容撰写（DeepSeek）
│   ├── illustrator.py  # 配图生成（DALL-E 3）
│   ├── formatter.py    # 格式美化（多平台适配）
│   ├── exporter.py     # 导出模块
│   └── llm_client.py   # API 通信客户端
├── dashboard/           # 可视化看板
│   └── index.html      # 打开浏览器查看工作流
├── output/              # 生成的内容
│   ├── articles/        # 文章 (.md)
│   └── images/          # 配图 (.png)
├── setup.bat            # 一键设置脚本
├── start.bat            # 一键启动脚本
├── config_env.ps1       # 环境变量配置文件
├── requirements.txt     # Python 依赖
└── README.md            # 本文件
```

---

## 🔑 API 密钥获取

| 平台 | 用途 | 获取地址 | 费用 |
|------|------|----------|------|
| DeepSeek | 文本内容生成 | https://platform.deepseek.com/api_keys | 新用户送 500 万 token |
| OpenAI | DALL-E 配图（可选） | https://platform.openai.com/api-keys | 按张计费（约 ¥0.3/张） |

---

## ❓ 常见问题

**Q: 需要安装 Python 库吗？**
A: 不需要。工作流使用 Python 标准库 `urllib` 调用 API，零额外依赖。

**Q: 可以只用一个 API 吗？**
A: 可以。DeepSeek 是必需的（用来生成文字），OpenAI 只用于配图，跳过不影响文章生成。

**Q: 生成的内容可以直接发布吗？**
A: 可以。生成的是纯文本 Markdown 文件，复制粘贴到对应平台即可发布。

**Q: 我想分享给同学用，需要给他们什么？**
A: 把整个 `E:\文档\作业4\` 文件夹复制过去，运行 `setup.bat` 配置密钥即可。

---

*完成作业用 — 📱 科技数码 AI 内容生产工作流*
