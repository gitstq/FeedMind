"""
Web 界面模块 - Web Interface Module

使用 Flask 提供 Web 服务，内嵌轻量 HTML/CSS/JS 模板。
支持响应式设计、API 接口和移动端访问。
"""

import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Flask 为可选依赖
try:
    from flask import Flask, request, jsonify, redirect
    HAS_FLASK = True
except ImportError:
    HAS_FLASK = False


# ==================== 内嵌 HTML/CSS/JS 模板 ====================

# 基础 CSS 样式
BASE_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: #f5f5f5;
    color: #333;
    line-height: 1.6;
}
.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}
header {
    background: #2c3e50;
    color: white;
    padding: 15px 20px;
    position: sticky;
    top: 0;
    z-index: 100;
}
header h1 {
    font-size: 1.5em;
    display: inline;
}
header .stats {
    float: right;
    font-size: 0.9em;
    opacity: 0.8;
}
nav {
    background: #34495e;
    padding: 10px 20px;
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}
nav a {
    color: #ecf0f1;
    text-decoration: none;
    padding: 5px 15px;
    border-radius: 4px;
    font-size: 0.9em;
}
nav a:hover, nav a.active {
    background: #3498db;
}
.search-box {
    margin-left: auto;
    display: flex;
}
.search-box input {
    padding: 6px 12px;
    border: none;
    border-radius: 4px 0 0 4px;
    font-size: 0.9em;
    width: 200px;
}
.search-box button {
    padding: 6px 12px;
    border: none;
    background: #3498db;
    color: white;
    border-radius: 0 4px 4px 0;
    cursor: pointer;
}
.card {
    background: white;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 15px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    transition: box-shadow 0.2s;
}
.card:hover {
    box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}
.card h2 {
    font-size: 1.2em;
    margin-bottom: 8px;
}
.card h2 a {
    color: #2c3e50;
    text-decoration: none;
}
.card h2 a:hover {
    color: #3498db;
}
.card .meta {
    color: #7f8c8d;
    font-size: 0.85em;
    margin-bottom: 10px;
}
.card .summary {
    color: #555;
    font-size: 0.95em;
}
.card .tags {
    margin-top: 10px;
}
.card .tags span {
    display: inline-block;
    background: #e8f4f8;
    color: #2980b9;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.8em;
    margin-right: 5px;
}
.card .ai-summary {
    background: #fef9e7;
    border-left: 3px solid #f39c12;
    padding: 10px 15px;
    margin: 10px 0;
    border-radius: 0 4px 4px 0;
    font-size: 0.9em;
}
.card .actions {
    margin-top: 10px;
    display: flex;
    gap: 10px;
}
.card .actions button, .card .actions a {
    padding: 4px 12px;
    border: 1px solid #ddd;
    border-radius: 4px;
    background: white;
    cursor: pointer;
    font-size: 0.85em;
    text-decoration: none;
    color: #555;
}
.card .actions button:hover, .card .actions a:hover {
    background: #f0f0f0;
}
.unread-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    background: #3498db;
    border-radius: 50%;
    margin-right: 5px;
}
.star-btn.starred {
    color: #f39c12;
}
.pagination {
    text-align: center;
    padding: 20px;
}
.pagination a {
    display: inline-block;
    padding: 8px 16px;
    margin: 0 5px;
    background: white;
    border: 1px solid #ddd;
    border-radius: 4px;
    text-decoration: none;
    color: #333;
}
.pagination a:hover, .pagination a.active {
    background: #3498db;
    color: white;
    border-color: #3498db;
}
.feed-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 15px;
}
.feed-item {
    background: white;
    border-radius: 8px;
    padding: 15px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.feed-item h3 {
    font-size: 1em;
    margin-bottom: 5px;
}
.feed-item .badge {
    display: inline-block;
    background: #3498db;
    color: white;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 0.8em;
    margin-left: 5px;
}
.article-content {
    font-size: 1em;
    line-height: 1.8;
    color: #333;
}
.article-content p {
    margin-bottom: 15px;
}
footer {
    text-align: center;
    padding: 20px;
    color: #7f8c8d;
    font-size: 0.85em;
}
@media (max-width: 768px) {
    .container { padding: 10px; }
    .search-box input { width: 120px; }
    nav { flex-wrap: wrap; }
    .feed-list { grid-template-columns: 1fr; }
}
"""

# 基础页面模板
BASE_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - FeedMind</title>
    <style>{css}</style>
</head>
<body>
    <header>
        <h1><a href="/" style="color:white;text-decoration:none;">FeedMind</a></h1>
        <span class="stats">{stats}</span>
    </header>
    <nav>
        <a href="/" class="{active_home}">全部文章</a>
        <a href="/feeds" class="{active_feeds}">订阅源</a>
        <a href="/starred" class="{active_starred}">收藏</a>
        <form class="search-box" action="/search" method="get">
            <input type="text" name="q" placeholder="搜索文章..." value="{search_query}">
            <button type="submit">搜索</button>
        </form>
    </nav>
    <div class="container">
        {content}
    </div>
    <footer>
        FeedMind v1.0.0 - AI 驱动 RSS 智能阅读引擎
    </footer>
</body>
</html>"""


def _render_page(
    title: str = "FeedMind",
    stats: str = "",
    content: str = "",
    active_home: str = "",
    active_feeds: str = "",
    active_starred: str = "",
    search_query: str = "",
) -> str:
    """渲染 HTML 页面

    Args:
        title: 页面标题
        stats: 统计信息文本
        content: 页面内容 HTML
        active_home: 首页激活状态
        active_feeds: 源列表激活状态
        active_starred: 收藏激活状态
        search_query: 搜索关键词

    Returns:
        完整的 HTML 页面
    """
    return BASE_TEMPLATE.format(
        title=title,
        css=BASE_CSS,
        stats=stats,
        content=content,
        active_home=active_home,
        active_feeds=active_feeds,
        active_starred=active_starred,
        search_query=search_query,
    )


def _article_card_html(article: dict) -> str:
    """生成文章卡片 HTML

    Args:
        article: 文章数据字典

    Returns:
        HTML 字符串
    """
    title = article.get("title", "无标题")
    url = article.get("url", "#")
    author = article.get("author", "")
    published = article.get("published_at", "")[:16]
    feed_title = article.get("feed_title", "")
    summary = article.get("summary", "")[:200]
    ai_summary = article.get("ai_summary", "")
    ai_tags = article.get("ai_tags", "")
    is_read = article.get("is_read", 0)
    is_starred = article.get("is_starred", 0)
    article_id = article.get("id", "")

    # 未读标记
    unread_dot = '<span class="unread-dot"></span>' if not is_read else ""

    # 收藏标记
    star_class = "starred" if is_starred else ""
    star_text = "已收藏" if is_starred else "收藏"

    # AI 摘要
    ai_html = ""
    if ai_summary:
        ai_html = f'<div class="ai-summary"><strong>AI 摘要:</strong> {ai_summary[:200]}</div>'

    # 标签
    tags_html = ""
    if ai_tags:
        tags = [f'<span>{t.strip()}</span>' for t in ai_tags.split(",") if t.strip()]
        if tags:
            tags_html = f'<div class="tags">{"".join(tags)}</div>'

    return f"""
    <div class="card">
        <h2>{unread_dot}<a href="/article/{article_id}" target="_blank">{title}</a></h2>
        <div class="meta">
            {author} | {published} | 来源: {feed_title}
        </div>
        {ai_html}
        <div class="summary">{summary}...</div>
        {tags_html}
        <div class="actions">
            <a href="/article/{article_id}">阅读全文</a>
            <button class="star-btn {star_class}" onclick="toggleStar({article_id})">{star_text}</button>
            <button onclick="markRead({article_id})">标记已读</button>
        </div>
    </div>"""


def _pagination_html(page: int, total: int, per_page: int, base_url: str = "/") -> str:
    """生成分页 HTML

    Args:
        page: 当前页码
        total: 总数
        per_page: 每页数量
        base_url: 基础 URL

    Returns:
        分页 HTML 字符串
    """
    pages = (total + per_page - 1) // per_page
    if pages <= 1:
        return ""

    links = []
    for p in range(max(0, page - 2), min(pages, page + 3)):
        active = "active" if p == page else ""
        links.append(f'<a href="{base_url}?page={p}" class="{active}">{p + 1}</a>')

    if page > 0:
        links.insert(0, f'<a href="{base_url}?page={page - 1}">&laquo;</a>')
    if page < pages - 1:
        links.append(f'<a href="{base_url}?page={page + 1}">&raquo;</a>')

    return f'<div class="pagination">{"".join(links)}</div>'


class WebApp:
    """FeedMind Web 应用

    提供 Web 界面和 REST API。
    """

    def __init__(self, reader, host: str = "127.0.0.1", port: int = 8080, debug: bool = False) -> None:
        """初始化 Web 应用

        Args:
            reader: Reader 引擎实例
            host: 绑定地址
            port: 端口号
            debug: 调试模式
        """
        if not HAS_FLASK:
            raise ImportError(
                "Web 界面需要 Flask 库。请安装: pip install flask"
            )

        self.reader = reader
        self.host = host
        self.port = port
        self.debug = debug
        self.app = self._create_app()

    def _create_app(self) -> "Flask":
        """创建 Flask 应用并注册路由

        Returns:
            Flask 应用实例
        """
        app = Flask(__name__)
        app.config["JSON_AS_ASCII"] = False  # 支持中文 JSON

        reader = self.reader

        # ===== 页面路由 =====

        @app.route("/")
        def index():
            """首页 - 文章列表"""
            page = request.args.get("page", 0, type=int)
            per_page = 20

            articles = reader.articles.list_articles(
                limit=per_page, offset=page * per_page
            )
            stats = reader.stats.get_global_stats()

            stats_text = (
                f"未读: {stats['unread_articles']} | "
                f"源: {stats['total_feeds']} | "
                f"文章: {stats['total_articles']}"
            )

            content = ""
            for article in articles:
                content += _article_card_html(article)

            content += _pagination_html(page, stats["total_articles"], per_page, "/")

            if not articles:
                content = '<div class="card"><p style="text-align:center;color:#999;">暂无文章，请添加订阅源。</p></div>'

            return _render_page(
                title="FeedMind",
                stats=stats_text,
                content=content,
                active_home="active",
            )

        @app.route("/feeds")
        def feeds_page():
            """订阅源列表页"""
            feeds = reader.feeds.list_feeds()
            stats = reader.stats.get_global_stats()

            stats_text = f"源: {stats['total_feeds']} | 文章: {stats['total_articles']}"

            content = '<div class="feed-list">'
            for feed in feeds:
                title = feed.get("title", "未知源")
                unread = feed.get("unread_count", 0)
                feed_id = feed.get("id", "")
                category = feed.get("category", "")
                desc = feed.get("description", "")[:100]

                content += f"""
                <div class="feed-item">
                    <h3>
                        <a href="/feed/{feed_id}">{title}</a>
                        <span class="badge">{unread} 未读</span>
                    </h3>
                    <div style="color:#7f8c8d;font-size:0.85em;">
                        {category} | {desc}
                    </div>
                </div>"""
            content += "</div>"

            if not feeds:
                content = '<div class="card"><p style="text-align:center;color:#999;">暂无订阅源。</p></div>'

            return _render_page(
                title="订阅源",
                stats=stats_text,
                content=content,
                active_feeds="active",
            )

        @app.route("/feed/<int:feed_id>")
        def feed_articles(feed_id):
            """按源浏览文章"""
            page = request.args.get("page", 0, type=int)
            per_page = 20

            feed = reader.feeds.get_feed(feed_id)
            if not feed:
                return _render_page(title="未找到", content='<div class="card"><p>未找到该订阅源。</p></div>')

            articles = reader.articles.list_articles(
                feed_id=feed_id, limit=per_page, offset=page * per_page
            )
            total = reader.db.get_article_count(feed_id)

            stats_text = f"源: {feed['title']} | 文章: {total}"

            content = ""
            for article in articles:
                content += _article_card_html(article)
            content += _pagination_html(page, total, per_page, f"/feed/{feed_id}")

            return _render_page(
                title=feed["title"],
                stats=stats_text,
                content=content,
            )

        @app.route("/article/<int:article_id>")
        def article_detail(article_id):
            """文章详情页"""
            article = reader.articles.get_article(article_id)
            if not article:
                return _render_page(title="未找到", content='<div class="card"><p>未找到该文章。</p></div>')

            # 标记为已读
            reader.articles.mark_read(article_id, True)

            title = article.get("title", "无标题")
            author = article.get("author", "")
            published = article.get("published_at", "")
            feed_title = article.get("feed_title", "")
            content_text = article.get("content", "") or article.get("summary", "")
            ai_summary = article.get("ai_summary", "")
            ai_tags = article.get("ai_tags", "")
            url = article.get("url", "#")

            # AI 摘要
            ai_html = ""
            if ai_summary:
                ai_html = f'<div class="ai-summary"><strong>AI 摘要:</strong> {ai_summary}</div>'

            # 标签
            tags_html = ""
            if ai_tags:
                tags = [f'<span>{t.strip()}</span>' for t in ai_tags.split(",") if t.strip()]
                if tags:
                    tags_html = f'<div class="tags">{"".join(tags)}</div>'

            # 正文（将换行转为段落）
            paragraphs = content_text.split("\n\n")
            content_html = "".join(
                f"<p>{p.strip()}</p>" for p in paragraphs if p.strip()
            )

            detail_html = f"""
            <div class="card">
                <h2>{title}</h2>
                <div class="meta">
                    {author} | {published} | 来源: {feed_title}
                </div>
                {ai_html}
                {tags_html}
                <div class="article-content">
                    {content_html}
                </div>
                <div class="actions" style="margin-top:20px;">
                    <a href="{url}" target="_blank">访问原文</a>
                    <button onclick="toggleStar({article_id})">收藏</button>
                </div>
            </div>"""

            return _render_page(title=title, content=detail_html)

        @app.route("/starred")
        def starred_page():
            """收藏文章页"""
            page = request.args.get("page", 0, type=int)
            per_page = 20

            articles = reader.articles.list_articles(
                is_starred=True, limit=per_page, offset=page * per_page
            )
            stats = reader.stats.get_global_stats()

            stats_text = f"收藏: {stats['starred_articles']}"

            content = ""
            for article in articles:
                content += _article_card_html(article)

            if not articles:
                content = '<div class="card"><p style="text-align:center;color:#999;">暂无收藏文章。</p></div>'

            return _render_page(
                title="收藏",
                stats=stats_text,
                content=content,
                active_starred="active",
            )

        @app.route("/search")
        def search_page():
            """搜索结果页"""
            query = request.args.get("q", "").strip()
            page = request.args.get("page", 0, type=int)
            per_page = 20

            if not query:
                return _render_page(
                    title="搜索",
                    content='<div class="card"><p>请输入搜索关键词。</p></div>',
                    search_query="",
                )

            result = reader.search.search_with_count(query, limit=per_page, offset=page * per_page)
            articles = result.get("results", [])
            total = result.get("total", 0)

            stats_text = f"搜索: {query} ({total} 条结果)"

            content = ""
            for article in articles:
                content += _article_card_html(article)
            content += _pagination_html(page, total, per_page, f"/search?q={query}")

            if not articles:
                content = '<div class="card"><p style="text-align:center;color:#999;">未找到匹配的文章。</p></div>'

            return _render_page(
                title=f"搜索: {query}",
                stats=stats_text,
                content=content,
                search_query=query,
            )

        # ===== API 路由 =====

        @app.route("/api/feeds", methods=["GET"])
        def api_feeds():
            """API: 获取订阅源列表"""
            feeds = reader.feeds.list_feeds()
            return jsonify({"success": True, "feeds": feeds})

        @app.route("/api/articles", methods=["GET"])
        def api_articles():
            """API: 获取文章列表"""
            feed_id = request.args.get("feed_id", type=int)
            is_read = request.args.get("is_read", type=str)
            is_starred = request.args.get("is_starred", type=str)
            limit = request.args.get("limit", 50, type=int)
            offset = request.args.get("offset", 0, type=int)

            # 解析布尔参数
            read_filter = None
            if is_read is not None:
                read_filter = is_read.lower() == "true"

            star_filter = None
            if is_starred is not None:
                star_filter = is_starred.lower() == "true"

            articles = reader.articles.list_articles(
                feed_id=feed_id,
                is_read=read_filter,
                is_starred=star_filter,
                limit=limit,
                offset=offset,
            )
            return jsonify({"success": True, "articles": articles})

        @app.route("/api/feeds/add", methods=["POST"])
        def api_add_feed():
            """API: 添加订阅源"""
            data = request.get_json(silent=True) or {}
            url = data.get("url", "").strip()
            category = data.get("category", "").strip()

            if not url:
                return jsonify({"success": False, "message": "URL 不能为空"})

            result = reader.feeds.add_feed(url, category)
            return jsonify(result)

        @app.route("/api/refresh", methods=["POST"])
        def api_refresh():
            """API: 触发刷新"""
            data = request.get_json(silent=True) or {}
            feed_id = data.get("feed_id")

            if feed_id:
                result = reader.refresh.refresh_feed(feed_id)
            else:
                result = reader.refresh.refresh_all()

            return jsonify(result)

        @app.route("/api/article/<int:article_id>/read", methods=["POST"])
        def api_mark_read(article_id):
            """API: 标记文章已读"""
            data = request.get_json(silent=True) or {}
            is_read = data.get("is_read", True)
            success = reader.articles.mark_read(article_id, is_read)
            return jsonify({"success": success})

        @app.route("/api/article/<int:article_id>/star", methods=["POST"])
        def api_toggle_star(article_id):
            """API: 切换文章收藏"""
            state = reader.articles.toggle_star(article_id)
            return jsonify({"success": state is not None, "is_starred": state})

        @app.route("/api/stats", methods=["GET"])
        def api_stats():
            """API: 获取统计信息"""
            stats = reader.stats.get_global_stats()
            return jsonify({"success": True, "stats": stats})

        return app

    def run(self) -> None:
        """启动 Web 服务"""
        logger.info(
            "Web 服务启动: http://%s:%d", self.host, self.port
        )
        self.app.run(
            host=self.host,
            port=self.port,
            debug=self.debug,
        )


def run_web(reader, host: str = "127.0.0.1", port: int = 8080, debug: bool = False) -> None:
    """启动 Web 服务的便捷函数

    Args:
        reader: Reader 引擎实例
        host: 绑定地址
        port: 端口号
        debug: 调试模式
    """
    app = WebApp(reader, host=host, port=port, debug=debug)
    app.run()
