"""
RSS 解析模块 - Feed Parser Module

使用 feedparser 库解析 RSS 2.0 和 Atom 格式的订阅源。
支持编码处理、去重检测、错误处理和重试逻辑。
"""

import re
import time
import logging
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


@dataclass
class Article:
    """解析后的文章数据结构"""
    title: str = ""
    url: str = ""
    author: str = ""
    summary: str = ""
    content: str = ""
    published_at: str = ""
    read_time: int = 0


@dataclass
class FeedInfo:
    """解析后的订阅源信息"""
    title: str = ""
    url: str = ""
    site_url: str = ""
    description: str = ""
    articles: list[Article] = field(default_factory=list)


class FeedParser:
    """RSS/Atom 订阅源解析器

    功能：
    - 解析 RSS 2.0 和 Atom 格式
    - 提取文章标题、链接、作者、摘要、正文、发布时间
    - 处理各种编码和格式问题
    - 基于URL的去重检测
    - 错误处理和重试逻辑
    """

    def __init__(
        self,
        user_agent: str = "FeedMind/1.0",
        timeout: int = 15,
        max_retries: int = 3,
        http_proxy: str = "",
        https_proxy: str = "",
    ) -> None:
        """初始化解析器

        Args:
            user_agent: HTTP User-Agent 头
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
            http_proxy: HTTP 代理地址
            https_proxy: HTTPS 代理地址
        """
        self.user_agent = user_agent
        self.timeout = timeout
        self.max_retries = max_retries
        self.http_proxy = http_proxy
        self.https_proxy = https_proxy
        self._existing_urls: set[str] = set()

    def set_existing_urls(self, urls: set[str]) -> None:
        """设置已存在的文章 URL 集合，用于去重

        Args:
            urls: 已有文章 URL 集合
        """
        self._existing_urls = urls

    def parse_url(self, url: str) -> FeedInfo:
        """解析指定 URL 的 RSS/Atom 订阅源

        Args:
            url: 订阅源 URL

        Returns:
            FeedInfo 解析结果

        Raises:
            ValueError: URL 无效或解析失败
        """
        if not url or not url.strip():
            raise ValueError("URL 不能为空")

        url = url.strip()

        # 验证 URL 格式
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https", "ftp"):
            raise ValueError(f"不支持的 URL 协议: {parsed.scheme}")

        last_error: Optional[Exception] = None

        for attempt in range(1, self.max_retries + 1):
            try:
                return self._fetch_and_parse(url)
            except Exception as e:
                last_error = e
                logger.warning(
                    "解析 %s 失败（第 %d/%d 次）: %s",
                    url, attempt, self.max_retries, e,
                )
                if attempt < self.max_retries:
                    time.sleep(2 ** attempt)  # 指数退避

        raise ValueError(f"解析订阅源失败（已重试 {self.max_retries} 次）: {last_error}")

    def _fetch_and_parse(self, url: str) -> FeedInfo:
        """获取并解析订阅源内容

        Args:
            url: 订阅源 URL

        Returns:
            FeedInfo 解析结果
        """
        try:
            import feedparser
        except ImportError:
            raise ImportError(
                "需要安装 feedparser 库: pip install feedparser"
            )

        # 设置代理环境变量（仅在当前请求中生效）
        import os
        old_http_proxy = os.environ.get("HTTP_PROXY", "")
        old_https_proxy = os.environ.get("HTTPS_PROXY", "")

        try:
            if self.http_proxy:
                os.environ["HTTP_PROXY"] = self.http_proxy
            if self.https_proxy:
                os.environ["HTTPS_PROXY"] = self.https_proxy

            # 使用 feedparser 解析
            result = feedparser.parse(
                url,
                agent=self.user_agent,
                request_headers={
                    "User-Agent": self.user_agent,
                },
            )
        finally:
            # 恢复代理设置
            os.environ["HTTP_PROXY"] = old_http_proxy
            os.environ["HTTPS_PROXY"] = old_https_proxy

        # 检查解析结果
        if result.bozo and not result.entries:
            error_msg = str(result.bozo_exception) if result.bozo_exception else "未知错误"
            raise ValueError(f"Feed 解析错误: {error_msg}")

        if not result.entries:
            raise ValueError("该订阅源没有文章条目")

        # 提取订阅源信息
        feed_info = self._extract_feed_info(result, url)

        # 提取文章列表
        feed_info.articles = self._extract_articles(result)

        return feed_info

    def _extract_feed_info(self, result, original_url: str) -> FeedInfo:
        """从解析结果中提取订阅源信息

        Args:
            result: feedparser 解析结果
            original_url: 原始请求 URL

        Returns:
            FeedInfo 对象
        """
        feed = result.feed

        # 标题
        title = self._clean_text(getattr(feed, "title", "") or "")

        # 网站链接
        site_url = getattr(feed, "link", "") or ""
        if site_url:
            site_url = self._normalize_url(site_url)

        # 描述
        description = self._clean_text(
            getattr(feed, "description", "") or
            getattr(feed, "subtitle", "") or
            getattr(feed, "info", "") or ""
        )

        return FeedInfo(
            title=title or self._extract_domain(original_url),
            url=original_url,
            site_url=site_url,
            description=description,
        )

    def _extract_articles(self, result) -> list[Article]:
        """从解析结果中提取文章列表

        Args:
            result: feedparser 解析结果

        Returns:
            Article 列表（已去重）
        """
        articles: list[Article] = []

        for entry in result.entries:
            try:
                article = self._parse_entry(entry)
                if article and article.url:
                    # 去重检测
                    if article.url not in self._existing_urls:
                        articles.append(article)
                        self._existing_urls.add(article.url)
            except Exception as e:
                logger.debug("解析文章条目失败: %s", e)
                continue

        return articles

    def _parse_entry(self, entry) -> Optional[Article]:
        """解析单个文章条目

        Args:
            entry: feedparser 的文章条目

        Returns:
            Article 对象，解析失败返回 None
        """
        # URL
        url = self._get_entry_url(entry)
        if not url:
            return None

        url = self._normalize_url(url)

        # 标题
        title = self._clean_text(
            getattr(entry, "title", "") or ""
        )
        if not title:
            title = "无标题"

        # 作者
        author = self._get_entry_author(entry)

        # 摘要
        summary = self._get_entry_summary(entry)

        # 正文内容
        content = self._get_entry_content(entry)

        # 如果没有正文，使用摘要作为正文
        if not content and summary:
            content = summary

        # 发布时间
        published_at = self._get_entry_time(entry)

        # 估算阅读时间
        text_length = len(content or summary or "")
        read_time = max(1, text_length // 500)  # 中文约500字/分钟

        return Article(
            title=title,
            url=url,
            author=author,
            summary=summary,
            content=content,
            published_at=published_at,
            read_time=read_time,
        )

    def _get_entry_url(self, entry) -> str:
        """提取文章链接"""
        # 优先使用 link 字段
        url = getattr(entry, "link", "") or ""

        # Atom 格式可能使用 links 列表
        if not url and hasattr(entry, "links"):
            for link in entry.links:
                if link.get("rel") == "alternate" or link.get("type", "").startswith("text/html"):
                    url = link.get("href", "")
                    break

        # 尝试使用 id 字段（某些 feed 用 id 代替 link）
        if not url:
            url = getattr(entry, "id", "") or ""

        return url.strip()

    def _get_entry_author(self, entry) -> str:
        """提取文章作者"""
        # 直接的 author 字段
        author = getattr(entry, "author", "") or ""

        # author_detail
        if not author and hasattr(entry, "author_detail"):
            author = entry.author_detail.get("name", "") or ""

        # 多个作者
        if not author and hasattr(entry, "authors"):
            authors = [
                a.get("name", "") for a in entry.authors if a.get("name")
            ]
            author = ", ".join(authors)

        # dc:creator
        if not author:
            # feedparser 将 dc:creator 映射到 author
            pass

        return self._clean_text(author)

    def _get_entry_summary(self, entry) -> str:
        """提取文章摘要"""
        summary = getattr(entry, "summary", "") or ""
        if not summary:
            summary = getattr(entry, "description", "") or ""
        return self._clean_html(summary)

    def _get_entry_content(self, entry) -> str:
        """提取文章正文内容"""
        content = ""

        # content 字段（Atom 格式）
        if hasattr(entry, "content"):
            for item in entry.content:
                if item.get("type") in ("text/html", "html", "text/plain"):
                    text = item.get("value", "")
                    if len(text) > len(content):
                        content = text

        # RSS content:encoded
        if not content and hasattr(entry, "content_encoded"):
            content = entry.content_encoded

        # media:content 或其他扩展
        if not content:
            for key in ("full_content", "body", "text"):
                val = getattr(entry, key, None)
                if val and len(str(val)) > len(content):
                    content = str(val)

        return self._clean_html(content)

    def _get_entry_time(self, entry) -> str:
        """提取文章发布时间，统一为 ISO 8601 格式"""
        import datetime

        # 优先使用 published（Atom）或 published_parsed
        time_struct = getattr(entry, "published_parsed", None)
        time_value = getattr(entry, "published", "")

        # 如果没有 published，尝试 updated
        if not time_struct:
            time_struct = getattr(entry, "updated_parsed", None)
            time_value = getattr(entry, "updated", "")

        if time_struct:
            try:
                dt = datetime.datetime(*time_struct[:6])
                return dt.strftime("%Y-%m-%d %H:%M:%S")
            except (TypeError, ValueError):
                pass

        if time_value:
            return str(time_value)

        return ""

    @staticmethod
    def _clean_text(text: str) -> str:
        """清理文本：去除多余空白和特殊字符

        Args:
            text: 原始文本

        Returns:
            清理后的文本
        """
        if not text:
            return ""
        # 替换各种空白字符为单个空格
        text = re.sub(r"[\s\xa0\u3000]+", " ", text)
        return text.strip()

    @staticmethod
    def _clean_html(html: str) -> str:
        """清理 HTML 内容，保留纯文本

        Args:
            html: HTML 字符串

        Returns:
            纯文本
        """
        if not html:
            return ""
        # 移除 script 和 style 标签及其内容
        text = re.sub(r"<script[^>]*>[\s\S]*?</script>", "", html, flags=re.IGNORECASE)
        text = re.sub(r"<style[^>]*>[\s\S]*?</style>", "", text, flags=re.IGNORECASE)
        # 移除所有 HTML 标签
        text = re.sub(r"<[^>]+>", "", text)
        # 解码常见 HTML 实体
        text = text.replace("&amp;", "&")
        text = text.replace("&lt;", "<")
        text = text.replace("&gt;", ">")
        text = text.replace("&quot;", '"')
        text = text.replace("&#39;", "'")
        text = text.replace("&nbsp;", " ")
        # 清理多余空白
        text = re.sub(r"[\s\xa0\u3000]+", " ", text)
        return text.strip()

    @staticmethod
    def _normalize_url(url: str) -> str:
        """规范化 URL

        Args:
            url: 原始 URL

        Returns:
            规范化后的 URL
        """
        url = url.strip()
        # 移除尾部空白和常见的跟踪参数
        url = url.split("#")[0]  # 移除锚点
        return url

    @staticmethod
    def _extract_domain(url: str) -> str:
        """从 URL 中提取域名作为默认标题

        Args:
            url: URL 字符串

        Returns:
            域名字符串
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            # 移除 www. 前缀
            if domain.startswith("www."):
                domain = domain[4:]
            return domain
        except Exception:
            return "未知源"

    def discover_feed_url(self, url: str) -> str:
        """尝试从网页中自动发现 RSS/Atom 订阅源链接

        Args:
            url: 网页 URL

        Returns:
            发现的 Feed URL

        Raises:
            ValueError: 无法发现 Feed
        """
        try:
            import urllib.request
        except ImportError:
            raise ImportError("需要 urllib 支持")

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": self.user_agent},
            )
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                html = resp.read(1024 * 100).decode("utf-8", errors="ignore")

            # 查找 RSS/Atom 链接
            patterns = [
                r'<link[^>]+type=["\']application/(rss|atom)\+xml["\'][^>]*>',
                r'<link[^>]+href=["\']([^"\']*(?:rss|atom|feed)[^"\']*)["\'][^>]+type=["\']application/',
            ]

            for pattern in patterns:
                matches = re.findall(pattern, html, re.IGNORECASE)
                if matches:
                    # 提取 href
                    href_match = re.search(r'href=["\']([^"\']+)["\']', matches[0])
                    if href_match:
                        feed_url = href_match.group(1)
                        # 处理相对路径
                        if feed_url.startswith("/"):
                            parsed = urlparse(url)
                            feed_url = f"{parsed.scheme}://{parsed.netloc}{feed_url}"
                        return feed_url

            raise ValueError("无法在页面中发现 RSS/Atom 订阅源链接")

        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"获取网页失败: {e}")
