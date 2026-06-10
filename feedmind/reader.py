"""
阅读引擎模块 - Reader Engine Module

核心调度模块，整合订阅源管理、文章管理、刷新引擎、搜索和统计功能。
"""

import logging
import time
from typing import Optional

from .config import FeedMindConfig
from .database import Database
from .feed_parser import FeedParser, FeedInfo
from .ai_engine import AIEngine
from .opml import OPMLManager

logger = logging.getLogger(__name__)


class FeedManager:
    """订阅源管理器

    管理RSS源的添加、删除、分组、导入导出等操作。
    """

    def __init__(self, db: Database, parser: FeedParser) -> None:
        """初始化订阅源管理器

        Args:
            db: 数据库实例
            parser: Feed 解析器实例
        """
        self.db = db
        self.parser = parser

    def add_feed(self, url: str, category: str = "") -> dict:
        """添加新的订阅源

        先尝试解析 Feed，获取标题和描述信息，然后保存到数据库。

        Args:
            url: Feed URL
            category: 分类名称

        Returns:
            操作结果字典，包含 success, feed_id, message 等字段
        """
        try:
            # 解析 Feed 获取信息
            feed_info = self.parser.parse_url(url)

            # 保存到数据库
            feed_id = self.db.add_feed(
                url=url,
                title=feed_info.title,
                site_url=feed_info.site_url,
                description=feed_info.description,
                category=category,
            )

            return {
                "success": True,
                "feed_id": feed_id,
                "title": feed_info.title,
                "article_count": len(feed_info.articles),
                "message": f"成功添加订阅源: {feed_info.title}",
            }
        except ValueError as e:
            return {
                "success": False,
                "feed_id": None,
                "message": f"添加失败: {e}",
            }
        except Exception as e:
            logger.error("添加订阅源异常: %s", e)
            return {
                "success": False,
                "feed_id": None,
                "message": f"添加异常: {e}",
            }

    def remove_feed(self, feed_id: int) -> dict:
        """删除订阅源

        Args:
            feed_id: 源 ID

        Returns:
            操作结果字典
        """
        feed = self.db.get_feed(feed_id)
        if not feed:
            return {"success": False, "message": f"未找到 ID 为 {feed_id} 的订阅源"}

        if self.db.remove_feed(feed_id):
            return {
                "success": True,
                "message": f"已删除订阅源: {feed['title']}",
            }
        return {"success": False, "message": "删除失败"}

    def list_feeds(self, category: Optional[str] = None) -> list[dict]:
        """列出所有订阅源

        Args:
            category: 按分类过滤

        Returns:
            源列表（包含未读计数）
        """
        return self.db.get_feed_with_unread_count()

    def get_feed(self, feed_id: int) -> Optional[dict]:
        """获取单个订阅源详情

        Args:
            feed_id: 源 ID

        Returns:
            源信息字典
        """
        return self.db.get_feed(feed_id)

    def import_opml(self, file_path: str) -> dict:
        """从 OPML 文件导入订阅源

        Args:
            file_path: OPML 文件路径

        Returns:
            导入结果字典
        """
        opml = OPMLManager()
        try:
            feeds = opml.parse_file(file_path)
            imported = 0
            failed = 0

            for feed in feeds:
                result = self.add_feed(
                    url=feed["url"],
                    category=feed.get("category", ""),
                )
                if result["success"]:
                    imported += 1
                else:
                    failed += 1

            return {
                "success": True,
                "imported": imported,
                "failed": failed,
                "total": len(feeds),
                "message": f"导入完成: 成功 {imported}, 失败 {failed}",
            }
        except Exception as e:
            return {
                "success": False,
                "imported": 0,
                "failed": 0,
                "total": 0,
                "message": f"导入失败: {e}",
            }

    def export_opml(self, file_path: str) -> dict:
        """导出订阅源为 OPML 文件

        Args:
            file_path: 输出文件路径

        Returns:
            导出结果字典
        """
        opml = OPMLManager()
        try:
            feeds = self.db.get_feeds()
            opml.generate(feeds, file_path)
            return {
                "success": True,
                "total": len(feeds),
                "message": f"已导出 {len(feeds)} 个订阅源到 {file_path}",
            }
        except Exception as e:
            return {
                "success": False,
                "total": 0,
                "message": f"导出失败: {e}",
            }


class ArticleManager:
    """文章管理器

    管理文章的浏览、搜索、标记、收藏等操作。
    """

    def __init__(self, db: Database) -> None:
        """初始化文章管理器

        Args:
            db: 数据库实例
        """
        self.db = db

    def list_articles(
        self,
        feed_id: Optional[int] = None,
        is_read: Optional[bool] = None,
        is_starred: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        """获取文章列表

        Args:
            feed_id: 按源过滤
            is_read: 按已读状态过滤
            is_starred: 按收藏过滤
            limit: 数量限制
            offset: 偏移量

        Returns:
            文章列表
        """
        return self.db.get_articles(
            feed_id=feed_id,
            is_read=is_read,
            is_starred=is_starred,
            limit=limit,
            offset=offset,
        )

    def get_article(self, article_id: int) -> Optional[dict]:
        """获取文章详情

        Args:
            article_id: 文章 ID

        Returns:
            文章详情字典
        """
        return self.db.get_article(article_id)

    def mark_read(self, article_id: int, is_read: bool = True) -> bool:
        """标记文章已读/未读

        Args:
            article_id: 文章 ID
            is_read: 是否已读

        Returns:
            是否成功
        """
        return self.db.mark_article_read(article_id, is_read)

    def toggle_star(self, article_id: int) -> Optional[bool]:
        """切换文章收藏状态

        Args:
            article_id: 文章 ID

        Returns:
            切换后的状态
        """
        return self.db.toggle_star(article_id)

    def mark_all_read(self, feed_id: Optional[int] = None) -> int:
        """批量标记已读

        Args:
            feed_id: 指定源，None 表示全部

        Returns:
            受影响的行数
        """
        return self.db.mark_all_read(feed_id)

    def search(self, query: str, limit: int = 50, offset: int = 0) -> dict:
        """全文搜索文章

        Args:
            query: 搜索关键词
            limit: 数量限制
            offset: 偏移量

        Returns:
            搜索结果字典，包含 results 和 total 字段
        """
        results = self.db.search_articles(query, limit, offset)
        total = self.db.search_count(query)
        return {
            "results": results,
            "total": total,
            "query": query,
        }

    def get_unread_count(self, feed_id: Optional[int] = None) -> int:
        """获取未读文章数

        Args:
            feed_id: 指定源

        Returns:
            未读数量
        """
        return self.db.get_unread_count(feed_id)


class RefreshEngine:
    """定时刷新引擎

    负责定时拉取订阅源更新，支持单源刷新和全量刷新。
    """

    def __init__(
        self,
        db: Database,
        parser: FeedParser,
        ai_engine: Optional[AIEngine] = None,
        config: Optional[FeedMindConfig] = None,
    ) -> None:
        """初始化刷新引擎

        Args:
            db: 数据库实例
            parser: Feed 解析器
            ai_engine: AI 引擎（可选）
            config: 配置对象
        """
        self.db = db
        self.parser = parser
        self.ai_engine = ai_engine
        self.config = config or FeedMindConfig()
        self._running = False
        self._last_refresh = 0.0

    def refresh_feed(self, feed_id: int) -> dict:
        """刷新单个订阅源

        Args:
            feed_id: 源 ID

        Returns:
            刷新结果字典
        """
        feed = self.db.get_feed(feed_id)
        if not feed:
            return {"success": False, "message": f"未找到 ID 为 {feed_id} 的订阅源"}

        url = feed["url"]
        logger.info("正在刷新订阅源: %s (%s)", feed["title"], url)

        try:
            # 设置已有 URL 用于去重
            existing_articles = self.db.get_articles(feed_id=feed_id, limit=10000)
            existing_urls = {a["url"] for a in existing_articles}
            self.parser.set_existing_urls(existing_urls)

            # 解析 Feed
            feed_info = self.parser.parse_url(url)

            # 保存新文章
            new_count = 0
            for article in feed_info.articles:
                article_id = self.db.add_article(
                    feed_id=feed_id,
                    title=article.title,
                    url=article.url,
                    author=article.author,
                    summary=article.summary,
                    content=article.content,
                    published_at=article.published_at,
                    read_time=article.read_time,
                )
                if article_id:
                    new_count += 1

                    # AI 处理新文章（异步）
                    if self.ai_engine and self.ai_engine.is_ready:
                        self._process_article_ai(article_id, article)

            # 更新源的抓取时间
            self.db.update_feed_fetch_time(feed_id, success=True)

            # 清理旧文章
            if self.config.max_articles_per_feed > 0:
                deleted = self.db.delete_old_articles(
                    feed_id, self.config.max_articles_per_feed
                )
                if deleted > 0:
                    logger.info("清理了 %d 篇旧文章", deleted)

            self._last_refresh = time.time()

            return {
                "success": True,
                "feed_id": feed_id,
                "feed_title": feed["title"],
                "new_articles": new_count,
                "total_articles": len(feed_info.articles),
                "message": f"刷新完成: {feed['title']}，新增 {new_count} 篇文章",
            }

        except Exception as e:
            logger.error("刷新订阅源失败: %s", e)
            self.db.update_feed_fetch_time(feed_id, success=False)
            return {
                "success": False,
                "feed_id": feed_id,
                "feed_title": feed.get("title", ""),
                "message": f"刷新失败: {e}",
            }

    def refresh_all(self) -> dict:
        """刷新所有订阅源

        Returns:
            刷新结果汇总
        """
        feeds = self.db.get_feeds()
        results = []
        total_new = 0
        success_count = 0
        fail_count = 0

        for feed in feeds:
            result = self.refresh_feed(feed["id"])
            results.append(result)
            if result["success"]:
                total_new += result.get("new_articles", 0)
                success_count += 1
            else:
                fail_count += 1

        return {
            "success": True,
            "total_feeds": len(feeds),
            "success_count": success_count,
            "fail_count": fail_count,
            "total_new_articles": total_new,
            "results": results,
            "message": (
                f"全量刷新完成: {success_count}/{len(feeds)} 成功，"
                f"共新增 {total_new} 篇文章"
            ),
        }

    def _process_article_ai(self, article_id: int, article) -> None:
        """对文章进行 AI 处理

        Args:
            article_id: 文章 ID
            article: 文章数据
        """
        if not self.ai_engine or not self.ai_engine.is_ready:
            return

        try:
            text = article.content or article.summary or ""
            if not text:
                return

            result = self.ai_engine.process_article(article.title, text)

            # 保存 AI 结果
            tags_str = ",".join(result.tags) if result.tags else ""
            self.db.update_article_ai(article_id, result.summary, tags_str)

        except Exception as e:
            logger.debug("AI 处理文章 %d 失败: %s", article_id, e)

    def start_auto_refresh(self) -> None:
        """启动自动刷新循环（阻塞）"""
        if self.config.refresh_interval <= 0:
            logger.info("自动刷新已禁用（refresh_interval = 0）")
            return

        self._running = True
        logger.info(
            "自动刷新已启动，间隔 %d 分钟", self.config.refresh_interval
        )

        while self._running:
            try:
                self.refresh_all()
            except Exception as e:
                logger.error("自动刷新异常: %s", e)

            # 等待下一次刷新
            time.sleep(self.config.refresh_interval * 60)

    def stop_auto_refresh(self) -> None:
        """停止自动刷新"""
        self._running = False
        logger.info("自动刷新已停止")


class SearchEngine:
    """搜索引擎

    提供全文搜索、过滤和排序功能。
    """

    def __init__(self, db: Database) -> None:
        """初始化搜索引擎

        Args:
            db: 数据库实例
        """
        self.db = db

    def search(self, query: str, limit: int = 50, offset: int = 0) -> dict:
        """全文搜索

        Args:
            query: 搜索关键词（支持 FTS5 语法）
            limit: 数量限制
            offset: 偏移量

        Returns:
            搜索结果字典
        """
        if not query or not query.strip():
            return {"results": [], "total": 0, "query": query}

        return self.db.search_articles(query.strip(), limit, offset)

    def search_with_count(self, query: str, limit: int = 50, offset: int = 0) -> dict:
        """搜索并返回总数

        Args:
            query: 搜索关键词
            limit: 数量限制
            offset: 偏移量

        Returns:
            包含 results 和 total 的字典
        """
        results = self.db.search_articles(query.strip(), limit, offset)
        total = self.db.search_count(query.strip())
        return {"results": results, "total": total, "query": query}

    def filter_articles(
        self,
        feed_id: Optional[int] = None,
        is_read: Optional[bool] = None,
        is_starred: Optional[bool] = None,
        category: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        order_by: str = "published_at DESC",
    ) -> list[dict]:
        """过滤文章

        Args:
            feed_id: 按源过滤
            is_read: 按已读状态过滤
            is_starred: 按收藏过滤
            category: 按分类过滤
            limit: 数量限制
            offset: 偏移量
            order_by: 排序方式

        Returns:
            过滤后的文章列表
        """
        return self.db.get_articles(
            feed_id=feed_id,
            is_read=is_read,
            is_starred=is_starred,
            limit=limit,
            offset=offset,
            order_by=order_by,
        )


class StatsEngine:
    """统计引擎

    提供阅读统计和源活跃度分析。
    """

    def __init__(self, db: Database) -> None:
        """初始化统计引擎

        Args:
            db: 数据库实例
        """
        self.db = db

    def get_global_stats(self) -> dict:
        """获取全局统计信息

        Returns:
            统计数据字典
        """
        return self.db.get_stats()

    def get_feed_stats(self, feed_id: int) -> dict:
        """获取单个源的统计信息

        Args:
            feed_id: 源 ID

        Returns:
            源统计数据
        """
        feed = self.db.get_feed(feed_id)
        stats = self.db.get_feed_stats(feed_id)
        if feed:
            stats["feed_title"] = feed["title"]
        return stats

    def get_category_stats(self) -> list[dict]:
        """获取分类统计

        Returns:
            分类统计列表
        """
        return self.db.get_category_stats()

    def get_reading_history(self, days: int = 30) -> list[dict]:
        """获取阅读历史

        Args:
            days: 统计天数

        Returns:
            每日统计列表
        """
        return self.db.get_reading_history(days)

    def format_stats(self) -> str:
        """格式化统计信息为可读文本

        Returns:
            格式化的统计文本
        """
        stats = self.db.get_stats()
        lines = [
            "=" * 40,
            "  FeedMind 阅读统计",
            "=" * 40,
            f"  订阅源总数:     {stats['total_feeds']}",
            f"  文章总数:       {stats['total_articles']}",
            f"  未读文章:       {stats['unread_articles']}",
            f"  收藏文章:       {stats['starred_articles']}",
            f"  AI 处理文章:    {stats['ai_processed']}",
            f"  分类数:         {stats['total_categories']}",
            f"  近24h新增:      {stats['recent_articles']}",
            "=" * 40,
        ]
        return "\n".join(lines)


class Reader:
    """FeedMind 阅读引擎（核心调度）

    整合所有管理器，提供统一的操作接口。
    """

    def __init__(self, config: Optional[FeedMindConfig] = None) -> None:
        """初始化阅读引擎

        Args:
            config: 配置对象，None 则使用默认配置
        """
        self.config = config or FeedMindConfig()
        self.config.ensure_data_dir()

        # 初始化数据库
        self.db = Database(self.config.db_path)

        # 初始化 Feed 解析器
        self.parser = FeedParser(
            user_agent=self.config.user_agent,
            timeout=self.config.request_timeout,
            max_retries=self.config.max_retries,
            http_proxy=self.config.http_proxy,
            https_proxy=self.config.https_proxy,
        )

        # 初始化 AI 引擎
        self.ai_engine = AIEngine()
        if self.config.ai_enabled:
            try:
                self.ai_engine.setup(
                    provider=self.config.ai_provider,
                    openai_key=self.config.openai_api_key,
                    openai_model=self.config.openai_model,
                    anthropic_key=self.config.anthropic_api_key,
                    anthropic_model=self.config.anthropic_model,
                    local_url=self.config.local_llm_url,
                    local_model=self.config.local_llm_model,
                )
            except Exception as e:
                logger.warning("AI 引擎初始化失败: %s", e)

        # 初始化各管理器
        self.feeds = FeedManager(self.db, self.parser)
        self.articles = ArticleManager(self.db)
        self.refresh = RefreshEngine(
            self.db, self.parser, self.ai_engine, self.config
        )
        self.search = SearchEngine(self.db)
        self.stats = StatsEngine(self.db)

    def close(self) -> None:
        """关闭阅读引擎，释放资源"""
        self.refresh.stop_auto_refresh()
        self.db.close()

    def __enter__(self) -> "Reader":
        """支持上下文管理器"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """退出上下文时自动关闭"""
        self.close()
