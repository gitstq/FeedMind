<p align="center">
  <img src="assets/logo.jpg" alt="FeedMind Logo" width="128" height="128">
</p>

<h1 align="center">FeedMind</h1>

<p align="center">
  <strong>輕量級 AI 驅動 RSS 智慧閱讀引擎</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/FeedMind/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%2B-green.svg" alt="Python 3.10+"></a>
  <a href="https://github.com/gitstq/FeedMind/releases"><img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="Version: v1.0.0"></a>
</p>

<p align="center">
  <a href="README.en.md">English</a> | 繁體中文 | <a href="README.md">简体中文</a>
</p>

---

## 📖 專案介紹

**FeedMind** 是一款輕量級、AI 驅動的 RSS 智慧閱讀引擎。它將傳統的 RSS 閱讀體驗與前沿 AI 技術深度融合，為使用者提供自動摘要生成、智慧分類標籤、全文搜尋等進階功能。

無論是追蹤技術部落格、新聞資訊，還是管理大量資訊源，FeedMind 都能幫助你高效地獲取和消化資訊。零核心依賴的設計理念讓安裝和部署變得極其簡單，而模組化的架構則允許你按需啟用功能。

### ✨ 核心特性

- 📡 **RSS/Atom 源訂閱管理** — 支援新增、刪除、分組，以及 OPML 格式的匯入匯出
- 🕷️ **文章自動抓取與解析** — 相容 RSS 2.0 和 Atom 協議，自動提取文章內容
- 🤖 **AI 智慧摘要生成** — 支援 OpenAI GPT-4o-mini、Anthropic Claude、本地 LLM（Ollama）
- 🏷️ **AI 自動分類與標籤提取** — 智慧識別文章主題，自動歸類和打標籤
- 🔍 **全文搜尋** — 基於 SQLite FTS5 引擎，毫秒級全文檢索
- 🖥️ **Rich TUI 終端閱讀介面** — 三欄佈局，純鍵盤導航，沉浸式閱讀體驗
- 🌐 **Flask Web 閱讀介面** — 響應式設計，REST API，隨時隨地閱讀
- ⭐ **文章收藏與標記已讀** — 輕鬆管理閱讀狀態，收藏重要文章
- ⏰ **定時自動重新整理** — 後台自動拉取最新文章，無需手動操作
- 🪶 **零核心依賴** — 功能模組可選安裝，保持核心輕量

---

## 📸 截圖展示

> 📌 **注意：** 截圖正在製作中，以下為功能預覽說明。

### TUI 終端介面

```
┌─────────────────────────────────────────────────────────────┐
│  FeedMind v1.0.0                    [?] 幫助  [q] 離開      │
├──────────┬──────────────────────┬───────────────────────────┤
│ 📂 科技   │ 📰 標題列表          │ 📄 文章內容               │
│          │                      │                           │
│  RSS源1   │  ▸ 文章標題一         │  文章標題一               │
│  RSS源2   │    文章標題二         │  來源: xxx | 2024-01-01   │
│  RSS源3   │    文章標題三         │                           │
│          │                      │  AI 摘要:                 │
│ ──────── │                      │  這是一篇關於...的文章...  │
│ 📂 新聞   │                      │                           │
│          │                      │  🏷️ 標籤: AI, 技術       │
│  RSS源4   │                      │                           │
│  RSS源5   │                      │                           │
├──────────┴──────────────────────┴───────────────────────────┤
│ [j/k] 上下移動  [Enter] 檢視  [s] 收藏  [r] 重新整理  [/?] 幫助 │
└─────────────────────────────────────────────────────────────┘
```

### Web 介面

> 響應式設計，支援桌面端和行動端訪問，提供 REST API 介面。

---

## 🚀 快速開始

### 環境要求

- Python 3.10 或更高版本
- pip 套件管理器

### 安裝

```bash
# 基礎安裝（僅核心功能）
pip install feedmind

# 完整安裝（包含所有可選依賴）
pip install feedmind[all]

# 從原始碼安裝（開發模式）
git clone https://github.com/gitstq/FeedMind.git
cd FeedMind
pip install -e ".[all]"
```

### AI 配置

FeedMind 支援多種 AI 提供商，透過環境變數進行配置：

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
# 新增一個 RSS 源
feedmind add https://example.com/feed.xml 科技

# 重新整理所有源
feedmind refresh

# 啟動 TUI 閱讀介面
feedmind tui

# 啟動 Web 服務
feedmind web
```

---

## 📚 詳細使用指南

### CLI 命令參考

| 命令 | 說明 | 範例 |
|------|------|------|
| `feedmind add <url> [category]` | 新增 RSS 源 | `feedmind add https://rss.example.com 科技` |
| `feedmind remove <id>` | 刪除指定源 | `feedmind remove 3` |
| `feedmind list` | 列出所有訂閱源 | `feedmind list` |
| `feedmind refresh [source_id]` | 重新整理文章（可指定源） | `feedmind refresh` 或 `feedmind refresh 1` |
| `feedmind search <query>` | 全文搜尋文章 | `feedmind search 人工智慧` |
| `feedmind tui` | 啟動 TUI 終端介面 | `feedmind tui` |
| `feedmind web` | 啟動 Web 服務 | `feedmind web` |
| `feedmind import <opml_file>` | 匯入 OPML 檔案 | `feedmind import subscriptions.opml` |
| `feedmind export <opml_file>` | 匯出 OPML 檔案 | `feedmind export backup.opml` |
| `feedmind stats` | 顯示統計資訊 | `feedmind stats` |
| `feedmind config` | 顯示/修改配置 | `feedmind config` |
| `feedmind version` | 顯示版本號 | `feedmind version` |

### TUI 終端操作

TUI 介面採用三欄佈局設計，提供流暢的鍵盤導航體驗：

**全域快捷鍵：**

| 按鍵 | 功能 |
|------|------|
| `q` | 離開程式 |
| `?` | 顯示幫助資訊 |
| `r` | 重新整理當前內容 |
| `/` | 搜尋文章 |
| `Tab` | 切換面板焦點 |

**文章列表操作：**

| 按鍵 | 功能 |
|------|------|
| `j` / `↓` | 下一篇文章 |
| `k` / `↑` | 上一篇文章 |
| `Enter` | 檢視文章詳情 |
| `s` | 收藏/取消收藏 |
| `m` | 標記已讀/未讀 |
| `d` | 刪除文章 |
| `o` | 在瀏覽器中開啟原文 |
| `G` | 跳轉到列表底部 |
| `g` | 跳轉到列表頂部 |

**源列表操作：**

| 按鍵 | 功能 |
|------|------ |
| `j` / `↓` | 下一個源 |
| `k` / `↑` | 上一個源 |
| `Enter` | 檢視源下的文章 |
| `n` | 新建分組 |
| `Delete` | 刪除源 |

### Web 介面

啟動 Web 服務後，預設在 `http://localhost:5000` 提供訪問：

```bash
# 啟動 Web 服務（預設連接埠 5000）
feedmind web

# 指定連接埠
feedmind web --port 8080

# 指定主機位址
feedmind web --host 0.0.0.0
```

**REST API 端點：**

| 方法 | 路徑 | 說明 |
|------|------|------|
| `GET` | `/api/feeds` | 取得所有訂閱源 |
| `POST` | `/api/feeds` | 新增訂閱源 |
| `DELETE` | `/api/feeds/<id>` | 刪除訂閱源 |
| `GET` | `/api/articles` | 取得文章列表 |
| `GET` | `/api/articles/<id>` | 取得文章詳情 |
| `PUT` | `/api/articles/<id>` | 更新文章狀態 |
| `GET` | `/api/search?q=<query>` | 搜尋文章 |
| `GET` | `/api/stats` | 取得統計資料 |
| `POST` | `/api/refresh` | 手動觸發重新整理 |

### AI 功能配置

FeedMind 的 AI 功能支援三種提供商，可根據需求靈活選擇：

#### OpenAI 配置

```bash
export FEEDMIND_AI_PROVIDER=openai
export OPENAI_API_KEY=sk-your-api-key-here
```

支援的模型：`gpt-4o-mini`（預設）

#### Anthropic Claude 配置

```bash
export FEEDMIND_AI_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-your-api-key-here
```

支援的模型：`claude-3-haiku`（預設）

#### 本地 LLM 配置（Ollama）

```bash
export FEEDMIND_AI_PROVIDER=local
export FEEDMIND_LOCAL_LLM_URL=http://localhost:11434
```

使用 Ollama 時，請確保已安裝並執行 Ollama 服務：

```bash
# 安裝 Ollama（如果尚未安裝）
curl -fsSL https://ollama.com/install.sh | sh

# 拉取推薦模型
ollama pull llama3
ollama pull qwen2
```

#### AI 功能說明

| 功能 | 說明 |
|------|------|
| 智慧摘要 | 自動生成文章的精簡摘要，快速了解文章核心內容 |
| 自動分類 | 根據文章內容自動歸類到預設或自訂分類中 |
| 標籤提取 | 智慧提取文章關鍵詞標籤，便於搜尋和篩選 |
| 批次處理 | 支援對歷史文章進行批次 AI 分析 |

---

## 🏗️ 架構設計

FeedMind 採用模組化分層架構，核心層保持零外部依賴，功能層按需載入：

```
┌─────────────────────────────────────────────────┐
│                   使用者介面層                    │
│              TUI (Rich) / Web (Flask)             │
├─────────────────────────────────────────────────┤
│                   服務層                         │
│         AI Service / Search Service               │
├─────────────────────────────────────────────────┤
│                   業務邏輯層                      │
│     Feed Manager / Article Processor             │
├─────────────────────────────────────────────────┤
│                   資料存取層                      │
│          SQLite / FTS5 / ORM                      │
├─────────────────────────────────────────────────┤
│                   基礎設施層                      │
│       Config / Logger / Utils                    │
└─────────────────────────────────────────────────┘
```

### 模組說明

| 模組 | 說明 | 依賴 |
|------|------|------|
| `feedmind.core` | 核心引擎，RSS 解析與資料管理 | 無外部依賴 |
| `feedmind.db` | 資料庫操作層，SQLite FTS5 | 無外部依賴 |
| `feedmind.ai` | AI 摘要、分類、標籤服務 | openai / anthropic / httpx |
| `feedmind.tui` | 終端 TUI 介面 | rich, textual |
| `feedmind.web` | Web 介面與 REST API | flask |
| `feedmind.cli` | 命令列介面 | click |
| `feedmind.opml` | OPML 匯入匯出 | 無外部依賴 |
| `feedmind.search` | 全文搜尋引擎 | 無外部依賴 |

---

## 📁 專案目錄結構

```
FeedMind/
├── assets/
│   └── logo.jpg                 # 專案 Logo
├── docs/
│   ├── architecture.md           # 架構設計文件
│   ├── api-reference.md         # API 參考文件
│   └── configuration.md         # 配置指南
├── feedmind/
│   ├── __init__.py              # 套件初始化
│   ├── cli.py                   # CLI 命令列入口
│   ├── config.py                # 配置管理
│   ├── core/
│   │   ├── __init__.py
│   │   ├── feed.py              # RSS 源管理
│   │   ├── article.py           # 文章處理
│   │   └── parser.py            # RSS/Atom 解析器
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py            # 資料模型
│   │   ├── database.py          # 資料庫操作
│   │   └── migration.py         # 資料庫遷移
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── base.py              # AI 提供商基類
│   │   ├── openai_provider.py   # OpenAI 實作
│   │   ├── anthropic_provider.py # Anthropic 實作
│   │   ├── local_provider.py    # 本地 LLM 實作
│   │   ├── summarizer.py        # 摘要生成器
│   │   └── classifier.py        # 分類與標籤
│   ├── tui/
│   │   ├── __init__.py
│   │   ├── app.py               # TUI 主應用
│   │   ├── panels.py            # 面板元件
│   │   └── keybindings.py       # 鍵盤綁定
│   ├── web/
│   │   ├── __init__.py
│   │   ├── app.py               # Flask 應用
│   │   ├── routes.py            # 路由定義
│   │   ├── api.py               # REST API
│   │   └── templates/           # HTML 模板
│   │       ├── base.html
│   │       ├── index.html
│   │       └── article.html
│   ├── opml/
│   │   ├── __init__.py
│   │   ├── importer.py          # OPML 匯入
│   │   └── exporter.py          # OPML 匯出
│   └── search/
│       ├── __init__.py
│       └── engine.py            # FTS5 搜尋引擎
├── tests/
│   ├── test_core.py
│   ├── test_db.py
│   ├── test_ai.py
│   ├── test_cli.py
│   └── test_web.py
├── .github/
│   └── workflows/
│       └── ci.yml              # CI/CD 配置
├── pyproject.toml               # 專案配置
├── setup.cfg                    # 安裝配置
├── LICENSE                      # MIT 授權條款
├── README.md                    # 簡體中文說明
├── README.zh-TW.md              # 繁體中文說明（本檔案）
└── README.en.md                 # 英文說明
```

---

## 📦 打包與部署

### PyPI 發布

```bash
# 安裝建置工具
pip install build twine

# 建置
python -m build

# 發布到 PyPI
twine upload dist/*
```

### Docker 部署

```bash
# 建置映像檔
docker build -t feedmind .

# 執行容器
docker run -d \
  -p 5000:5000 \
  -e FEEDMIND_AI_PROVIDER=openai \
  -e OPENAI_API_KEY=sk-your-key \
  -v feedmind_data:/data \
  feedmind
```

### 系統服務部署

使用 systemd 將 FeedMind 配置為系統服務：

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
# 啟用並啟動服務
sudo systemctl enable feedmind
sudo systemctl start feedmind
```

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug 報告、改進文件，還是貢獻程式碼。

### 貢獻流程

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/your-feature-name`
3. 提交變更：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

### 開發環境搭建

```bash
git clone https://github.com/gitstq/FeedMind.git
cd FeedMind
python -m venv venv
source venv/bin/activate
pip install -e ".[dev,test]"
```

### 程式碼規範

- 遵循 PEP 8 程式碼風格
- 使用 `ruff` 進行程式碼檢查和格式化
- 撰寫單元測試，確保測試覆蓋率
- 提交資訊遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範

### 提交資訊格式

```
<type>(<scope>): <subject>

類型說明：
- feat:     新功能
- fix:      Bug 修復
- docs:     文件更新
- style:    程式碼格式
- refactor: 程式碼重構
- test:     測試相關
- chore:    建置/工具鏈
```

---

## 📄 開源協議

本專案基於 [MIT License](https://github.com/gitstq/FeedMind/blob/main/LICENSE) 開源。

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

> 📊 Star 趨勢圖將在此處展示。

<a href="https://star-history.com/#gitstq/FeedMind&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date" />
 </picture>
</a>

---

<p align="center">
  由 <a href="https://github.com/gitstq">gitstq</a> 用 ❤️ 建構
</p>
