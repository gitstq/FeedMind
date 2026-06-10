"""
OPML 导入导出模块 - OPML Import/Export Module

支持 OPML 2.0 格式的订阅源导入和导出。
OPML (Outline Processor Markup Language) 是 RSS 阅读器之间
共享订阅源的标准格式。
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path
from typing import Optional


class OPMLManager:
    """OPML 文件管理器

    功能：
    - 解析 OPML XML 文件，提取订阅源信息
    - 生成 OPML XML 文件，导出订阅源
    - 支持分组和分类
    """

    # XML 命名空间
    OPML_NS = ""

    def parse_file(self, file_path: str) -> list[dict]:
        """解析 OPML 文件

        Args:
            file_path: OPML 文件路径

        Returns:
            订阅源信息字典列表，每个字典包含：
            - title: 源标题
            - url: Feed URL
            - site_url: 网站 URL
            - category: 分类/分组名称

        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 文件格式无效
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"OPML 文件不存在: {file_path}")

        try:
            tree = ET.parse(str(path))
        except ET.ParseError as e:
            raise ValueError(f"OPML 文件解析失败: {e}")

        root = tree.getroot()

        # OPML 根元素可能是 opml 或任意名称
        if root.tag.endswith("opml"):
            body = root.find("body")
        else:
            body = root.find(".//body")

        if body is None:
            raise ValueError("OPML 文件格式无效：缺少 body 元素")

        feeds: list[dict] = []
        self._parse_outlines(body, feeds, category="")

        return feeds

    def parse_string(self, xml_string: str) -> list[dict]:
        """解析 OPML XML 字符串

        Args:
            xml_string: OPML XML 字符串

        Returns:
            订阅源信息字典列表
        """
        try:
            root = ET.fromstring(xml_string)
        except ET.ParseError as e:
            raise ValueError(f"OPML XML 解析失败: {e}")

        if root.tag.endswith("opml"):
            body = root.find("body")
        else:
            body = root.find(".//body")

        if body is None:
            raise ValueError("OPML 格式无效：缺少 body 元素")

        feeds: list[dict] = []
        self._parse_outlines(body, feeds, category="")

        return feeds

    def _parse_outlines(
        self, parent, feeds: list[dict], category: str
    ) -> None:
        """递归解析 outline 元素

        OPML 中的 outline 可以嵌套，外层 outline 通常表示分类/分组，
        内层 outline 表示具体的订阅源。

        Args:
            parent: 父 XML 元素
            feeds: 输出的订阅源列表
            category: 当前分类名称
        """
        for outline in parent.findall("outline"):
            # 获取属性
            xml_url = outline.get("xmlUrl", "").strip()
            html_url = outline.get("htmlUrl", "").strip()
            title = outline.get("title", "").strip()
            text = outline.get("text", "").strip()

            # 如果有 xmlUrl，说明这是一个订阅源
            if xml_url:
                feed_title = title or text or xml_url
                feeds.append({
                    "title": feed_title,
                    "url": xml_url,
                    "site_url": html_url,
                    "category": category,
                })
            else:
                # 没有 xmlUrl，视为分类/分组，递归处理子元素
                group_name = title or text or category
                self._parse_outlines(outline, feeds, category=group_name)

    def generate(
        self,
        feeds: list[dict],
        output_path: str,
        title: str = "FeedMind Subscriptions",
    ) -> str:
        """生成 OPML 文件

        Args:
            feeds: 订阅源列表，每个字典应包含：
                   - title: 源标题
                   - url: Feed URL
                   - site_url: 网站 URL（可选）
                   - category: 分类（可选）
            output_path: 输出文件路径
            title: OPML 文档标题

        Returns:
            生成的 XML 字符串

        Raises:
            ValueError: 输出路径无效或源列表为空
        """
        if not feeds:
            raise ValueError("订阅源列表为空，无法生成 OPML")

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        # 按分类分组
        categories: dict[str, list[dict]] = {}
        uncategorized: list[dict] = []

        for feed in feeds:
            cat = feed.get("category", "").strip()
            if cat:
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(feed)
            else:
                uncategorized.append(feed)

        # 构建 XML
        opml = ET.Element("opml", version="2.0")
        head = ET.SubElement(opml, "head")
        ET.SubElement(head, "title").text = title
        ET.SubElement(head, "dateCreated").text = self._get_iso_timestamp()

        body = ET.SubElement(opml, "body")

        # 添加分类分组
        for cat_name, cat_feeds in sorted(categories.items()):
            group = ET.SubElement(body, "outline", text=cat_name, title=cat_name)
            for feed in cat_feeds:
                attrs = {
                    "type": "rss",
                    "text": feed.get("title", ""),
                    "title": feed.get("title", ""),
                    "xmlUrl": feed.get("url", ""),
                }
                if feed.get("site_url"):
                    attrs["htmlUrl"] = feed["site_url"]
                ET.SubElement(group, "outline", **attrs)

        # 添加未分类的源
        for feed in uncategorized:
            attrs = {
                "type": "rss",
                "text": feed.get("title", ""),
                "title": feed.get("title", ""),
                "xmlUrl": feed.get("url", ""),
            }
            if feed.get("site_url"):
                attrs["htmlUrl"] = feed["site_url"]
            ET.SubElement(body, "outline", **attrs)

        # 格式化 XML
        xml_str = ET.tostring(opml, encoding="unicode", xml_declaration=False)

        # 使用 minidom 进行美化格式化
        dom = minidom.parseString(f'<?xml version="1.0" encoding="UTF-8"?>\n{xml_str}')
        pretty_xml = dom.toprettyxml(indent="  ", encoding=None)

        # minidom 会添加额外的空行，清理一下
        lines = [line for line in pretty_xml.split("\n") if line.strip()]
        clean_xml = "\n".join(lines) + "\n"

        # 写入文件
        with open(output, "w", encoding="utf-8") as f:
            f.write(clean_xml)

        return clean_xml

    def generate_string(
        self,
        feeds: list[dict],
        title: str = "FeedMind Subscriptions",
    ) -> str:
        """生成 OPML XML 字符串（不写入文件）

        Args:
            feeds: 订阅源列表
            title: OPML 文档标题

        Returns:
            OPML XML 字符串
        """
        # 按分类分组
        categories: dict[str, list[dict]] = {}
        uncategorized: list[dict] = []

        for feed in feeds:
            cat = feed.get("category", "").strip()
            if cat:
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(feed)
            else:
                uncategorized.append(feed)

        opml = ET.Element("opml", version="2.0")
        head = ET.SubElement(opml, "head")
        ET.SubElement(head, "title").text = title
        ET.SubElement(head, "dateCreated").text = self._get_iso_timestamp()

        body = ET.SubElement(opml, "body")

        for cat_name, cat_feeds in sorted(categories.items()):
            group = ET.SubElement(body, "outline", text=cat_name, title=cat_name)
            for feed in cat_feeds:
                attrs = {
                    "type": "rss",
                    "text": feed.get("title", ""),
                    "title": feed.get("title", ""),
                    "xmlUrl": feed.get("url", ""),
                }
                if feed.get("site_url"):
                    attrs["htmlUrl"] = feed["site_url"]
                ET.SubElement(group, "outline", **attrs)

        for feed in uncategorized:
            attrs = {
                "type": "rss",
                "text": feed.get("title", ""),
                "title": feed.get("title", ""),
                "xmlUrl": feed.get("url", ""),
            }
            if feed.get("site_url"):
                attrs["htmlUrl"] = feed["site_url"]
            ET.SubElement(body, "outline", **attrs)

        xml_str = ET.tostring(opml, encoding="unicode", xml_declaration=False)
        dom = minidom.parseString(f'<?xml version="1.0" encoding="UTF-8"?>\n{xml_str}')
        pretty_xml = dom.toprettyxml(indent="  ", encoding=None)
        lines = [line for line in pretty_xml.split("\n") if line.strip()]
        return "\n".join(lines) + "\n"

    @staticmethod
    def _get_iso_timestamp() -> str:
        """获取当前时间的 ISO 8601 格式字符串

        Returns:
            ISO 8601 时间字符串
        """
        import datetime
        return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S%z")

    def validate_opml(self, file_path: str) -> dict:
        """验证 OPML 文件的有效性

        Args:
            file_path: OPML 文件路径

        Returns:
            验证结果字典，包含 valid, feed_count, categories, errors 字段
        """
        result = {
            "valid": True,
            "feed_count": 0,
            "categories": [],
            "errors": [],
        }

        path = Path(file_path)
        if not path.exists():
            result["valid"] = False
            result["errors"].append(f"文件不存在: {file_path}")
            return result

        try:
            feeds = self.parse_file(file_path)
            result["feed_count"] = len(feeds)
            result["categories"] = sorted(set(
                f["category"] for f in feeds if f.get("category")
            ))
        except Exception as e:
            result["valid"] = False
            result["errors"].append(str(e))

        return result
