<p align="center">
  <img src="assets/logo.jpg" alt="FeedMind Logo" width="128" height="128">
</p>

<h1 align="center">FeedMind</h1>

<p align="center">
  <strong>轻量级 AI 驱动 RSS 智能阅读引擎</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/FeedMind/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%2B-green.svg" alt="Python 3.10+"></a>
  <a href="https://github.com/gitstq/FeedMind/releases"><img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="Version: v1.0.0"></a>
</p>

<p align="center">
  <a href="README.en.md">English</a> | <a href="README.zh-TW.md">繁體中文</a> | 简体中文
</p>

---

## 📖 项目介绍

**FeedMind** 是一款轻量级、AI 驱动的 RSS 智能阅读引擎。它将传统的 RSS 阅读体验与前沿 AI 技术深度融合，为用户提供自动摘要生成、智能分类标签、全文搜索等高级功能。

无论是追踪技术博客、新闻资讯，还是管理大量信息源，FeedMind 都能帮助你高效地获取和消化信息。零核心依赖的设计理念让安装和部署变得极其简单，而模块化的架构则允许你按需启用功能。

### ✨ 核心特性

- 📡 **RSS/Atom 源订阅管理** — 支持添加、删除、分组，以及 OPML 格式的导入导出
- 🕷️ **文章自动抓取与解析** — 兼容 RSS 2.0 和 Atom 协议，自动提取文章内容
- 🤖 **AI 智能摘要生成** — 支持 OpenAI GPT-4o-mini、Anthropic Claude、本地 LLM（Ollama）
- 🏷️ **AI 自动分类与标签提取** — 智能识别文章主题，自动归类和打标签
- 🔍 **全文搜索** — 基于 SQLite FTS5 引擎，毫秒级全文检索
- 🖥️ **Rich TUI 终端阅读界面** — 三栏布局，纯键盘导航，沉浸式阅读体验
- 🌐 **Flask Web 阅读界面** — 响应式设计，REST API，随时随地阅读
- ⭐ **文章收藏与标记已读** — 轻松管理阅读状态，收藏重要文章
- ⏰ **定时自动刷新** — 后台自动拉取最新文章，无需手动操作
- 🪶 **零核心依赖** — 功能模块可选安装，保持核心轻量

---

## 📸 截图展示

> 📌 **注意：** 截图正在制作中，以下为功能预览说明。

### TUI 终端界面

```
┌─────────────────────────────────────────────────────────────┐
│  FeedMind v1.0.0                    [?] 帮助  [q] 退出      │
├──────────┬──────────────────────┬───────────────────────────┤
│ 📂 科技   │ 📰 标题列表          │ 📄 文章内容               │
│          │                      │                           │
│  RSS源1   │  ▸ 文章标题一         │  文章标题一               │
│  RSS源2   │    文章标题二         │  来源: xxx | 2024-01-01   │
│  RSS源3   │    文章标题三         │                           │
│          │                      │  AI 摘要:                 │
│ ──────── │                      │  这是一篇关于...的文章...  │
│ 📂 新闻   │                      │                           │
│          │                      │  🏷️ 标签: AI, 技术       │
│  RSS源4   │                      │                           │
│  RSS源5   │                      │                           │
├──────────┴──────────────────────┴───────────────────────────┤
│ [j/k] 上下移动  [Enter] 查看  [s] 收藏  [r] 刷新  [/?] 帮助 │
└─────────────────────────────────────────────────────────────┘
```

### Web 界面

> 响应式设计，支持桌面端和移动端访问，提供 REST API 接口。

---

## 🚀 快速开始

### 环境要求

- Python 3.10 或更高版本
- pip 包管理器

### 安装

```bash
# 基础安装（仅核心功能）
pip install feedmind

# 完整安装（包含所有可选依赖）
pip install feedmind[all]

# 从源码安装（开发模式）
git clone https://github.com/gitstq/FeedMind.git
cd FeedMind
pip install -e ".[all]"
```

### AI 配置

FeedMind 支持多种 AI 提供商，通过环境变量进行配置：

```bash
# 使用 OpenAI
export FEEDMIND_AI_PROVIDER=openai
export OPENAI_API_KEY=sk-your-api-key-here

# 使用 Anthropic Claude
export FEEDMIND_AI_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# 使用本地 LLM（Ollama）
export FEEDMIND_AI_PROVIDER=local
export FEEDMIND_LOCAL_LLM_URL=http://localhost:11434
```

### 基本使用

```bash
# 添加一个 RSS 源
feedmind add https://example.com/feed.xml 科技

# 刷新所有源
feedmind refresh

# 启动 TUI 阅读界面
feedmind tui

# 启动 Web 服务
feedmind web
```

---

## 📚 详细使用指南

### CLI 命令参考

| 命令 | 说明 | 示例 |
|------|------|------|
| `feedmind add <url> [category]` | 添加 RSS 源 | `feedmind add https://rss.example.com 科技` |
| `feedmind remove <id>` | 删除指定源 | `feedmind remove 3` |
| `feedmind list` | 列出所有订阅源 | `feedmind list` |
| `feedmind refresh [source_id]` | 刷新文章（可指定源） | `feedmind refresh` 或 `feedmind refresh 1` |
| `feedmind search <query>` | 全文搜索文章 | `feedmind search 人工智能` |
| `feedmind tui` | 启动 TUI 终端界面 | `feedmind tui` |
| `feedmind web` | 启动 Web 服务 | `feedmind web` |
| `feedmind import <opml_file>` | 导入 OPML 文件 | `feedmind import subscriptions.opml` |
| `feedmind export <opml_file>` | 导出 OPML 文件 | `feedmind export backup.opml` |
| `feedmind stats` | 显示统计信息 | `feedmind stats` |
| `feedmind config` | 显示/修改配置 | `feedmind config` |
| `feedmind version` | 显示版本号 | `feedmind version` |

### TUI 终端操作

TUI 界面采用三栏布局设计，提供流畅的键盘导航体验：

**全局快捷键：**

| 按键 | 功能 |
|------|------|
| `q` | 退出程序 |
| `?` | 显示帮助信息 |
| `r` | 刷新当前内容 |
| `/` | 搜索文章 |
| `Tab` | 切换面板焦点 |

**文章列表操作：**

| 按键 | 功能 |
|------|------|
| `j` / `↓` | 下一篇文章 |
| `k` / `↑` | 上一篇文章 |
| `Enter` | 查看文章详情 |
| `s` | 收藏/取消收藏 |
| `m` | 标记已读/未读 |
| `d` | 删除文章 |
| `o` | 在浏览器中打开原文 |
| `G` | 跳转到列表底部 |
| `g` | 跳转到列表顶部 |

**源列表操作：**

| 按键 | 功能 |
|------|------ |
| `j` / `↓` | 下一个源 |
| `k` / `↑` | 上一个源 |
| `Enter` | 查看源下的文章 |
| `n` | 新建分组 |
| `Delete` | 删除源 |

### Web 界面

启动 Web 服务后，默认在 `http://localhost:5000` 提供访问：

```bash
# 启动 Web 服务（默认端口 5000）
feedmind web

# 指定端口
feedmind web --port 8080

# 指定主机地址
feedmind web --host 0.0.0.0
```

**REST API 端点：**

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/feeds` | 获取所有订阅源 |
| `POST` | `/api/feeds` | 添加订阅源 |
| `DELETE` | `/api/feeds/<id>` | 删除订阅源 |
| `GET` | `/api/articles` | 获取文章列表 |
| `GET` | `/api/articles/<id>` | 获取文章详情 |
| `PUT` | `/api/articles/<id>` | 更新文章状态 |
| `GET` | `/api/search?q=<query>` | 搜索文章 |
| `GET` | `/api/stats` | 获取统计数据 |
| `POST` | `/api/refresh` | 手动触发刷新 |

### AI 功能配置

FeedMind 的 AI 功能支持三种提供商，可根据需求灵活选择：

#### OpenAI 配置

```bash
export FEEDMIND_AI_PROVIDER=openai
export OPENAI_API_KEY=sk-your-api-key-here
```

支持的模型：`gpt-4o-mini`（默认）

#### Anthropic Claude 配置

```bash
export FEEDMIND_AI_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-your-api-key-here
```

支持的模型：`claude-3-haiku`（默认）

#### 本地 LLM 配置（Ollama）

```bash
export FEEDMIND_AI_PROVIDER=local
export FEEDMIND_LOCAL_LLM_URL=http://localhost:11434
```

使用 Ollama 时，请确保已安装并运行 Ollama 服务：

```bash
# 安装 Ollama（如果尚未安装）
curl -fsSL https://ollama.com/install.sh | sh

# 拉取推荐模型
ollama pull llama3
ollama pull qwen2
```

#### AI 功能说明

| 功能 | 说明 |
|------|------|
| 智能摘要 | 自动生成文章的精简摘要，快速了解文章核心内容 |
| 自动分类 | 根据文章内容自动归类到预设或自定义分类中 |
| 标签提取 | 智能提取文章关键词标签，便于搜索和筛选 |
| 批量处理 | 支持对历史文章进行批量 AI 分析 |

---

## 🏗️ 架构设计

FeedMind 采用模块化分层架构，核心层保持零外部依赖，功能层按需加载：

```
┌─────────────────────────────────────────────────┐
│                   用户界面层                      │
│              TUI (Rich) / Web (Flask)             │
├─────────────────────────────────────────────────┤
│                   服务层                         │
│         AI Service / Search Service               │
├─────────────────────────────────────────────────┤
│                   业务逻辑层                      │
│     Feed Manager / Article Processor             │
├─────────────────────────────────────────────────┤
│                   数据访问层                      │
│          SQLite / FTS5 / ORM                      │
├─────────────────────────────────────────────────┤
│                   基础设施层                      │
│       Config / Logger / Utils                    │
└─────────────────────────────────────────────────┘
```

### 模块说明

| 模块 | 说明 | 依赖 |
|------|------|------|
| `feedmind.core` | 核心引擎，RSS 解析与数据管理 | 无外部依赖 |
| `feedmind.db` | 数据库操作层，SQLite FTS5 | 无外部依赖 |
| `feedmind.ai` | AI 摘要、分类、标签服务 | openai / anthropic / httpx |
| `feedmind.tui` | 终端 TUI 界面 | rich, textual |
| `feedmind.web` | Web 界面与 REST API | flask |
| `feedmind.cli` | 命令行接口 | click |
| `feedmind.opml` | OPML 导入导出 | 无外部依赖 |
| `feedmind.search` | 全文搜索引擎 | 无外部依赖 |

---

## 📁 项目目录结构

```
FeedMind/
├── assets/
│   └── logo.jpg                 # 项目 Logo
├── docs/
│   ├── architecture.md           # 架构设计文档
│   ├── api-reference.md         # API 参考文档
│   └── configuration.md         # 配置指南
├── feedmind/
│   ├── __init__.py              # 包初始化
│   ├── cli.py                   # CLI 命令行入口
│   ├── config.py                # 配置管理
│   ├── core/
│   │   ├── __init__.py
│   │   ├── feed.py              # RSS 源管理
│   │   ├── article.py           # 文章处理
│   │   └── parser.py            # RSS/Atom 解析器
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py            # 数据模型
│   │   ├── database.py          # 数据库操作
│   │   └── migration.py         # 数据库迁移
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── base.py              # AI 提供商基类
│   │   ├── openai_provider.py   # OpenAI 实现
│   │   ├── anthropic_provider.py # Anthropic 实现
│   │   ├── local_provider.py    # 本地 LLM 实现
│   │   ├── summarizer.py        # 摘要生成器
│   │   └── classifier.py        # 分类与标签
│   ├── tui/
│   │   ├── __init__.py
│   │   ├── app.py               # TUI 主应用
│   │   ├── panels.py            # 面板组件
│   │   └── keybindings.py       # 键盘绑定
│   ├── web/
│   │   ├── __init__.py
│   │   ├── app.py               # Flask 应用
│   │   ├── routes.py            # 路由定义
│   │   ├── api.py               # REST API
│   │   └── templates/           # HTML 模板
│   │       ├── base.html
│   │       ├── index.html
│   │       └── article.html
│   ├── opml/
│   │   ├── __init__.py
│   │   ├── importer.py          # OPML 导入
│   │   └── exporter.py          # OPML 导出
│   └── search/
│       ├── __init__.py
│       └── engine.py            # FTS5 搜索引擎
├── tests/
│   ├── test_core.py
│   ├── test_db.py
│   ├── test_ai.py
│   ├── test_cli.py
│   └── test_web.py
├── .github/
│   └── workflows/
│       └── ci.yml              # CI/CD 配置
├── pyproject.toml               # 项目配置
├── setup.cfg                    # 安装配置
├── LICENSE                      # MIT 许可证
├── README.md                    # 简体中文说明（本文件）
├── README.zh-TW.md              # 繁体中文说明
└── README.en.md                 # 英文说明
```

---

## 📦 打包与部署

### PyPI 发布

```bash
# 安装构建工具
pip install build twine

# 构建
python -m build

# 发布到 PyPI
twine upload dist/*
```

### Docker 部署

```bash
# 构建镜像
docker build -t feedmind .

# 运行容器
docker run -d \
  -p 5000:5000 \
  -e FEEDMIND_AI_PROVIDER=openai \
  -e OPENAI_API_KEY=sk-your-key \
  -v feedmind_data:/data \
  feedmind
```

### 系统服务部署

使用 systemd 将 FeedMind 配置为系统服务：

```ini
[Unit]
Description=FeedMind RSS Reader
After=network.target

[Service]
Type=simple
User=feedmind
WorkingDirectory=/opt/feedmind
Environment=FEEDMIND_AI_PROVIDER=openai
Environment=OPENAI_API_KEY=sk-your-key
ExecStart=/opt/feedmind/venv/bin/feedmind web --host 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# 启用并启动服务
sudo systemctl enable feedmind
sudo systemctl start feedmind
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug 报告、改进文档，还是贡献代码。

### 贡献流程

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature-name`
3. 提交更改：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

### 开发环境搭建

```bash
git clone https://github.com/gitstq/FeedMind.git
cd FeedMind
python -m venv venv
source venv/bin/activate
pip install -e ".[dev,test]"
```

### 代码规范

- 遵循 PEP 8 代码风格
- 使用 `ruff` 进行代码检查和格式化
- 编写单元测试，确保测试覆盖率
- 提交信息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范

### 提交信息格式

```
<type>(<scope>): <subject>

类型说明：
- feat:     新功能
- fix:      Bug 修复
- docs:     文档更新
- style:    代码格式
- refactor: 代码重构
- test:     测试相关
- chore:    构建/工具链
```

---

## 📄 开源协议

本项目基于 [MIT License](https://github.com/gitstq/FeedMind/blob/main/LICENSE) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## ⭐ Star History

> 📊 Star 趋势图将在此处展示。

<a href="https://star-history.com/#gitstq/FeedMind&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date" />
 </picture>
</a>

---

<p align="center">
  由 <a href="https://github.com/gitstq">gitstq</a> 用 ❤️ 构建
</p>
