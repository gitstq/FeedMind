"""
CLI 入口模块 - Command Line Interface Module

使用 argparse 提供命令行接口，支持所有 FeedMind 功能。
"""

import argparse
import sys
import logging
from typing import Optional

from . import __version__
from .config import FeedMindConfig, get_config
from .reader import Reader


def _setup_logging(level: str = "INFO") -> None:
    """配置日志

    Args:
        level: 日志级别
    """
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _get_reader(config: Optional[FeedMindConfig] = None) -> Reader:
    """获取 Reader 引擎实例

    Args:
        config: 配置对象

    Returns:
        Reader 实例
    """
    cfg = config or get_config()
    _setup_logging(cfg.log_level)
    return Reader(cfg)


def cmd_add(args: argparse.Namespace) -> int:
    """添加 RSS 订阅源

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    url = args.url
    category = args.category or ""

    reader = _get_reader()
    try:
        result = reader.feeds.add_feed(url, category)
        if result["success"]:
            print(f"[成功] {result['message']}")
            if result.get("article_count"):
                print(f"  已获取 {result['article_count']} 篇文章")
            return 0
        else:
            print(f"[失败] {result['message']}")
            return 1
    finally:
        reader.close()


def cmd_remove(args: argparse.Namespace) -> int:
    """删除 RSS 订阅源

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    feed_id = args.id

    reader = _get_reader()
    try:
        result = reader.feeds.remove_feed(feed_id)
        if result["success"]:
            print(f"[成功] {result['message']}")
            return 0
        else:
            print(f"[失败] {result['message']}")
            return 1
    finally:
        reader.close()


def cmd_list(args: argparse.Namespace) -> int:
    """列出所有订阅源

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    reader = _get_reader()
    try:
        feeds = reader.feeds.list_feeds()

        if not feeds:
            print("暂无订阅源。使用 'feedmind add <url>' 添加。")
            return 0

        print(f"{'ID':<6} {'标题':<30} {'分类':<10} {'未读':<6} {'URL'}")
        print("-" * 80)

        for feed in feeds:
            feed_id = feed.get("id", "")
            title = feed.get("title", "未知")[:28]
            category = feed.get("category", "")[:8]
            unread = feed.get("unread_count", 0)
            url = feed.get("url", "")

            print(f"{feed_id:<6} {title:<30} {category:<10} {unread:<6} {url}")

        print(f"\n共 {len(feeds)} 个订阅源")
        return 0
    finally:
        reader.close()


def cmd_refresh(args: argparse.Namespace) -> int:
    """刷新订阅源

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    source_id = args.source_id

    reader = _get_reader()
    try:
        if source_id:
            result = reader.refresh.refresh_feed(source_id)
        else:
            print("正在刷新所有订阅源...")
            result = reader.refresh.refresh_all()

        if result["success"]:
            print(f"[成功] {result['message']}")
        else:
            print(f"[失败] {result['message']}")
            return 1
        return 0
    finally:
        reader.close()


def cmd_search(args: argparse.Namespace) -> int:
    """搜索文章

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    query = args.query

    reader = _get_reader()
    try:
        result = reader.search.search_with_count(query, limit=20)

        if not result["results"]:
            print(f"未找到与 '{query}' 相关的文章")
            return 0

        print(f"搜索 '{query}' - 共 {result['total']} 条结果\n")
        print(f"{'ID':<6} {'标题':<40} {'来源':<15} {'时间'}")
        print("-" * 80)

        for article in result["results"]:
            article_id = article.get("id", "")
            title = article.get("title", "无标题")[:38]
            feed_title = article.get("feed_title", "")[:13]
            published = article.get("published_at", "")[:16]

            print(f"{article_id:<6} {title:<40} {feed_title:<15} {published}")

        return 0
    finally:
        reader.close()


def cmd_tui(args: argparse.Namespace) -> int:
    """启动 TUI 界面

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    config = get_config()
    reader = _get_reader(config)

    try:
        from .tui import run_tui
        run_tui(reader, theme=config.tui_theme)
    except ImportError as e:
        print(f"[错误] {e}")
        return 1
    finally:
        reader.close()

    return 0


def cmd_web(args: argparse.Namespace) -> int:
    """启动 Web 服务

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    config = get_config()
    reader = _get_reader(config)

    try:
        from .web import run_web
        port = args.port or config.web_port
        host = args.host or config.web_host
        run_web(reader, host=host, port=port, debug=config.web_debug)
    except ImportError as e:
        print(f"[错误] {e}")
        return 1
    finally:
        reader.close()

    return 0


def cmd_import(args: argparse.Namespace) -> int:
    """导入 OPML 文件

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    file_path = args.opml_file

    reader = _get_reader()
    try:
        result = reader.feeds.import_opml(file_path)
        if result["success"]:
            print(f"[成功] {result['message']}")
        else:
            print(f"[失败] {result['message']}")
            return 1
        return 0
    finally:
        reader.close()


def cmd_export(args: argparse.Namespace) -> int:
    """导出 OPML 文件

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    file_path = args.opml_file

    reader = _get_reader()
    try:
        result = reader.feeds.export_opml(file_path)
        if result["success"]:
            print(f"[成功] {result['message']}")
        else:
            print(f"[失败] {result['message']}")
            return 1
        return 0
    finally:
        reader.close()


def cmd_stats(args: argparse.Namespace) -> int:
    """显示统计信息

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    reader = _get_reader()
    try:
        print(reader.stats.format_stats())

        # 分类统计
        cat_stats = reader.stats.get_category_stats()
        if cat_stats:
            print("\n分类统计:")
            print(f"{'分类':<12} {'源数':<8} {'文章数':<8} {'未读':<8}")
            print("-" * 40)
            for cat in cat_stats:
                print(
                    f"{cat['category']:<12} "
                    f"{cat['feed_count']:<8} "
                    f"{cat['article_count']:<8} "
                    f"{cat['unread_count']:<8}"
                )

        return 0
    finally:
        reader.close()


def cmd_config(args: argparse.Namespace) -> int:
    """显示/修改配置

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    config = get_config()

    if args.set_key and args.set_value is not None:
        # 修改配置
        key = args.set_key
        value = args.set_value

        if hasattr(config, key):
            setattr(config, key, value)
            config.save_to_file()
            print(f"[成功] 已更新配置: {key} = {value}")
            return 0
        else:
            print(f"[错误] 未知的配置项: {key}")
            return 1
    else:
        # 显示配置
        print(config)
        print()

        # 验证配置
        issues = config.validate()
        if issues:
            print("[警告] 配置存在问题:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("[OK] 配置验证通过")

        return 0


def cmd_version(args: argparse.Namespace) -> int:
    """显示版本信息

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    print(f"FeedMind v{__version__}")
    print(f"作者: {__import__('feedmind').__author__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器

    Returns:
        ArgumentParser 实例
    """
    parser = argparse.ArgumentParser(
        prog="feedmind",
        description="FeedMind - 轻量级AI驱动RSS智能阅读引擎",
        epilog="示例: feedmind add https://example.com/feed.xml 科技",
    )

    parser.add_argument(
        "-v", "--version",
        action="store_true",
        help="显示版本信息",
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # add 子命令
    add_parser = subparsers.add_parser("add", help="添加RSS订阅源")
    add_parser.add_argument("url", help="RSS源URL")
    add_parser.add_argument("category", nargs="?", default="", help="分类名称")

    # remove 子命令
    remove_parser = subparsers.add_parser("remove", help="删除RSS订阅源")
    remove_parser.add_argument("id", type=int, help="源ID")

    # list 子命令
    subparsers.add_parser("list", help="列出所有订阅源")

    # refresh 子命令
    refresh_parser = subparsers.add_parser("refresh", help="刷新订阅源")
    refresh_parser.add_argument(
        "source_id", nargs="?", type=int, default=None, help="源ID（不指定则刷新全部）"
    )

    # search 子命令
    search_parser = subparsers.add_parser("search", help="搜索文章")
    search_parser.add_argument("query", help="搜索关键词")

    # tui 子命令
    subparsers.add_parser("tui", help="启动TUI界面")

    # web 子命令
    web_parser = subparsers.add_parser("web", help="启动Web服务")
    web_parser.add_argument("--host", default=None, help="绑定地址")
    web_parser.add_argument("--port", type=int, default=None, help="端口号")

    # import 子命令
    import_parser = subparsers.add_parser("import", help="导入OPML文件")
    import_parser.add_argument("opml_file", help="OPML文件路径")

    # export 子命令
    export_parser = subparsers.add_parser("export", help="导出OPML文件")
    export_parser.add_argument("opml_file", help="输出文件路径")

    # stats 子命令
    subparsers.add_parser("stats", help="显示统计信息")

    # config 子命令
    config_parser = subparsers.add_parser("config", help="显示/修改配置")
    config_parser.add_argument("--set", dest="set_key", help="配置项名称")
    config_parser.add_argument("--value", dest="set_value", help="配置值")

    # version 子命令
    subparsers.add_parser("version", help="显示版本信息")

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI 主入口

    Args:
        argv: 命令行参数列表，None 则使用 sys.argv

    Returns:
        退出码（0 成功，非 0 失败）
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    # 处理 -v/--version 快捷选项
    if args.version:
        return cmd_version(args)

    # 无子命令时显示帮助
    if not args.command:
        parser.print_help()
        return 0

    # 子命令映射
    command_map = {
        "add": cmd_add,
        "remove": cmd_remove,
        "list": cmd_list,
        "refresh": cmd_refresh,
        "search": cmd_search,
        "tui": cmd_tui,
        "web": cmd_web,
        "import": cmd_import,
        "export": cmd_export,
        "stats": cmd_stats,
        "config": cmd_config,
        "version": cmd_version,
    }

    handler = command_map.get(args.command)
    if handler:
        try:
            return handler(args)
        except KeyboardInterrupt:
            print("\n操作已取消")
            return 130
        except Exception as e:
            print(f"[错误] {e}")
            return 1
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
