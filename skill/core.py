# -*- coding: utf-8 -*-
"""
图像生成核心类
"""
import base64
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Union

import requests

from .config import Config
from .models import ImageResult, GenerationConfig
from .exceptions import APIError, ValidationError


class ImageGenSkill:
    """图像生成技能"""

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化技能

        Args:
            config_path: 配置文件路径
        """
        self._config = Config(config_path)

    def generate(
        self,
        prompt: str,
        size: Optional[str] = None,
        quality: Optional[str] = None,
        n: int = 1,
        output_format: Optional[str] = None,
        moderation: Optional[str] = None,
        save: bool = True,
        output_dir: Optional[str] = None,
        filename: Optional[str] = None
    ) -> ImageResult:
        """
        生成图像

        Args:
            prompt: 图像描述文本
            size: 图像尺寸，默认使用配置中的默认值
            quality: 图像质量，默认使用配置中的默认值
            n: 生成数量（1-10）
            output_format: 输出格式，默认使用配置中的默认值
            moderation: 审核强度
            save: 是否保存到文件
            output_dir: 输出目录
            filename: 自定义文件名

        Returns:
            ImageResult: 生成结果
        """
        # 构建配置
        gen_config = GenerationConfig(
            prompt=prompt,
            model=self._config.default_model,
            size=size or self._config.default_size,
            quality=quality or self._config.default_quality,
            n=n,
            output_format=output_format or self._config.default_format,
            moderation=moderation or "low"
        )

        # 参数验证
        errors = gen_config.validate()
        if errors:
            return ImageResult(
                success=False,
                error=f"参数验证失败: {', '.join(errors)}"
            )

        # 调用API
        try:
            response = self._call_api(gen_config)
            return self._process_response(
                response,
                gen_config,
                save=save,
                output_dir=output_dir,
                filename=filename
            )
        except APIError as e:
            return ImageResult(
                success=False,
                error=str(e),
                metadata={"status_code": e.status_code}
            )

    def _call_api(self, config: GenerationConfig) -> dict:
        """调用API"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self._config.api_key}"
        }

        payload = config.to_payload()

        response = requests.post(
            self._config.api_url,
            headers=headers,
            json=payload,
            timeout=self._config.timeout
        )

        if response.status_code != 200:
            try:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", response.text)
            except:
                error_msg = response.text
            raise APIError(
                f"API调用失败: {error_msg}",
                status_code=response.status_code,
                response=error_data if 'error_data' in dir() else None
            )

        return response.json()

    def _process_response(
        self,
        response: dict,
        config: GenerationConfig,
        save: bool,
        output_dir: Optional[str],
        filename: Optional[str]
    ) -> ImageResult:
        """处理API响应"""
        if "data" not in response or not response["data"]:
            return ImageResult(
                success=False,
                error="响应数据格式异常",
                metadata={"response": response}
            )

        # 只处理第一张图片（n>1的情况可以扩展）
        item = response["data"][0]

        # 获取图像数据
        image_bytes = None
        image_url = None

        if item.get("b64_json"):
            image_bytes = base64.b64decode(item["b64_json"])
        elif item.get("url"):
            image_url = item["url"]
            # 下载图像
            img_response = requests.get(image_url, timeout=120)
            if img_response.status_code == 200:
                image_bytes = img_response.content

        if not image_bytes:
            return ImageResult(
                success=False,
                error="无法获取图像数据",
                metadata={"item": item}
            )

        # 保存文件
        saved_path = None
        if save:
            ext = config.output_format.lower()
            if ext == "jpeg":
                ext = "jpg"

            if filename:
                final_filename = filename if filename.endswith(f".{ext}") else f"{filename}.{ext}"
            else:
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                final_filename = f"generated_{ts}.{ext}"

            dir_path = Path(output_dir or self._config.output_dir)
            dir_path.mkdir(parents=True, exist_ok=True)
            saved_path = str(dir_path / final_filename)

            with open(saved_path, "wb") as f:
                f.write(image_bytes)

        return ImageResult(
            success=True,
            image_bytes=image_bytes,
            image_url=image_url,
            saved_path=saved_path,
            metadata={
                "model": config.model,
                "size": config.size,
                "quality": config.quality,
                "format": config.output_format,
                "prompt": config.prompt[:100] + "..." if len(config.prompt) > 100 else config.prompt
            }
        )

    def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = None,
        **kwargs
    ) -> ImageResult:
        """带重试的生成"""
        retries = max_retries or self._config.max_retries

        for attempt in range(retries):
            result = self.generate(prompt, **kwargs)
            if result.success:
                return result

            # 最后一次尝试不再等待
            if attempt < retries - 1:
                wait_time = 2 ** attempt  # 指数退避
                time.sleep(wait_time)

        return result

    def get_config(self) -> Config:
        """获取配置对象"""
        return self._config
