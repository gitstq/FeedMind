"""
数据库管理模块 - Database Management Module

使用 SQLite + FTS5 全文搜索引擎，提供数据持久化存储。
包含订阅源、文章、分类的 CRUD 操作和统计查询功能。
"""

import sqlite3
import time
from pathlib import Path
from typing import Optional


class Database:
    """FeedMind 数据库管理类

    封装所有数据库操作，包括：
    - 表结构初始化和索引创建
    - FTS5 全文搜索引擎
    - 订阅源、文章、分类的 CRUD 操作
    - 统计查询
    """

    def __init__(self, db_path: str = "~/.feedmind/feedmind.db") -> None:
        """初始化数据库连接

        Args:
            db_path: 数据库文件路径，支持 ~ 展开
        """
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn: Optional[sqlite3.Connection] = None
        self._connect()
        self._init_tables()

    def _connect(self) -> None:
        """建立数据库连接，启用外键约束"""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.execute("PRAGMA journal_mode=WAL")  # 提高并发性能
        self.conn.execute("PRAGMA foreign_keys=ON")    # 启用外键约束
        self.conn.row_factory = sqlite3.Row             # 返回字典风格的结果

    def close(self) -> None:
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None

    def __enter__(self) -> "Database":
        """支持上下文管理器"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """退出上下文时自动关闭连接"""
        self.close()

    def _init_tables(self) -> None:
        """初始化数据库表结构，包括索引和 FTS5 虚拟表"""
        cursor = self.conn.cursor()

        # ===== 分类表 =====
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT DEFAULT '#6C7A89',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # ===== 订阅源表 =====
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feeds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT '',
                url TEXT NOT NULL UNIQUE,
                site_url TEXT DEFAULT '',
                description TEXT DEFAULT '',
                category TEXT DEFAULT '',
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_fetched TIMESTAMP NULL,
                error_count INTEGER DEFAULT 0
            )
        """)

        # ===== 文章表 =====
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                feed_id INTEGER NOT NULL,
                title TEXT NOT NULL DEFAULT '',
                url TEXT NOT NULL,
                author TEXT DEFAULT '',
                summary TEXT DEFAULT '',
                content TEXT DEFAULT '',
                published_at TIMESTAMP,
                fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_read INTEGER DEFAULT 0,
                is_starred INTEGER DEFAULT 0,
                ai_summary TEXT DEFAULT '',
                ai_tags TEXT DEFAULT '',
                read_time INTEGER DEFAULT 0,
                FOREIGN KEY (feed_id) REFERENCES feeds(id) ON DELETE CASCADE
            )
        """)

        # ===== 创建索引 =====
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_feed_id ON articles(feed_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_url ON articles(url)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_published ON articles(published_at DESC)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_is_read ON articles(is_read)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_is_starred ON articles(is_starred)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_feeds_category ON feeds(category)"
        )

        # ===== FTS5 全文搜索虚拟表 =====
        cursor.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
                title,
                author,
                summary,
                content,
                ai_summary,
                ai_tags,
                content=articles,
                content_rowid=id
            )
        """)

        # FTS5 同步触发器：插入时同步
        cursor.execute("""
            CREATE TRIGGER IF NOT EXISTS articles_ai AFTER INSERT ON articles BEGIN
                INSERT INTO articles_fts(rowid, title, author, summary, content, ai_summary, ai_tags)
                VALUES (new.id, new.title, new.author, new.summary, new.content, new.ai_summary, new.ai_tags);
            END
        """)

        # FTS5 同步触发器：删除时同步
        cursor.execute("""
            CREATE TRIGGER IF NOT EXISTS articles_ad AFTER DELETE ON articles BEGIN
                INSERT INTO articles_fts(articles_fts, rowid, title, author, summary, content, ai_summary, ai_tags)
                VALUES ('delete', old.id, old.title, old.author, old.summary, old.content, old.ai_summary, old.ai_tags);
            END
        """)

        # FTS5 同步触发器：更新时同步
        cursor.execute("""
            CREATE TRIGGER IF NOT EXISTS articles_au AFTER UPDATE ON articles BEGIN
                INSERT INTO articles_fts(articles_fts, rowid, title, author, summary, content, ai_summary, ai_tags)
                VALUES ('delete', old.id, old.title, old.author, old.summary, old.content, old.ai_summary, old.ai_tags);
                INSERT INTO articles_fts(rowid, title, author, summary, content, ai_summary, ai_tags)
                VALUES (new.id, new.title, new.author, new.summary, new.content, new.ai_summary, new.ai_tags);
            END
        """)

        # 插入默认分类
        default_categories = [
            ("科技", "#3498DB"),
            ("新闻", "#E74C3C"),
            ("博客", "#2ECC71"),
            ("开发", "#9B59B6"),
            ("其他", "#6C7A89"),
        ]
        for name, color in default_categories:
            cursor.execute(
                "INSERT OR IGNORE INTO categories (name, color) VALUES (?, ?)",
                (name, color),
            )

        self.conn.commit()

    # ==================== 分类 CRUD ====================

    def add_category(self, name: str, color: str = "#6C7A89") -> int:
        """添加分类

        Args:
            name: 分类名称
            color: 分类颜色（十六进制）

        Returns:
            新分类的 ID
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO categories (name, color) VALUES (?, ?)",
            (name, color),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_categories(self) -> list[dict]:
        """获取所有分类

        Returns:
            分类字典列表
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]

    def delete_category(self, category_id: int) -> bool:
        """删除分类

        Args:
            category_id: 分类 ID

        Returns:
            是否删除成功
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    # ==================== 订阅源 CRUD ====================

    def add_feed(
        self,
        url: str,
        title: str = "",
        site_url: str = "",
        description: str = "",
        category: str = "",
    ) -> int:
        """添加订阅源

        Args:
            url: Feed URL
            title: 源标题
            site_url: 网站地址
            description: 描述
            category: 分类

        Returns:
            新源的 ID，如果已存在则返回已有 ID

        Raises:
            ValueError: URL 为空时抛出
        """
        if not url or not url.strip():
            raise ValueError("订阅源 URL 不能为空")

        url = url.strip()
        cursor = self.conn.cursor()

        # 检查是否已存在
        existing = cursor.execute(
            "SELECT id FROM feeds WHERE url = ?", (url,)
        ).fetchone()
        if existing:
            return existing["id"]

        cursor.execute(
            """INSERT INTO feeds (title, url, site_url, description, category)
               VALUES (?, ?, ?, ?, ?)""",
            (title, url, site_url, description, category),
        )
        self.conn.commit()
        return cursor.lastrowid

    def update_feed(
        self,
        feed_id: int,
        title: Optional[str] = None,
        category: Optional[str] = None,
    ) -> bool:
        """更新订阅源信息

        Args:
            feed_id: 源 ID
            title: 新标题（可选）
            category: 新分类（可选）

        Returns:
            是否更新成功
        """
        updates: list[str] = []
        params: list = []

        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if category is not None:
            updates.append("category = ?")
            params.append(category)

        if not updates:
            return False

        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(feed_id)

        cursor = self.conn.cursor()
        cursor.execute(
            f"UPDATE feeds SET {', '.join(updates)} WHERE id = ?", params
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def remove_feed(self, feed_id: int) -> bool:
        """删除订阅源及其所有文章

        Args:
            feed_id: 源 ID

        Returns:
            是否删除成功
        """
        cursor = self.conn.cursor()
        # 先删除关联文章（外键级联删除会处理，但显式删除更安全）
        cursor.execute("DELETE FROM articles WHERE feed_id = ?", (feed_id,))
        cursor.execute("DELETE FROM feeds WHERE id = ?", (feed_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_feed(self, feed_id: int) -> Optional[dict]:
        """获取单个订阅源信息

        Args:
            feed_id: 源 ID

        Returns:
            源信息字典，不存在则返回 None
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM feeds WHERE id = ?", (feed_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_feeds(self, category: Optional[str] = None) -> list[dict]:
        """获取所有订阅源

        Args:
            category: 按分类过滤（可选）

        Returns:
            源信息字典列表
        """
        cursor = self.conn.cursor()
        if category:
            cursor.execute(
                "SELECT * FROM feeds WHERE category = ? ORDER BY title",
                (category,),
            )
        else:
            cursor.execute("SELECT * FROM feeds ORDER BY title")
        return [dict(row) for row in cursor.fetchall()]

    def get_feed_with_unread_count(self) -> list[dict]:
        """获取所有订阅源及其未读文章数

        Returns:
            包含 unread_count 字段的源信息列表
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT f.*,
                   COUNT(CASE WHEN a.is_read = 0 THEN 1 END) as unread_count
            FROM feeds f
            LEFT JOIN articles a ON f.id = a.feed_id
            GROUP BY f.id
            ORDER BY f.title
        """)
        return [dict(row) for row in cursor.fetchall()]

    def update_feed_fetch_time(self, feed_id: int, success: bool = True) -> None:
        """更新订阅源的抓取时间和错误计数

        Args:
            feed_id: 源 ID
            success: 是否抓取成功
        """
        cursor = self.conn.cursor()
        if success:
            cursor.execute(
                "UPDATE feeds SET last_fetched = CURRENT_TIMESTAMP, error_count = 0 WHERE id = ?",
                (feed_id,),
            )
        else:
            cursor.execute(
                "UPDATE feeds SET error_count = error_count + 1 WHERE id = ?",
                (feed_id,),
            )
        self.conn.commit()

    def get_feed_url(self, feed_id: int) -> Optional[str]:
        """获取订阅源的 URL

        Args:
            feed_id: 源 ID

        Returns:
            Feed URL，不存在则返回 None
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT url FROM feeds WHERE id = ?", (feed_id,))
        row = cursor.fetchone()
        return row["url"] if row else None

    # ==================== 文章 CRUD ====================

    def add_article(
        self,
        feed_id: int,
        title: str,
        url: str,
        author: str = "",
        summary: str = "",
        content: str = "",
        published_at: Optional[str] = None,
        read_time: int = 0,
    ) -> Optional[int]:
        """添加文章（自动去重）

        Args:
            feed_id: 所属源 ID
            title: 文章标题
            url: 文章 URL
            author: 作者
            summary: 摘要
            content: 正文
            published_at: 发布时间
            read_time: 预估阅读时间（分钟）

        Returns:
            新文章 ID，如果已存在则返回 None
        """
        cursor = self.conn.cursor()

        # 基于 URL 去重
        existing = cursor.execute(
            "SELECT id FROM articles WHERE url = ?", (url,)
        ).fetchone()
        if existing:
            return None

        cursor.execute(
            """INSERT INTO articles
               (feed_id, title, url, author, summary, content, published_at, read_time)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (feed_id, title, url, author, summary, content, published_at, read_time),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_article(self, article_id: int) -> Optional[dict]:
        """获取单篇文章详情

        Args:
            article_id: 文章 ID

        Returns:
            文章详情字典，不存在则返回 None
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT a.*, f.title as feed_title, f.category as feed_category
            FROM articles a
            LEFT JOIN feeds f ON a.feed_id = f.id
            WHERE a.id = ?
        """, (article_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_articles(
        self,
        feed_id: Optional[int] = None,
        is_read: Optional[bool] = None,
        is_starred: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0,
        order_by: str = "published_at DESC",
    ) -> list[dict]:
        """获取文章列表，支持多种过滤条件

        Args:
            feed_id: 按源过滤
            is_read: 按已读状态过滤
            is_starred: 按收藏状态过滤
            limit: 返回数量限制
            offset: 偏移量
            order_by: 排序字段

        Returns:
            文章字典列表
        """
        conditions: list[str] = []
        params: list = []

        if feed_id is not None:
            conditions.append("a.feed_id = ?")
            params.append(feed_id)
        if is_read is not None:
            conditions.append("a.is_read = ?")
            params.append(1 if is_read else 0)
        if is_starred is not None:
            conditions.append("a.is_starred = ?")
            params.append(1 if is_starred else 0)

        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

        # 安全检查 order_by，防止 SQL 注入
        allowed_orders = {
            "published_at DESC", "published_at ASC",
            "fetched_at DESC", "fetched_at ASC",
            "title ASC", "title DESC",
        }
        if order_by not in allowed_orders:
            order_by = "published_at DESC"

        cursor = self.conn.cursor()
        cursor.execute(f"""
            SELECT a.*, f.title as feed_title, f.category as feed_category
            FROM articles a
            LEFT JOIN feeds f ON a.feed_id = f.id
            {where_clause}
            ORDER BY {order_by}
            LIMIT ? OFFSET ?
        """, params + [limit, offset])
        return [dict(row) for row in cursor.fetchall()]

    def mark_article_read(self, article_id: int, is_read: bool = True) -> bool:
        """标记文章已读/未读

        Args:
            article_id: 文章 ID
            is_read: 是否已读

        Returns:
            是否更新成功
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE articles SET is_read = ? WHERE id = ?",
            (1 if is_read else 0, article_id),
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def toggle_star(self, article_id: int) -> Optional[bool]:
        """切换文章收藏状态

        Args:
            article_id: 文章 ID

        Returns:
            切换后的收藏状态，文章不存在则返回 None
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT is_starred FROM articles WHERE id = ?", (article_id,)
        )
        row = cursor.fetchone()
        if not row:
            return None

        new_state = 0 if row["is_starred"] else 1
        cursor.execute(
            "UPDATE articles SET is_starred = ? WHERE id = ?",
            (new_state, article_id),
        )
        self.conn.commit()
        return bool(new_state)

    def mark_all_read(self, feed_id: Optional[int] = None) -> int:
        """批量标记已读

        Args:
            feed_id: 指定源的 ID，None 表示全部

        Returns:
            受影响的行数
        """
        cursor = self.conn.cursor()
        if feed_id is not None:
            cursor.execute(
                "UPDATE articles SET is_read = 1 WHERE feed_id = ? AND is_read = 0",
                (feed_id,),
            )
        else:
            cursor.execute(
                "UPDATE articles SET is_read = 1 WHERE is_read = 0"
            )
        self.conn.commit()
        return cursor.rowcount

    def update_article_ai(
        self, article_id: int, ai_summary: str = "", ai_tags: str = ""
    ) -> bool:
        """更新文章的 AI 分析结果

        Args:
            article_id: 文章 ID
            ai_summary: AI 生成的摘要
            ai_tags: AI 提取的标签（逗号分隔）

        Returns:
            是否更新成功
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE articles SET ai_summary = ?, ai_tags = ? WHERE id = ?",
            (ai_summary, ai_tags, article_id),
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_old_articles(self, feed_id: int, keep_count: int) -> int:
        """删除旧文章，只保留最新的 N 篇

        Args:
            feed_id: 源 ID
            keep_count: 保留的文章数量

        Returns:
            删除的文章数量
        """
        if keep_count <= 0:
            return 0

        cursor = self.conn.cursor()
        cursor.execute("""
            DELETE FROM articles WHERE feed_id = ? AND id NOT IN (
                SELECT id FROM articles WHERE feed_id = ?
                ORDER BY published_at DESC LIMIT ?
            )
        """, (feed_id, feed_id, keep_count))
        self.conn.commit()
        return cursor.rowcount

    # ==================== 全文搜索 ====================

    def search_articles(
        self,
        query: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        """使用 FTS5 全文搜索文章

        Args:
            query: 搜索关键词
            limit: 返回数量限制
            offset: 偏移量

        Returns:
            匹配的文章列表
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT a.*, f.title as feed_title, f.category as feed_category,
                   rank
            FROM articles_fts fts
            JOIN articles a ON fts.rowid = a.id
            LEFT JOIN feeds f ON a.feed_id = f.id
            WHERE articles_fts MATCH ?
            ORDER BY rank
            LIMIT ? OFFSET ?
        """, (query, limit, offset))
        return [dict(row) for row in cursor.fetchall()]

    def search_count(self, query: str) -> int:
        """获取搜索结果总数

        Args:
            query: 搜索关键词

        Returns:
            匹配的文章数量
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) as cnt FROM articles_fts WHERE articles_fts MATCH ?",
            (query,),
        )
        row = cursor.fetchone()
        return row["cnt"] if row else 0

    # ==================== 统计查询 ====================

    def get_stats(self) -> dict:
        """获取全局统计信息

        Returns:
            包含各项统计数据的字典
        """
        cursor = self.conn.cursor()

        # 总源数
        cursor.execute("SELECT COUNT(*) as cnt FROM feeds")
        total_feeds = cursor.fetchone()["cnt"]

        # 总文章数
        cursor.execute("SELECT COUNT(*) as cnt FROM articles")
        total_articles = cursor.fetchone()["cnt"]

        # 未读文章数
        cursor.execute("SELECT COUNT(*) as cnt FROM articles WHERE is_read = 0")
        unread_articles = cursor.fetchone()["cnt"]

        # 收藏文章数
        cursor.execute("SELECT COUNT(*) as cnt FROM articles WHERE is_starred = 1")
        starred_articles = cursor.fetchone()["cnt"]

        # 已有 AI 摘要的文章数
        cursor.execute(
            "SELECT COUNT(*) as cnt FROM articles WHERE ai_summary != ''"
        )
        ai_processed = cursor.fetchone()["cnt"]

        # 分类数
        cursor.execute("SELECT COUNT(*) as cnt FROM categories")
        total_categories = cursor.fetchone()["cnt"]

        # 最近24小时新增文章数
        cursor.execute("""
            SELECT COUNT(*) as cnt FROM articles
            WHERE fetched_at >= datetime('now', '-1 day')
        """)
        recent_articles = cursor.fetchone()["cnt"]

        return {
            "total_feeds": total_feeds,
            "total_articles": total_articles,
            "unread_articles": unread_articles,
            "starred_articles": starred_articles,
            "ai_processed": ai_processed,
            "total_categories": total_categories,
            "recent_articles": recent_articles,
        }

    def get_feed_stats(self, feed_id: int) -> dict:
        """获取单个源的统计信息

        Args:
            feed_id: 源 ID

        Returns:
            该源的统计数据字典
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT
                COUNT(*) as total_articles,
                COUNT(CASE WHEN is_read = 0 THEN 1 END) as unread_count,
                COUNT(CASE WHEN is_starred = 1 THEN 1 END) as starred_count,
                COUNT(CASE WHEN ai_summary != '' THEN 1 END) as ai_processed,
                MIN(published_at) as oldest_article,
                MAX(published_at) as newest_article
            FROM articles
            WHERE feed_id = ?
        """, (feed_id,))
        row = cursor.fetchone()
        return dict(row) if row else {}

    def get_category_stats(self) -> list[dict]:
        """获取各分类的统计信息

        Returns:
            分类统计列表
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT
                COALESCE(f.category, '未分类') as category,
                COUNT(DISTINCT f.id) as feed_count,
                COUNT(a.id) as article_count,
                COUNT(CASE WHEN a.is_read = 0 THEN 1 END) as unread_count
            FROM feeds f
            LEFT JOIN articles a ON f.id = a.feed_id
            GROUP BY COALESCE(f.category, '未分类')
            ORDER BY unread_count DESC
        """)
        return [dict(row) for row in cursor.fetchall()]

    def get_reading_history(self, days: int = 30) -> list[dict]:
        """获取阅读历史统计（按天）

        Args:
            days: 统计天数

        Returns:
            每日阅读统计列表
        """
        cursor = self.conn.cursor()
        cursor.execute(f"""
            SELECT
                DATE(fetched_at) as date,
                COUNT(*) as total,
                COUNT(CASE WHEN is_read = 1 THEN 1 END) as read_count
            FROM articles
            WHERE fetched_at >= datetime('now', '-{days} days')
            GROUP BY DATE(fetched_at)
            ORDER BY date DESC
        """)
        return [dict(row) for row in cursor.fetchall()]

    def get_article_count(self, feed_id: Optional[int] = None) -> int:
        """获取文章总数

        Args:
            feed_id: 指定源 ID（可选）

        Returns:
            文章数量
        """
        cursor = self.conn.cursor()
        if feed_id is not None:
            cursor.execute(
                "SELECT COUNT(*) as cnt FROM articles WHERE feed_id = ?",
                (feed_id,),
            )
        else:
            cursor.execute("SELECT COUNT(*) as cnt FROM articles")
        row = cursor.fetchone()
        return row["cnt"] if row else 0

    def get_unread_count(self, feed_id: Optional[int] = None) -> int:
        """获取未读文章数

        Args:
            feed_id: 指定源 ID（可选）

        Returns:
            未读文章数量
        """
        cursor = self.conn.cursor()
        if feed_id is not None:
            cursor.execute(
                "SELECT COUNT(*) as cnt FROM articles WHERE feed_id = ? AND is_read = 0",
                (feed_id,),
            )
        else:
            cursor.execute(
                "SELECT COUNT(*) as cnt FROM articles WHERE is_read = 0"
            )
        row = cursor.fetchone()
        return row["cnt"] if row else 0
