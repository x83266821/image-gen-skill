# -*- coding: utf-8 -*-
"""
图像生成结果数据模型
"""
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class ImageResult:
    """图像生成结果"""

    success: bool
    image_bytes: Optional[bytes] = None
    image_url: Optional[str] = None
    saved_path: Optional[str] = None
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "success": self.success,
            "image_url": self.image_url,
            "saved_path": self.saved_path,
            "error": self.error,
            "metadata": self.metadata
        }

    def has_image(self) -> bool:
        """检查是否包含图像数据"""
        return self.image_bytes is not None or self.image_url is not None


@dataclass
class GenerationConfig:
    """生成参数配置"""

    prompt: str
    model: str = "gpt-image-2"
    size: str = "1024x1024"
    quality: str = "high"
    n: int = 1
    output_format: str = "png"
    moderation: str = "low"

    # 支持的尺寸选项
    VALID_SIZES = [
        "auto", "1024x1024", "1536x1024", "1024x1536",
        "2048x2048", "2048x1152", "3840x2160", "2160x3840"
    ]

    # 支持的质量选项
    VALID_QUALITIES = ["auto", "high", "medium", "low"]

    # 支持的输出格式
    VALID_FORMATS = ["png", "jpeg", "webp"]

    # 支持的审核强度
    VALID_MODERATIONS = ["auto", "low"]

    def to_payload(self) -> dict:
        """转换为API请求payload"""
        return {
            "model": self.model,
            "prompt": self.prompt,
            "n": self.n,
            "size": self.size,
            "output_format": self.output_format,
            "quality": self.quality,
            "moderation": self.moderation
        }

    def validate(self) -> List[str]:
        """验证参数，返回错误列表"""
        errors = []

        if not self.prompt or len(self.prompt.strip()) == 0:
            errors.append("prompt不能为空")
        elif len(self.prompt) > 32000:
            errors.append("prompt长度不能超过32000字符")

        if self.size not in self.VALID_SIZES:
            errors.append(f"size必须是以下值之一: {self.VALID_SIZES}")

        if self.quality not in self.VALID_QUALITIES:
            errors.append(f"quality必须是以下值之一: {self.VALID_QUALITIES}")

        if self.output_format not in self.VALID_FORMATS:
            errors.append(f"output_format必须是以下值之一: {self.VALID_FORMATS}")

        if self.moderation not in self.VALID_MODERATIONS:
            errors.append(f"moderation必须是以下值之一: {self.VALID_MODERATIONS}")

        if not (1 <= self.n <= 10):
            errors.append("n必须在1-10之间")

        return errors
