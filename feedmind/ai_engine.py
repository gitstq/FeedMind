"""
AI 引擎模块 - AI Engine Module

提供统一的 AI 接口，支持多种后端：
- OpenAI（GPT-4o-mini）
- Anthropic（Claude）
- 本地 LLM（Ollama 兼容）

功能：文章摘要生成、标签提取、文章分类。
支持 Token 计数、成本估算和批量处理。
"""

import json
import logging
import urllib.request
import urllib.error
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class AIResult:
    """AI 处理结果"""
    summary: str = ""
    tags: list[str] = field(default_factory=list)
    category: str = ""
    tokens_used: int = 0
    cost_usd: float = 0.0
    error: str = ""


@dataclass
class TokenUsage:
    """Token 使用统计"""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class AIBackend(ABC):
    """AI 后端抽象基类

    所有 AI 后端必须实现此接口，确保统一的调用方式。
    """

    @abstractmethod
    def generate_summary(self, text: str, max_tokens: int = 500) -> str:
        """生成文章摘要

        Args:
            text: 文章正文
            max_tokens: 最大生成 token 数

        Returns:
            摘要文本
        """
        ...

    @abstractmethod
    def extract_tags(self, text: str, max_tags: int = 5) -> list[str]:
        """提取文章标签

        Args:
            text: 文章正文
            max_tags: 最大标签数

        Returns:
            标签列表
        """
        ...

    @abstractmethod
    def classify_article(self, text: str, categories: Optional[list[str]] = None) -> str:
        """对文章进行分类

        Args:
            text: 文章正文
            categories: 可选的分类列表

        Returns:
            分类名称
        """
        ...

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """估算文本的 Token 数量

        Args:
            text: 输入文本

        Returns:
            估算的 token 数
        """
        ...

    @abstractmethod
    def estimate_cost(self, text: str) -> float:
        """估算处理文本的成本（美元）

        Args:
            text: 输入文本

        Returns:
            估算成本
        """
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        """后端名称"""
        ...


class OpenAIBackend(AIBackend):
    """OpenAI 后端（支持 GPT-4o-mini 等模型）

    使用 OpenAI Chat Completions API。
    """

    # 模型定价（每 1K tokens，美元）
    MODEL_PRICING = {
        "gpt-4o-mini": {"prompt": 0.00015, "completion": 0.0006},
        "gpt-4o": {"prompt": 0.005, "completion": 0.015},
        "gpt-3.5-turbo": {"prompt": 0.0005, "completion": 0.0015},
    }

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        base_url: str = "https://api.openai.com/v1",
        timeout: int = 30,
    ) -> None:
        """初始化 OpenAI 后端

        Args:
            api_key: OpenAI API 密钥
            model: 模型名称
            base_url: API 基础 URL（支持自定义端点）
            timeout: 请求超时时间
        """
        if not api_key:
            raise ValueError("OpenAI API 密钥不能为空")
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._last_usage = TokenUsage()

    @property
    def name(self) -> str:
        return f"OpenAI ({self.model})"

    def _make_request(self, messages: list[dict], max_tokens: int = 500) -> dict:
        """向 OpenAI API 发送请求

        Args:
            messages: 消息列表
            max_tokens: 最大生成 token 数

        Returns:
            API 响应字典

        Raises:
            RuntimeError: API 请求失败
        """
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.3,
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"OpenAI API 错误 ({e.code}): {error_body}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"OpenAI API 连接失败: {e.reason}")

        # 记录 token 使用量
        usage = result.get("usage", {})
        self._last_usage = TokenUsage(
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
        )

        return result

    def _extract_content(self, response: dict) -> str:
        """从 API 响应中提取文本内容"""
        try:
            return response["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError):
            return ""

    def generate_summary(self, text: str, max_tokens: int = 500) -> str:
        """生成文章摘要"""
        # 截断过长文本
        truncated = text[:3000] if len(text) > 3000 else text

        messages = [
            {
                "role": "system",
                "content": "你是一个专业的文章摘要助手。请用简洁的中文生成文章摘要，不超过200字。只输出摘要内容，不要添加任何前缀。",
            },
            {
                "role": "user",
                "content": f"请总结以下文章：\n\n{truncated}",
            },
        ]

        response = self._make_request(messages, max_tokens)
        return self._extract_content(response)

    def extract_tags(self, text: str, max_tags: int = 5) -> list[str]:
        """提取文章标签"""
        truncated = text[:2000] if len(text) > 2000 else text

        messages = [
            {
                "role": "system",
                "content": (
                    f"你是一个文章标签提取助手。请从文章中提取最多 {max_tags} 个关键词标签。"
                    "只输出标签，用逗号分隔，不要添加任何其他内容。"
                ),
            },
            {
                "role": "user",
                "content": f"请提取以下文章的标签：\n\n{truncated}",
            },
        ]

        response = self._make_request(messages, max_tokens=100)
        content = self._extract_content(response)
        if not content:
            return []

        # 解析标签
        tags = [tag.strip() for tag in content.split(",")]
        tags = [tag for tag in tags if tag][:max_tags]
        return tags

    def classify_article(
        self, text: str, categories: Optional[list[str]] = None
    ) -> str:
        """对文章进行分类"""
        truncated = text[:2000] if len(text) > 2000 else text

        default_categories = ["科技", "新闻", "财经", "文化", "教育", "生活", "娱乐", "体育", "开发", "其他"]

        cat_list = categories if categories else default_categories

        messages = [
            {
                "role": "system",
                "content": (
                    f"你是一个文章分类助手。请将文章归类到以下分类之一：{', '.join(cat_list)}。"
                    "只输出分类名称，不要添加任何其他内容。"
                ),
            },
            {
                "role": "user",
                "content": f"请分类以下文章：\n\n{truncated}",
            },
        ]

        response = self._make_request(messages, max_tokens=20)
        category = self._extract_content(response)

        # 验证分类是否在列表中
        if category not in cat_list:
            category = "其他"

        return category

    def count_tokens(self, text: str) -> int:
        """估算 Token 数量（OpenAI 约每 4 个字符 = 1 token）"""
        return len(text) // 4

    def estimate_cost(self, text: str) -> float:
        """估算处理成本"""
        pricing = self.MODEL_PRICING.get(self.model, {"prompt": 0.001, "completion": 0.002})
        input_tokens = self.count_tokens(text)
        # 估算输出 token 数
        output_tokens = min(500, input_tokens // 4)
        cost = (input_tokens / 1000) * pricing["prompt"] + (output_tokens / 1000) * pricing["completion"]
        return cost


class AnthropicBackend(AIBackend):
    """Anthropic 后端（支持 Claude 系列模型）

    使用 Anthropic Messages API。
    """

    MODEL_PRICING = {
        "claude-3-5-sonnet-20241022": {"prompt": 0.003, "completion": 0.015},
        "claude-3-haiku-20240307": {"prompt": 0.00025, "completion": 0.00125},
    }

    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-5-sonnet-20241022",
        timeout: int = 30,
    ) -> None:
        """初始化 Anthropic 后端

        Args:
            api_key: Anthropic API 密钥
            model: 模型名称
            timeout: 请求超时时间
        """
        if not api_key:
            raise ValueError("Anthropic API 密钥不能为空")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self._last_usage = TokenUsage()

    @property
    def name(self) -> str:
        return f"Anthropic ({self.model})"

    def _make_request(self, messages: list[dict], max_tokens: int = 500) -> dict:
        """向 Anthropic API 发送请求

        Args:
            messages: 消息列表（OpenAI 格式，自动转换）
            max_tokens: 最大生成 token 数

        Returns:
            API 响应字典
        """
        url = "https://api.anthropic.com/v1/messages"

        # 将 OpenAI 格式的消息转换为 Anthropic 格式
        system_msg = ""
        user_msgs: list[dict] = []

        for msg in messages:
            if msg["role"] == "system":
                system_msg = msg["content"]
            else:
                user_msgs.append({"role": msg["role"], "content": msg["content"]})

        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "system": system_msg,
            "messages": user_msgs,
            "temperature": 0.3,
        }

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Anthropic API 错误 ({e.code}): {error_body}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"Anthropic API 连接失败: {e.reason}")

        # 记录 token 使用量
        usage = result.get("usage", {})
        self._last_usage = TokenUsage(
            prompt_tokens=usage.get("input_tokens", 0),
            completion_tokens=usage.get("output_tokens", 0),
            total_tokens=usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
        )

        return result

    def _extract_content(self, response: dict) -> str:
        """从 Anthropic API 响应中提取文本"""
        try:
            return response["content"][0]["text"].strip()
        except (KeyError, IndexError):
            return ""

    def generate_summary(self, text: str, max_tokens: int = 500) -> str:
        """生成文章摘要"""
        truncated = text[:3000] if len(text) > 3000 else text

        messages = [
            {
                "role": "system",
                "content": "你是一个专业的文章摘要助手。请用简洁的中文生成文章摘要，不超过200字。只输出摘要内容，不要添加任何前缀。",
            },
            {
                "role": "user",
                "content": f"请总结以下文章：\n\n{truncated}",
            },
        ]

        response = self._make_request(messages, max_tokens)
        return self._extract_content(response)

    def extract_tags(self, text: str, max_tags: int = 5) -> list[str]:
        """提取文章标签"""
        truncated = text[:2000] if len(text) > 2000 else text

        messages = [
            {
                "role": "system",
                "content": (
                    f"你是一个文章标签提取助手。请从文章中提取最多 {max_tags} 个关键词标签。"
                    "只输出标签，用逗号分隔，不要添加任何其他内容。"
                ),
            },
            {
                "role": "user",
                "content": f"请提取以下文章的标签：\n\n{truncated}",
            },
        ]

        response = self._make_request(messages, max_tokens=100)
        content = self._extract_content(response)
        if not content:
            return []

        tags = [tag.strip() for tag in content.split(",")]
        tags = [tag for tag in tags if tag][:max_tags]
        return tags

    def classify_article(
        self, text: str, categories: Optional[list[str]] = None
    ) -> str:
        """对文章进行分类"""
        truncated = text[:2000] if len(text) > 2000 else text

        default_categories = ["科技", "新闻", "财经", "文化", "教育", "生活", "娱乐", "体育", "开发", "其他"]
        cat_list = categories if categories else default_categories

        messages = [
            {
                "role": "system",
                "content": (
                    f"你是一个文章分类助手。请将文章归类到以下分类之一：{', '.join(cat_list)}。"
                    "只输出分类名称，不要添加任何其他内容。"
                ),
            },
            {
                "role": "user",
                "content": f"请分类以下文章：\n\n{truncated}",
            },
        ]

        response = self._make_request(messages, max_tokens=20)
        category = self._extract_content(response)

        if category not in cat_list:
            category = "其他"

        return category

    def count_tokens(self, text: str) -> int:
        """估算 Token 数量（Anthropic 约每 3.5 个字符 = 1 token）"""
        return int(len(text) / 3.5)

    def estimate_cost(self, text: str) -> float:
        """估算处理成本"""
        pricing = self.MODEL_PRICING.get(
            self.model, {"prompt": 0.003, "completion": 0.015}
        )
        input_tokens = self.count_tokens(text)
        output_tokens = min(500, input_tokens // 4)
        cost = (input_tokens / 1000) * pricing["prompt"] + (output_tokens / 1000) * pricing["completion"]
        return cost


class LocalLLMBackend(AIBackend):
    """本地 LLM 后端（Ollama 兼容）

    通过 HTTP API 与本地运行的 Ollama 服务通信。
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5:7b",
        timeout: int = 60,
    ) -> None:
        """初始化本地 LLM 后端

        Args:
            base_url: Ollama 服务地址
            model: 模型名称
            timeout: 请求超时时间
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self._last_usage = TokenUsage()

    @property
    def name(self) -> str:
        return f"Local ({self.model})"

    def _make_request(self, prompt: str, max_tokens: int = 500) -> str:
        """向 Ollama API 发送请求

        Args:
            prompt: 提示文本
            max_tokens: 最大生成 token 数

        Returns:
            生成的文本
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": 0.3,
            },
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"本地 LLM API 错误 ({e.code}): {error_body}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"无法连接本地 LLM 服务 ({self.base_url}): {e.reason}")

        # 记录 token 使用量
        eval_count = result.get("eval_count", 0)
        prompt_count = result.get("prompt_eval_count", 0)
        self._last_usage = TokenUsage(
            prompt_tokens=prompt_count,
            completion_tokens=eval_count,
            total_tokens=prompt_count + eval_count,
        )

        return result.get("response", "").strip()

    def generate_summary(self, text: str, max_tokens: int = 500) -> str:
        """生成文章摘要"""
        truncated = text[:3000] if len(text) > 3000 else text
        prompt = (
            "你是一个专业的文章摘要助手。请用简洁的中文生成文章摘要，不超过200字。"
            f"只输出摘要内容。\n\n请总结以下文章：\n\n{truncated}"
        )
        return self._make_request(prompt, max_tokens)

    def extract_tags(self, text: str, max_tags: int = 5) -> list[str]:
        """提取文章标签"""
        truncated = text[:2000] if len(text) > 2000 else text
        prompt = (
            f"你是一个文章标签提取助手。请从文章中提取最多 {max_tags} 个关键词标签。"
            "只输出标签，用逗号分隔。\n\n"
            f"请提取以下文章的标签：\n\n{truncated}"
        )
        content = self._make_request(prompt, max_tokens=100)
        if not content:
            return []

        tags = [tag.strip() for tag in content.split(",")]
        tags = [tag for tag in tags if tag][:max_tags]
        return tags

    def classify_article(
        self, text: str, categories: Optional[list[str]] = None
    ) -> str:
        """对文章进行分类"""
        truncated = text[:2000] if len(text) > 2000 else text

        default_categories = ["科技", "新闻", "财经", "文化", "教育", "生活", "娱乐", "体育", "开发", "其他"]
        cat_list = categories if categories else default_categories

        prompt = (
            f"你是一个文章分类助手。请将文章归类到以下分类之一：{', '.join(cat_list)}。"
            "只输出分类名称。\n\n"
            f"请分类以下文章：\n\n{truncated}"
        )
        category = self._make_request(prompt, max_tokens=20)

        if category not in cat_list:
            category = "其他"

        return category

    def count_tokens(self, text: str) -> int:
        """估算 Token 数量"""
        return len(text) // 4

    def estimate_cost(self, text: str) -> float:
        """本地模型无成本"""
        return 0.0


class AIEngine:
    """AI 引擎统一入口

    根据配置选择合适的后端，提供统一的 AI 处理接口。
    """

    def __init__(self, backend: Optional[AIBackend] = None) -> None:
        """初始化 AI 引擎

        Args:
            backend: 可选的 AI 后端实例，为 None 时需要调用 setup()
        """
        self._backend: Optional[AIBackend] = backend
        self._total_tokens = 0
        self._total_cost = 0.0
        self._processed_count = 0

    def setup(
        self,
        provider: str = "openai",
        openai_key: str = "",
        openai_model: str = "gpt-4o-mini",
        anthropic_key: str = "",
        anthropic_model: str = "claude-3-5-sonnet-20241022",
        local_url: str = "http://localhost:11434",
        local_model: str = "qwen2.5:7b",
    ) -> None:
        """根据配置初始化 AI 后端

        Args:
            provider: AI 提供商（openai/anthropic/local）
            openai_key: OpenAI API 密钥
            openai_model: OpenAI 模型名称
            anthropic_key: Anthropic API 密钥
            anthropic_model: Anthropic 模型名称
            local_url: 本地 LLM 服务地址
            local_model: 本地 LLM 模型名称

        Raises:
            ValueError: 不支持的提供商
        """
        if provider == "openai":
            self._backend = OpenAIBackend(
                api_key=openai_key,
                model=openai_model,
            )
        elif provider == "anthropic":
            self._backend = AnthropicBackend(
                api_key=anthropic_key,
                model=anthropic_model,
            )
        elif provider == "local":
            self._backend = LocalLLMBackend(
                base_url=local_url,
                model=local_model,
            )
        else:
            raise ValueError(f"不支持的 AI 提供商: {provider}")

        logger.info("AI 引擎初始化完成: %s", self._backend.name)

    def _ensure_backend(self) -> AIBackend:
        """确保后端已初始化"""
        if self._backend is None:
            raise RuntimeError("AI 引擎未初始化，请先调用 setup() 或传入 backend 参数")
        return self._backend

    def generate_summary(self, text: str, max_tokens: int = 500) -> str:
        """生成文章摘要

        Args:
            text: 文章正文
            max_tokens: 最大生成 token 数

        Returns:
            摘要文本
        """
        backend = self._ensure_backend()
        try:
            result = backend.generate_summary(text, max_tokens)
            self._total_tokens += backend._last_usage.total_tokens
            self._processed_count += 1
            return result
        except Exception as e:
            logger.error("生成摘要失败: %s", e)
            return ""

    def extract_tags(self, text: str, max_tags: int = 5) -> list[str]:
        """提取文章标签

        Args:
            text: 文章正文
            max_tags: 最大标签数

        Returns:
            标签列表
        """
        backend = self._ensure_backend()
        try:
            result = backend.extract_tags(text, max_tags)
            self._total_tokens += backend._last_usage.total_tokens
            self._processed_count += 1
            return result
        except Exception as e:
            logger.error("提取标签失败: %s", e)
            return []

    def classify_article(
        self, text: str, categories: Optional[list[str]] = None
    ) -> str:
        """对文章进行分类

        Args:
            text: 文章正文
            categories: 可选的分类列表

        Returns:
            分类名称
        """
        backend = self._ensure_backend()
        try:
            result = backend.classify_article(text, categories)
            self._total_tokens += backend._last_usage.total_tokens
            self._processed_count += 1
            return result
        except Exception as e:
            logger.error("文章分类失败: %s", e)
            return "其他"

    def process_article(self, title: str, content: str) -> AIResult:
        """对文章进行完整的 AI 处理（摘要 + 标签 + 分类）

        Args:
            title: 文章标题
            content: 文章正文

        Returns:
            AIResult 处理结果
        """
        backend = self._ensure_backend()
        result = AIResult()

        # 组合标题和正文用于处理
        full_text = f"标题：{title}\n\n{content}" if title else content

        try:
            # 生成摘要
            result.summary = backend.generate_summary(full_text)
            self._total_tokens += backend._last_usage.total_tokens

            # 提取标签
            result.tags = backend.extract_tags(full_text)
            self._total_tokens += backend._last_usage.total_tokens

            # 分类
            result.category = backend.classify_article(full_text)
            self._total_tokens += backend._last_usage.total_tokens

            self._processed_count += 1
            result.tokens_used = self._total_tokens
            result.cost_usd = self._total_cost

        except Exception as e:
            result.error = str(e)
            logger.error("文章 AI 处理失败: %s", e)

        return result

    def process_batch(
        self,
        articles: list[dict],
        callback: Optional[callable] = None,
    ) -> list[AIResult]:
        """批量处理文章

        Args:
            articles: 文章字典列表，每个包含 title 和 content 字段
            callback: 处理完每篇文章后的回调函数

        Returns:
            AIResult 列表
        """
        results: list[AIResult] = []

        for i, article in enumerate(articles):
            title = article.get("title", "")
            content = article.get("content", "") or article.get("summary", "")

            result = self.process_article(title, content)
            results.append(result)

            if callback:
                callback(i, len(articles), result)

            # 简单的速率限制（避免 API 限流）
            import time
            time.sleep(0.5)

        return results

    def get_stats(self) -> dict:
        """获取 AI 引擎使用统计

        Returns:
            统计信息字典
        """
        return {
            "backend": self._backend.name if self._backend else "未初始化",
            "total_tokens": self._total_tokens,
            "total_cost": self._total_cost,
            "processed_count": self._processed_count,
        }

    @property
    def is_ready(self) -> bool:
        """AI 引擎是否已就绪"""
        return self._backend is not None
