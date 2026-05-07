# -*- coding: utf-8 -*-
"""
配置加载模块
支持环境变量和YAML配置文件
"""
import os
import yaml
from pathlib import Path
from typing import Optional

from .exceptions import ConfigError


class Config:
    """配置管理类"""

    DEFAULT_API_URL = "https://www.dmxapi.cn/v1/images/generations"
    ENV_API_KEY = "DMXAPI_KEY"
    ENV_API_URL = "DMXAPI_URL"

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置

        Args:
            config_path: 配置文件路径，默认为 config/default.yaml
        """
        self._config_data = {}
        self._load_config(config_path)

    def _load_config(self, config_path: Optional[str] = None):
        """加载配置"""
        # 优先级: 环境变量 > 配置文件 > 默认值

        # 1. 加载配置文件
        if config_path is None:
            # 查找默认配置文件
            default_paths = [
                Path(__file__).parent.parent / "config" / "default.yaml",
                Path.cwd() / "config" / "default.yaml",
                Path.home() / ".image-gen-skill" / "config.yaml"
            ]
            for p in default_paths:
                if p.exists():
                    config_path = str(p)
                    break

        if config_path and Path(config_path).exists():
            with open(config_path, "r", encoding="utf-8") as f:
                self._config_data = yaml.safe_load(f) or {}

        # 2. 环境变量覆盖
        if os.getenv(self.ENV_API_KEY):
            self._config_data["api_key"] = os.getenv(self.ENV_API_KEY)
        if os.getenv(self.ENV_API_URL):
            self._config_data["api_url"] = os.getenv(self.ENV_API_URL)

    @property
    def api_key(self) -> str:
        """获取API Key"""
        key = self._config_data.get("api_key")
        if not key:
            raise ConfigError(
                f"API Key未配置。请设置环境变量 {self.ENV_API_KEY} "
                f"或在配置文件中配置 api_key"
            )
        return key

    @property
    def api_url(self) -> str:
        """获取API URL"""
        return self._config_data.get("api_url", self.DEFAULT_API_URL)

    @property
    def default_model(self) -> str:
        """获取默认模型"""
        return self._config_data.get("default_model", "gpt-image-2")

    @property
    def default_size(self) -> str:
        """获取默认尺寸"""
        return self._config_data.get("default_size", "1024x1024")

    @property
    def default_quality(self) -> str:
        """获取默认质量"""
        return self._config_data.get("default_quality", "high")

    @property
    def default_format(self) -> str:
        """获取默认格式"""
        return self._config_data.get("default_format", "png")

    @property
    def output_dir(self) -> str:
        """获取输出目录"""
        return self._config_data.get("output_dir", ".")

    @property
    def timeout(self) -> int:
        """获取请求超时时间（秒）"""
        return self._config_data.get("timeout", 120)

    @property
    def max_retries(self) -> int:
        """获取最大重试次数"""
        return self._config_data.get("max_retries", 3)

    def get(self, key: str, default=None):
        """获取配置项"""
        return self._config_data.get(key, default)
