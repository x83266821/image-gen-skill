# -*- coding: utf-8 -*-
"""
自定义异常类
"""
from typing import List, Optional


class ImageGenError(Exception):
    """图像生成基础异常"""
    pass


class ConfigError(ImageGenError):
    """配置错误"""
    pass


class APIError(ImageGenError):
    """API调用错误"""

    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class ValidationError(ImageGenError):
    """参数验证错误"""

    def __init__(self, errors: List[str]):
        super().__init__(f"参数验证失败: {', '.join(errors)}")
        self.errors = errors
