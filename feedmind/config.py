"""
配置管理模块 - Configuration Management Module

使用 dataclass 定义配置项，支持环境变量覆盖。
所有配置均可通过环境变量或配置文件修改。
"""

import os
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional


# 默认配置文件路径
DEFAULT_CONFIG_DIR = Path.home() / ".feedmind"
DEFAULT_CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.json"
DEFAULT_DB_PATH = DEFAULT_CONFIG_DIR / "feedmind.db"


@dataclass
class FeedMindConfig:
    """FeedMind 主配置类

    所有配置项均可通过环境变量覆盖，环境变量名前缀为 FEEDMIND_。
    例如：FEEDMIND_DB_PATH, FEEDMIND_AI_PROVIDER 等。
    """

    # ===== 数据库配置 =====
    # 数据库文件路径，默认 ~/.feedmind/feedmind.db
    db_path: str = str(DEFAULT_DB_PATH)

    # ===== AI 配置 =====
    # AI 提供商：openai / anthropic / local
    ai_provider: str = "openai"
    # OpenAI API 密钥（从环境变量 OPENAI_API_KEY 读取）
    openai_api_key: str = ""
    # OpenAI 模型名称
    openai_model: str = "gpt-4o-mini"
    # Anthropic API 密钥（从环境变量 ANTHROPIC_API_KEY 读取）
    anthropic_api_key: str = ""
    # Anthropic 模型名称
    anthropic_model: str = "claude-3-5-sonnet-20241022"
    # 本地 LLM 服务地址（Ollama 兼容）
    local_llm_url: str = "http://localhost:11434"
    # 本地 LLM 模型名称
    local_llm_model: str = "qwen2.5:7b"
    # AI 处理的最大 token 数
    ai_max_tokens: int = 500
    # 是否启用 AI 功能（关闭后跳过所有AI处理）
    ai_enabled: bool = True

    # ===== 刷新配置 =====
    # 自动刷新间隔（分钟），0 表示禁用自动刷新
    refresh_interval: int = 30
    # 单次刷新超时时间（秒）
    refresh_timeout: int = 30
    # 最大重试次数
    max_retries: int = 3
    # 每个源最多保留文章数（0 表示不限制）
    max_articles_per_feed: int = 0

    # ===== Web 服务配置 =====
    # Web 服务端口
    web_port: int = 8080
    # Web 服务绑定地址
    web_host: str = "127.0.0.1"
    # 是否启用调试模式
    web_debug: bool = False

    # ===== TUI 配置 =====
    # TUI 配色方案：dark / light / mono
    tui_theme: str = "dark"
    # 每页显示文章数
    tui_page_size: int = 50

    # ===== 代理配置 =====
    # HTTP 代理地址（可选）
    http_proxy: str = ""
    # HTTPS 代理地址（可选）
    https_proxy: str = ""

    # ===== 高级配置 =====
    # User-Agent 字符串
    user_agent: str = "FeedMind/1.0 (https://github.com/gitstq/feedmind)"
    # 请求超时时间（秒）
    request_timeout: int = 15
    # 日志级别：DEBUG / INFO / WARNING / ERROR
    log_level: str = "INFO"

    def __post_init__(self) -> None:
        """初始化后从环境变量覆盖配置"""
        self._load_from_env()

    def _load_from_env(self) -> None:
        """从环境变量加载配置，环境变量前缀为 FEEDMIND_"""
        env_mapping = {
            "FEEDMIND_DB_PATH": "db_path",
            "FEEDMIND_AI_PROVIDER": "ai_provider",
            "FEEDMIND_OPENAI_API_KEY": "openai_api_key",
            "FEEDMIND_OPENAI_MODEL": "openai_model",
            "FEEDMIND_ANTHROPIC_API_KEY": "anthropic_api_key",
            "FEEDMIND_ANTHROPIC_MODEL": "anthropic_model",
            "FEEDMIND_LOCAL_LLM_URL": "local_llm_url",
            "FEEDMIND_LOCAL_LLM_MODEL": "local_llm_model",
            "FEEDMIND_AI_MAX_TOKENS": "ai_max_tokens",
            "FEEDMIND_AI_ENABLED": "ai_enabled",
            "FEEDMIND_REFRESH_INTERVAL": "refresh_interval",
            "FEEDMIND_REFRESH_TIMEOUT": "refresh_timeout",
            "FEEDMIND_MAX_RETRIES": "max_retries",
            "FEEDMIND_MAX_ARTICLES_PER_FEED": "max_articles_per_feed",
            "FEEDMIND_WEB_PORT": "web_port",
            "FEEDMIND_WEB_HOST": "web_host",
            "FEEDMIND_WEB_DEBUG": "web_debug",
            "FEEDMIND_TUI_THEME": "tui_theme",
            "FEEDMIND_TUI_PAGE_SIZE": "tui_page_size",
            "FEEDMIND_HTTP_PROXY": "http_proxy",
            "FEEDMIND_HTTPS_PROXY": "https_proxy",
            "FEEDMIND_USER_AGENT": "user_agent",
            "FEEDMIND_REQUEST_TIMEOUT": "request_timeout",
            "FEEDMIND_LOG_LEVEL": "log_level",
        }

        # 特殊处理：API 密钥优先从专用环境变量读取
        if os.environ.get("OPENAI_API_KEY"):
            self.openai_api_key = os.environ["OPENAI_API_KEY"]
        if os.environ.get("ANTHROPIC_API_KEY"):
            self.anthropic_api_key = os.environ["ANTHROPIC_API_KEY"]

        for env_var, attr_name in env_mapping.items():
            value = os.environ.get(env_var)
            if value is not None:
                self._set_attribute(attr_name, value)

    def _set_attribute(self, attr_name: str, value: str) -> None:
        """根据属性类型设置值，自动进行类型转换"""
        current_value = getattr(self, attr_name)
        if isinstance(current_value, bool):
            setattr(self, attr_name, value.lower() in ("true", "1", "yes", "on"))
        elif isinstance(current_value, int):
            try:
                setattr(self, attr_name, int(value))
            except ValueError:
                pass  # 类型转换失败时保持默认值
        else:
            setattr(self, attr_name, value)

    def save_to_file(self, path: Optional[str] = None) -> None:
        """保存配置到 JSON 文件

        Args:
            path: 配置文件路径，默认为 ~/.feedmind/config.json
        """
        config_path = Path(path) if path else DEFAULT_CONFIG_FILE
        config_path.parent.mkdir(parents=True, exist_ok=True)

        # 不保存 API 密钥到配置文件（安全考虑）
        data = asdict(self)
        sensitive_keys = {"openai_api_key", "anthropic_api_key"}
        for key in sensitive_keys:
            if key in data and data[key]:
                data[key] = data[key][:8] + "..." if len(data[key]) > 8 else "***"

        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def load_from_file(cls, path: Optional[str] = None) -> "FeedMindConfig":
        """从 JSON 文件加载配置

        Args:
            path: 配置文件路径，默认为 ~/.feedmind/config.json

        Returns:
            FeedMindConfig 实例
        """
        config_path = Path(path) if path else DEFAULT_CONFIG_FILE
        config = cls()

        if not config_path.exists():
            return config

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            for key, value in data.items():
                if hasattr(config, key):
                    setattr(config, key, value)
        except (json.JSONDecodeError, IOError) as e:
            print(f"[警告] 加载配置文件失败: {e}")

        # 环境变量优先级高于配置文件
        config._load_from_env()
        return config

    def ensure_data_dir(self) -> Path:
        """确保数据目录存在，返回数据库路径的父目录"""
        db_path = Path(self.db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return db_path.parent

    def get_effective_ai_key(self) -> str:
        """获取当前 AI 提供商对应的有效 API 密钥"""
        if self.ai_provider == "openai":
            return self.openai_api_key
        elif self.ai_provider == "anthropic":
            return self.anthropic_api_key
        return ""

    def validate(self) -> list[str]:
        """验证配置的有效性，返回问题列表

        Returns:
            配置问题列表，空列表表示配置有效
        """
        issues: list[str] = []

        # 验证 AI 配置
        if self.ai_enabled:
            if self.ai_provider == "openai" and not self.openai_api_key:
                issues.append("AI 提供商为 OpenAI 但未设置 OPENAI_API_KEY")
            elif self.ai_provider == "anthropic" and not self.anthropic_api_key:
                issues.append("AI 提供商为 Anthropic 但未设置 ANTHROPIC_API_KEY")
            elif self.ai_provider == "local":
                if not self.local_llm_url:
                    issues.append("AI 提供商为 local 但未设置本地 LLM 地址")

        # 验证端口范围
        if not (1 <= self.web_port <= 65535):
            issues.append(f"Web 端口 {self.web_port} 不在有效范围内 (1-65535)")

        # 验证刷新间隔
        if self.refresh_interval < 0:
            issues.append("刷新间隔不能为负数")

        # 验证 TUI 配色方案
        valid_themes = {"dark", "light", "mono"}
        if self.tui_theme not in valid_themes:
            issues.append(f"无效的 TUI 配色方案: {self.tui_theme}，可选: {valid_themes}")

        return issues

    def __str__(self) -> str:
        """返回配置摘要（隐藏敏感信息）"""
        lines = [
            "FeedMind 配置:",
            f"  数据库路径: {self.db_path}",
            f"  AI 提供商: {self.ai_provider}",
            f"  AI 启用: {self.ai_enabled}",
            f"  刷新间隔: {self.refresh_interval} 分钟",
            f"  Web 端口: {self.web_port}",
            f"  TUI 主题: {self.tui_theme}",
        ]
        return "\n".join(lines)


def get_config(config_path: Optional[str] = None) -> FeedMindConfig:
    """获取全局配置实例（便捷函数）

    优先级：环境变量 > 配置文件 > 默认值

    Args:
        config_path: 可选的配置文件路径

    Returns:
        FeedMindConfig 实例
    """
    return FeedMindConfig.load_from_file(config_path)
