<p align="center">
  <img src="assets/logo.jpg" alt="FeedMind Logo" width="128" height="128">
</p>

<h1 align="center">FeedMind</h1>

<p align="center">
  <strong>Lightweight AI-Powered RSS Intelligent Reading Engine</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/FeedMind/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%2B-green.svg" alt="Python 3.10+"></a>
  <a href="https://github.com/gitstq/FeedMind/releases"><img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="Version: v1.0.0"></a>
</p>

<p align="center">
  English | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.md">简体中文</a>
</p>

---

## 📖 About

**FeedMind** is a lightweight, AI-powered RSS intelligent reading engine. It deeply integrates traditional RSS reading experiences with cutting-edge AI technologies, providing users with advanced features such as automatic summary generation, intelligent classification and tagging, and full-text search.

Whether you are tracking tech blogs, news feeds, or managing a large number of information sources, FeedMind helps you efficiently acquire and digest information. The zero-core-dependency design philosophy makes installation and deployment extremely simple, while the modular architecture allows you to enable features on demand.

### ✨ Key Features

- 📡 **RSS/Atom Feed Subscription Management** — Add, remove, group feeds, and import/export in OPML format
- 🕷️ **Automatic Article Fetching & Parsing** — Compatible with RSS 2.0 and Atom protocols, automatic content extraction
- 🤖 **AI-Powered Summary Generation** — Supports OpenAI GPT-4o-mini, Anthropic Claude, and local LLMs (Ollama)
- 🏷️ **AI Auto-Classification & Tag Extraction** — Intelligently identifies article topics, auto-categorizes and tags
- 🔍 **Full-Text Search** — Powered by SQLite FTS5 engine, millisecond-level full-text retrieval
- 🖥️ **Rich TUI Terminal Reading Interface** — Three-column layout, pure keyboard navigation, immersive reading experience
- 🌐 **Flask Web Reading Interface** — Responsive design, REST API, read anywhere anytime
- ⭐ **Article Bookmarking & Read Status** — Easily manage reading status, bookmark important articles
- ⏰ **Scheduled Auto-Refresh** — Automatically fetch latest articles in the background, no manual intervention needed
- 🪶 **Zero Core Dependencies** — Feature modules are optionally installed, keeping the core lightweight

---

## 📸 Screenshots

> 📌 **Note:** Screenshots are being prepared. Below is a feature preview description.

### TUI Terminal Interface

```
┌─────────────────────────────────────────────────────────────┐
│  FeedMind v1.0.0                    [?] Help  [q] Quit       │
├──────────┬──────────────────────┬───────────────────────────┤
│ 📂 Tech   │ 📰 Article List      │ 📄 Article Content        │
│          │                      │                           │
│  Feed 1  │  ▸ Article Title One  │  Article Title One        │
│  Feed 2  │    Article Title Two  │  Source: xxx | 2024-01-01 │
│  Feed 3  │    Article Title Three│                           │
│          │                      │  AI Summary:              │
│ ──────── │                      │  This is an article about.│
│ 📂 News   │                      │                           │
│          │                      │  🏷️ Tags: AI, Tech        │
│  Feed 4  │                      │                           │
│  Feed 5  │                      │                           │
├──────────┴──────────────────────┴───────────────────────────┤
│ [j/k] Navigate  [Enter] View  [s] Bookmark  [r] Refresh    │
└─────────────────────────────────────────────────────────────┘
```

### Web Interface

> Responsive design supporting both desktop and mobile access, with REST API endpoints.

---

## 🚀 Quick Start

### Requirements

- Python 3.10 or higher
- pip package manager

### Installation

```bash
# Basic installation (core features only)
pip install feedmind

# Full installation (with all optional dependencies)
pip install feedmind[all]

# Install from source (development mode)
git clone https://github.com/gitstq/FeedMind.git
cd FeedMind
pip install -e ".[all]"
```

### AI Configuration

FeedMind supports multiple AI providers, configured via environment variables:

```bash
# Use OpenAI
export FEEDMIND_AI_PROVIDER=openai
export OPENAI_API_KEY=sk-your-api-key-here

# Use Anthropic Claude
export FEEDMIND_AI_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# Use Local LLM (Ollama)
export FEEDMIND_AI_PROVIDER=local
export FEEDMIND_LOCAL_LLM_URL=http://localhost:11434
```

### Basic Usage

```bash
# Add an RSS feed
feedmind add https://example.com/feed.xml tech

# Refresh all feeds
feedmind refresh

# Launch TUI reading interface
feedmind tui

# Launch Web service
feedmind web
```

---

## 📚 Detailed Usage Guide

### CLI Command Reference

| Command | Description | Example |
|---------|-------------|---------|
| `feedmind add <url> [category]` | Add an RSS feed | `feedmind add https://rss.example.com tech` |
| `feedmind remove <id>` | Remove a feed | `feedmind remove 3` |
| `feedmind list` | List all subscribed feeds | `feedmind list` |
| `feedmind refresh [source_id]` | Refresh articles (optionally specify feed) | `feedmind refresh` or `feedmind refresh 1` |
| `feedmind search <query>` | Full-text search articles | `feedmind search artificial intelligence` |
| `feedmind tui` | Launch TUI terminal interface | `feedmind tui` |
| `feedmind web` | Launch Web service | `feedmind web` |
| `feedmind import <opml_file>` | Import OPML file | `feedmind import subscriptions.opml` |
| `feedmind export <opml_file>` | Export OPML file | `feedmind export backup.opml` |
| `feedmind stats` | Display statistics | `feedmind stats` |
| `feedmind config` | Show/modify configuration | `feedmind config` |
| `feedmind version` | Display version number | `feedmind version` |

### TUI Terminal Operations

The TUI interface features a three-column layout design with smooth keyboard navigation:

**Global Shortcuts:**

| Key | Action |
|-----|--------|
| `q` | Quit the program |
| `?` | Show help information |
| `r` | Refresh current content |
| `/` | Search articles |
| `Tab` | Switch panel focus |

**Article List Operations:**

| Key | Action |
|-----|--------|
| `j` / `↓` | Next article |
| `k` / `↑` | Previous article |
| `Enter` | View article details |
| `s` | Toggle bookmark |
| `m` | Toggle read status |
| `d` | Delete article |
| `o` | Open original in browser |
| `G` | Jump to bottom of list |
| `g` | Jump to top of list |

**Feed List Operations:**

| Key | Action |
|-----|--------|
| `j` / `↓` | Next feed |
| `k` / `↑` | Previous feed |
| `Enter` | View articles under feed |
| `n` | Create new group |
| `Delete` | Remove feed |

### Web Interface

After launching the Web service, it is accessible by default at `http://localhost:5000`:

```bash
# Launch Web service (default port 5000)
feedmind web

# Specify port
feedmind web --port 8080

# Specify host address
feedmind web --host 0.0.0.0
```

**REST API Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/feeds` | Get all subscribed feeds |
| `POST` | `/api/feeds` | Add a new feed |
| `DELETE` | `/api/feeds/<id>` | Delete a feed |
| `GET` | `/api/articles` | Get article list |
| `GET` | `/api/articles/<id>` | Get article details |
| `PUT` | `/api/articles/<id>` | Update article status |
| `GET` | `/api/search?q=<query>` | Search articles |
| `GET` | `/api/stats` | Get statistics |
| `POST` | `/api/refresh` | Manually trigger refresh |

### AI Feature Configuration

FeedMind's AI features support three providers, giving you the flexibility to choose based on your needs:

#### OpenAI Configuration

```bash
export FEEDMIND_AI_PROVIDER=openai
export OPENAI_API_KEY=sk-your-api-key-here
```

Supported models: `gpt-4o-mini` (default)

#### Anthropic Claude Configuration

```bash
export FEEDMIND_AI_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-your-api-key-here
```

Supported models: `claude-3-haiku` (default)

#### Local LLM Configuration (Ollama)

```bash
export FEEDMIND_AI_PROVIDER=local
export FEEDMIND_LOCAL_LLM_URL=http://localhost:11434
```

When using Ollama, make sure it is installed and running:

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.com/install.sh | sh

# Pull recommended models
ollama pull llama3
ollama pull qwen2
```

#### AI Feature Overview

| Feature | Description |
|---------|-------------|
| Smart Summary | Automatically generates concise article summaries for quick understanding of core content |
| Auto Classification | Automatically categorizes articles into preset or custom categories based on content |
| Tag Extraction | Intelligently extracts article keyword tags for easy searching and filtering |
| Batch Processing | Supports batch AI analysis of historical articles |

---

## 🏗️ Architecture

FeedMind adopts a modular layered architecture where the core layer maintains zero external dependencies and feature layers are loaded on demand:

```
┌─────────────────────────────────────────────────┐
│                  Presentation Layer               │
│              TUI (Rich) / Web (Flask)             │
├─────────────────────────────────────────────────┤
│                   Service Layer                   │
│         AI Service / Search Service               │
├─────────────────────────────────────────────────┤
│                  Business Logic Layer             │
│     Feed Manager / Article Processor             │
├─────────────────────────────────────────────────┤
│                  Data Access Layer                │
│          SQLite / FTS5 / ORM                      │
├─────────────────────────────────────────────────┤
│                  Infrastructure Layer             │
│       Config / Logger / Utils                    │
└─────────────────────────────────────────────────┘
```

### Module Overview

| Module | Description | Dependencies |
|--------|-------------|--------------|
| `feedmind.core` | Core engine, RSS parsing and data management | No external dependencies |
| `feedmind.db` | Database operations layer, SQLite FTS5 | No external dependencies |
| `feedmind.ai` | AI summary, classification, and tagging services | openai / anthropic / httpx |
| `feedmind.tui` | Terminal TUI interface | rich, textual |
| `feedmind.web` | Web interface and REST API | flask |
| `feedmind.cli` | Command-line interface | click |
| `feedmind.opml` | OPML import and export | No external dependencies |
| `feedmind.search` | Full-text search engine | No external dependencies |

---

## 📁 Project Structure

```
FeedMind/
├── assets/
│   └── logo.jpg                 # Project Logo
├── docs/
│   ├── architecture.md           # Architecture design document
│   ├── api-reference.md         # API reference document
│   └── configuration.md         # Configuration guide
├── feedmind/
│   ├── __init__.py              # Package initialization
│   ├── cli.py                   # CLI command entry point
│   ├── config.py                # Configuration management
│   ├── core/
│   │   ├── __init__.py
│   │   ├── feed.py              # RSS feed management
│   │   ├── article.py           # Article processing
│   │   └── parser.py            # RSS/Atom parser
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py            # Data models
│   │   ├── database.py          # Database operations
│   │   └── migration.py         # Database migration
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── base.py              # AI provider base class
│   │   ├── openai_provider.py   # OpenAI implementation
│   │   ├── anthropic_provider.py # Anthropic implementation
│   │   ├── local_provider.py    # Local LLM implementation
│   │   ├── summarizer.py        # Summary generator
│   │   └── classifier.py        # Classification and tagging
│   ├── tui/
│   │   ├── __init__.py
│   │   ├── app.py               # TUI main application
│   │   ├── panels.py            # Panel components
│   │   └── keybindings.py       # Keyboard bindings
│   ├── web/
│   │   ├── __init__.py
│   │   ├── app.py               # Flask application
│   │   ├── routes.py            # Route definitions
│   │   ├── api.py               # REST API
│   │   └── templates/           # HTML templates
│   │       ├── base.html
│   │       ├── index.html
│   │       └── article.html
│   ├── opml/
│   │   ├── __init__.py
│   │   ├── importer.py          # OPML import
│   │   └── exporter.py          # OPML export
│   └── search/
│       ├── __init__.py
│       └── engine.py            # FTS5 search engine
├── tests/
│   ├── test_core.py
│   ├── test_db.py
│   ├── test_ai.py
│   ├── test_cli.py
│   └── test_web.py
├── .github/
│   └── workflows/
│       └── ci.yml              # CI/CD configuration
├── pyproject.toml               # Project configuration
├── setup.cfg                    # Installation configuration
├── LICENSE                      # MIT License
├── README.md                    # Simplified Chinese (this file)
├── README.zh-TW.md              # Traditional Chinese
└── README.en.md                 # English documentation
```

---

## 📦 Packaging & Deployment

### PyPI Publishing

```bash
# Install build tools
pip install build twine

# Build
python -m build

# Publish to PyPI
twine upload dist/*
```

### Docker Deployment

```bash
# Build image
docker build -t feedmind .

# Run container
docker run -d \
  -p 5000:5000 \
  -e FEEDMIND_AI_PROVIDER=openai \
  -e OPENAI_API_KEY=sk-your-key \
  -v feedmind_data:/data \
  feedmind
```

### System Service Deployment

Configure FeedMind as a system service using systemd:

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
# Enable and start the service
sudo systemctl enable feedmind
sudo systemctl start feedmind
```

---

## 🤝 Contributing

We welcome and appreciate contributions of all kinds! Whether it is submitting bug reports, improving documentation, or contributing code.

### Contribution Workflow

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m 'feat: add your feature'`
4. Push the branch: `git push origin feature/your-feature-name`
5. Submit a **Pull Request**

### Development Setup

```bash
git clone https://github.com/gitstq/FeedMind.git
cd FeedMind
python -m venv venv
source venv/bin/activate
pip install -e ".[dev,test]"
```

### Code Standards

- Follow PEP 8 code style
- Use `ruff` for code linting and formatting
- Write unit tests and ensure test coverage
- Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification for commit messages

### Commit Message Format

```
<type>(<scope>): <subject>

Type descriptions:
- feat:     New feature
- fix:      Bug fix
- docs:     Documentation update
- style:    Code formatting
- refactor: Code refactoring
- test:     Test related
- chore:    Build/toolchain
```

---

## 📄 License

This project is open source under the [MIT License](https://github.com/gitstq/FeedMind/blob/main/LICENSE).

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

> 📊 Star trend chart will be displayed here.

<a href="https://star-history.com/#gitstq/FeedMind&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=gitstq/FeedMind&type=Date" />
 </picture>
</a>

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
