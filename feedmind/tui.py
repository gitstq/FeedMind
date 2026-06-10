"""
终端 TUI 界面模块 - Terminal User Interface Module

使用 Rich 库构建美观的终端界面，提供三栏布局的 RSS 阅读体验。
支持键盘快捷键操作、文章预览、搜索和状态栏显示。
"""

import sys
import threading
from typing import Optional

# Rich 库为可选依赖
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.columns import Columns
    from rich.layout import Layout
    from rich.prompt import Prompt
    from rich import box
    HAS_RICH = True
except ImportError:
    HAS_RICH = False


# 配色方案定义
THEMES = {
    "dark": {
        "title": "bold cyan",
        "feed": "bold blue",
        "unread": "bold white",
        "read": "dim",
        "starred": "bold yellow",
        "tag": "green",
        "summary": "italic",
        "status": "bold white on blue",
        "error": "bold red",
        "success": "bold green",
        "highlight": "bold magenta",
        "border": "blue",
    },
    "light": {
        "title": "bold dark_blue",
        "feed": "bold blue",
        "unread": "bold black",
        "read": "dim grey50",
        "starred": "bold yellow",
        "tag": "green",
        "summary": "italic",
        "status": "bold white on dark_blue",
        "error": "bold red",
        "success": "bold green",
        "highlight": "bold magenta",
        "border": "dark_blue",
    },
    "mono": {
        "title": "bold",
        "feed": "bold",
        "unread": "bold",
        "read": "",
        "starred": "bold",
        "tag": "",
        "summary": "",
        "status": "reverse",
        "error": "bold",
        "success": "bold",
        "highlight": "bold underline",
        "border": "",
    },
}


class TUI:
    """FeedMind 终端界面

    提供三栏布局的 RSS 阅读体验：
    - 左栏：订阅源列表
    - 中栏：文章列表
    - 右栏：文章预览

    支持的快捷键：
    - j/k 或 上下箭头：移动选择
    - Enter：打开/查看文章详情
    - s：收藏/取消收藏
    - r：标记已读/未读
    - n：跳转到下一个未读
    - /：搜索
    - a：添加订阅源
    - q：退出
    - h：帮助
    """

    def __init__(self, reader, theme: str = "dark") -> None:
        """初始化 TUI

        Args:
            reader: Reader 引擎实例
            theme: 配色方案名称
        """
        if not HAS_RICH:
            raise ImportError(
                "TUI 需要 Rich 库。请安装: pip install rich"
            )

        self.reader = reader
        self.console = Console()
        self.theme_name = theme
        self.theme = THEMES.get(theme, THEMES["dark"])

        # 状态变量
        self._running = True
        self._current_feed_idx = 0
        self._current_article_idx = 0
        self._show_all_feeds = True  # 是否显示"全部"选项
        self._feeds: list[dict] = []
        self._articles: list[dict] = []
        self._current_article: Optional[dict] = None
        self._search_query = ""
        self._page = 0
        self._page_size = reader.config.tui_page_size

    def run(self) -> None:
        """启动 TUI 主循环"""
        self._load_feeds()
        self._load_articles()

        self.console.clear()
        self._draw()

        while self._running:
            try:
                key = self._get_key()
                self._handle_key(key)
                self.console.clear()
                self._draw()
            except KeyboardInterrupt:
                self._running = False
                break

        self.console.print("\n[dim]FeedMind TUI 已退出。[/dim]")

    def _get_key(self) -> str:
        """获取用户按键输入

        Returns:
            按键字符
        """
        return Prompt.ask(
            "\n[bold cyan]命令[/bold cyan] (h=帮助, q=退出)",
            default="",
        ).strip().lower()

    def _handle_key(self, key: str) -> None:
        """处理用户按键

        Args:
            key: 按键字符
        """
        if not key:
            return

        if key == "q":
            self._running = False

        elif key == "h":
            self._show_help()

        elif key in ("j", "down"):
            self._move_down()

        elif key in ("k", "up"):
            self._move_up()

        elif key == "enter" or key == "o":
            self._open_article()

        elif key == "s":
            self._toggle_star()

        elif key == "r":
            self._toggle_read()

        elif key == "n":
            self._next_unread()

        elif key == "p":
            self._prev_page()

        elif key == "N":
            self._next_page()

        elif key.startswith("/"):
            self._do_search(key[1:].strip())

        elif key == "a":
            self._add_feed()

        elif key == "R":
            self._do_refresh()

        elif key == "m":
            self._mark_all_read()

        elif key.isdigit():
            idx = int(key) - 1
            if 0 <= idx < len(self._articles):
                self._current_article_idx = idx
                self._open_article()

    def _move_down(self) -> None:
        """向下移动选择"""
        if self._current_article_idx < len(self._articles) - 1:
            self._current_article_idx += 1
            self._update_current_article()

    def _move_up(self) -> None:
        """向上移动选择"""
        if self._current_article_idx > 0:
            self._current_article_idx -= 1
            self._update_current_article()

    def _next_unread(self) -> None:
        """跳转到下一个未读文章"""
        for i, article in enumerate(self._articles):
            if not article.get("is_read") and i > self._current_article_idx:
                self._current_article_idx = i
                self._update_current_article()
                return
        self.console.print("[dim]没有更多未读文章[/dim]")

    def _next_page(self) -> None:
        """下一页"""
        self._page += 1
        self._load_articles()

    def _prev_page(self) -> None:
        """上一页"""
        if self._page > 0:
            self._page -= 1
            self._load_articles()

    def _open_article(self) -> None:
        """打开当前选中的文章详情"""
        if not self._articles:
            return

        article = self._articles[self._current_article_idx]
        if not article:
            return

        # 标记为已读
        self.reader.articles.mark_read(article["id"], True)
        article["is_read"] = 1

        # 显示文章详情
        self._show_article_detail(article)

    def _toggle_star(self) -> None:
        """切换当前文章的收藏状态"""
        if not self._articles:
            return

        article = self._articles[self._current_article_idx]
        if not article:
            return

        new_state = self.reader.articles.toggle_star(article["id"])
        if new_state is not None:
            article["is_starred"] = 1 if new_state else 0
            state_text = "已收藏" if new_state else "已取消收藏"
            self.console.print(f"[yellow]{state_text}[/yellow]")

    def _toggle_read(self) -> None:
        """切换当前文章的已读状态"""
        if not self._articles:
            return

        article = self._articles[self._current_article_idx]
        if not article:
            return

        new_state = not article.get("is_read")
        self.reader.articles.mark_read(article["id"], new_state)
        article["is_read"] = 1 if new_state else 0
        state_text = "已读" if new_state else "未读"
        self.console.print(f"[green]{state_text}[/green]")

    def _do_search(self, query: str) -> None:
        """执行搜索

        Args:
            query: 搜索关键词
        """
        if not query:
            query = Prompt.ask("[bold]搜索关键词[/bold]").strip()
        if not query:
            return

        self._search_query = query
        self._page = 0
        self._current_article_idx = 0

        result = self.reader.search.search_with_count(query, limit=self._page_size)
        self._articles = result.get("results", [])
        self._update_current_article()

    def _add_feed(self) -> None:
        """添加新的订阅源"""
        url = Prompt.ask("[bold]输入 RSS 源 URL[/bold]").strip()
        if not url:
            return

        category = Prompt.ask("[bold]分类（可选）[/bold]", default="").strip()

        result = self.reader.feeds.add_feed(url, category)
        if result["success"]:
            self.console.print(f"[green]{result['message']}[/green]")
            self._load_feeds()
            self._load_articles()
        else:
            self.console.print(f"[red]{result['message']}[/red]")

    def _do_refresh(self) -> None:
        """刷新当前源或全部源"""
        if self._feeds and self._current_feed_idx < len(self._feeds):
            feed = self._feeds[self._current_feed_idx]
            if feed.get("id"):
                self.console.print(f"[cyan]正在刷新: {feed['title']}...[/cyan]")
                result = self.reader.refresh.refresh_feed(feed["id"])
                self.console.print(
                    f"[{'green' if result['success'] else 'red'}]"
                    f"{result['message']}[/]"
                )
            else:
                self.console.print("[cyan]正在刷新全部源...[/cyan]")
                result = self.reader.refresh.refresh_all()
                self.console.print(f"[green]{result['message']}[/green]")
        else:
            self.console.print("[cyan]正在刷新全部源...[/cyan]")
            result = self.reader.refresh.refresh_all()
            self.console.print(f"[green]{result['message']}[/green]")

        self._load_feeds()
        self._load_articles()

    def _mark_all_read(self) -> None:
        """标记当前列表全部已读"""
        count = self.reader.articles.mark_all_read()
        self.console.print(f"[green]已标记 {count} 篇文章为已读[/green]")
        self._load_articles()

    def _show_help(self) -> None:
        """显示帮助信息"""
        help_text = """
[bold cyan]FeedMind TUI 快捷键[/bold cyan]

  [bold]导航[/bold]
    j/下箭头    向下移动
    k/上箭头    向上移动
    Enter/o     打开文章
    n           下一个未读
    p           上一页
    N           下一页

  [bold]操作[/bold]
    s           收藏/取消收藏
    r           标记已读/未读
    m           全部标记已读
    R           刷新源
    a           添加订阅源

  [bold]搜索[/bold]
    /关键词     搜索文章

  [bold]其他[/bold]
    h           显示帮助
    q           退出
    1-9         快速选择文章
"""
        self.console.print(Panel(help_text, title="帮助", border_style="cyan"))

    def _show_article_detail(self, article: dict) -> None:
        """显示文章详情面板

        Args:
            article: 文章数据字典
        """
        lines: list[str] = []

        # 标题
        title = article.get("title", "无标题")
        lines.append(f"[{self.theme['title']}]{title}[/]")

        # 元信息
        author = article.get("author", "")
        published = article.get("published_at", "")
        feed_title = article.get("feed_title", "")
        read_time = article.get("read_time", 0)

        meta_parts = []
        if author:
            meta_parts.append(f"作者: {author}")
        if published:
            meta_parts.append(f"时间: {published}")
        if feed_title:
            meta_parts.append(f"来源: {feed_title}")
        if read_time:
            meta_parts.append(f"阅读: {read_time}分钟")

        if meta_parts:
            lines.append(f"[dim]{', '.join(meta_parts)}[/dim]")

        lines.append("")

        # AI 摘要
        ai_summary = article.get("ai_summary", "")
        if ai_summary:
            lines.append(f"[{self.theme['highlight']}]AI 摘要:[/]")
            lines.append(f"[{self.theme['summary']}]{ai_summary}[/]")
            lines.append("")

        # 标签
        ai_tags = article.get("ai_tags", "")
        if ai_tags:
            tags = [f"[{self.theme['tag']}]{t.strip()}[/]" for t in ai_tags.split(",")]
            lines.append(f"标签: {' | '.join(tags)}")

        lines.append("")

        # 正文内容（截取前 2000 字符）
        content = article.get("content", "") or article.get("summary", "")
        if content:
            display_content = content[:2000]
            if len(content) > 2000:
                display_content += "\n\n[dim]... (内容已截断)[/dim]"
            lines.append(display_content)

        # URL
        url = article.get("url", "")
        if url:
            lines.append(f"\n[dim]链接: {url}[/dim]")

        panel_content = "\n".join(lines)
        self.console.print(
            Panel(panel_content, title="文章详情", border_style=self.theme["border"])
        )

    def _load_feeds(self) -> None:
        """加载订阅源列表"""
        self._feeds = self.reader.feeds.list_feeds()

    def _load_articles(self) -> None:
        """加载当前源的文章列表"""
        offset = self._page * self._page_size

        if self._search_query:
            result = self.reader.search.search_with_count(
                self._search_query, limit=self._page_size, offset=offset
            )
            self._articles = result.get("results", [])
        elif self._feeds and self._current_feed_idx < len(self._feeds):
            feed = self._feeds[self._current_feed_idx]
            if feed.get("id"):
                self._articles = self.reader.articles.list_articles(
                    feed_id=feed["id"],
                    limit=self._page_size,
                    offset=offset,
                )
            else:
                self._articles = self.reader.articles.list_articles(
                    limit=self._page_size,
                    offset=offset,
                )
        else:
            self._articles = self.reader.articles.list_articles(
                limit=self._page_size,
                offset=offset,
            )

        self._current_article_idx = 0
        self._update_current_article()

    def _update_current_article(self) -> None:
        """更新当前选中的文章"""
        if self._articles and self._current_article_idx < len(self._articles):
            self._current_article = self._articles[self._current_article_idx]
        else:
            self._current_article = None

    def _draw(self) -> None:
        """绘制 TUI 界面"""
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3),
        )
        layout["body"].split_row(
            Layout(name="feeds", ratio=1),
            Layout(name="articles", ratio=2),
            Layout(name="preview", ratio=2),
        )

        # 头部
        layout["header"].update(
            Panel(
                "[bold cyan]FeedMind[/bold cyan] - AI 驱动 RSS 智能阅读引擎",
                style=self.theme["status"],
            )
        )

        # 源列表
        layout["feeds"].update(self._draw_feeds())

        # 文章列表
        layout["articles"].update(self._draw_articles())

        # 预览面板
        layout["preview"].update(self._draw_preview())

        # 底部状态栏
        layout["footer"].update(self._draw_status())

        self.console.print(layout)

    def _draw_feeds(self) -> Panel:
        """绘制订阅源列表面板

        Returns:
            Rich Panel 对象
        """
        lines: list[str] = []

        # "全部"选项
        all_unread = self.reader.articles.get_unread_count()
        marker = " > " if not (self._feeds and self._current_feed_idx < len(self._feeds)) else "   "
        all_marker = " > " if (self._feeds and self._current_feed_idx >= len(self._feeds)) else "   "

        if self._current_feed_idx >= len(self._feeds):
            lines.append(f"[bold cyan]{all_marker}全部 ({all_unread})[/bold cyan]")
        else:
            lines.append(f"[dim]{marker}全部 ({all_unread})[/dim]")

        for i, feed in enumerate(self._feeds):
            title = feed.get("title", "未知源")[:20]
            unread = feed.get("unread_count", 0)
            marker = " > " if i == self._current_feed_idx else "   "

            if i == self._current_feed_idx:
                lines.append(f"[{self.theme['feed']}]{marker}{title} ({unread})[/]")
            else:
                lines.append(f"[dim]{marker}{title} ({unread})[/dim]")

        content = "\n".join(lines) if lines else "[dim]暂无订阅源[/dim]"
        return Panel(content, title="订阅源", border_style=self.theme["border"])

    def _draw_articles(self) -> Panel:
        """绘制文章列表面板

        Returns:
            Rich Panel 对象
        """
        lines: list[str] = []

        for i, article in enumerate(self._articles):
            title = article.get("title", "无标题")[:40]
            is_read = article.get("is_read", 0)
            is_starred = article.get("is_starred", 0)
            published = article.get("published_at", "")[:10]

            marker = " > " if i == self._current_article_idx else "   "

            # 状态标记
            prefix = ""
            if is_starred:
                prefix += "[yellow]*[/yellow]"
            if not is_read:
                prefix += "[bold white]o[/bold white]"
            else:
                prefix += "[dim]-[/dim]"

            if i == self._current_article_idx:
                style = self.theme["unread"]
            elif is_read:
                style = self.theme["read"]
            else:
                style = self.theme["unread"]

            lines.append(
                f"[{style}]{marker}{prefix} {title} [dim]{published}[/dim][/{style}]"
            )

        page_info = f"第 {self._page + 1} 页" if self._page > 0 else ""
        content = "\n".join(lines) if lines else "[dim]暂无文章[/dim]"
        title = f"文章 {page_info}"
        return Panel(content, title=title, border_style=self.theme["border"])

    def _draw_preview(self) -> Panel:
        """绘制文章预览面板

        Returns:
            Rich Panel 对象
        """
        if not self._current_article:
            return Panel(
                "[dim]选择一篇文章查看预览[/dim]",
                title="预览",
                border_style=self.theme["border"],
            )

        article = self._current_article
        lines: list[str] = []

        # 标题
        title = article.get("title", "无标题")
        lines.append(f"[{self.theme['title']}]{title}[/]")

        # 作者和时间
        author = article.get("author", "")
        published = article.get("published_at", "")
        if author or published:
            lines.append(f"[dim]{author} | {published}[/dim]")

        lines.append("")

        # AI 摘要
        ai_summary = article.get("ai_summary", "")
        if ai_summary:
            lines.append(f"[{self.theme['highlight']}]AI 摘要:[/]")
            # 截断过长的摘要
            if len(ai_summary) > 300:
                ai_summary = ai_summary[:300] + "..."
            lines.append(f"[{self.theme['summary']}]{ai_summary}[/]")
            lines.append("")

        # 标签
        ai_tags = article.get("ai_tags", "")
        if ai_tags:
            tags = [f"[{self.theme['tag']}]{t.strip()}[/]" for t in ai_tags.split(",")]
            lines.append(f"标签: {' | '.join(tags)}")
            lines.append("")

        # 摘要
        summary = article.get("summary", "")
        if summary:
            display_summary = summary[:500]
            if len(summary) > 500:
                display_summary += "..."
            lines.append(f"[dim]{display_summary}[/dim]")

        content = "\n".join(lines)
        return Panel(content, title="预览", border_style=self.theme["border"])

    def _draw_status(self) -> Panel:
        """绘制底部状态栏

        Returns:
            Rich Panel 对象
        """
        stats = self.reader.stats.get_global_stats()
        unread = stats.get("unread_articles", 0)
        feeds = stats.get("total_feeds", 0)
        total = stats.get("total_articles", 0)

        # 当前操作提示
        hints = "j/k:移动 Enter:打开 s:收藏 r:已读 n:下一个未读 /:搜索 a:添加 q:退出"

        status_text = (
            f" 未读: {unread} | 源: {feeds} | 总文章: {total} "
            f"| {hints}"
        )
        return Panel(status_text, style=self.theme["status"])


def run_tui(reader, theme: str = "dark") -> None:
    """启动 TUI 界面的便捷函数

    Args:
        reader: Reader 引擎实例
        theme: 配色方案
    """
    tui = TUI(reader, theme=theme)
    tui.run()
