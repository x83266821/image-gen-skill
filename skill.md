# Image Gen Skill

AI图像生成技能，通过GPT-image-2模型生成图像。

---

## 快速开始

### 1. 配置API Key

**方式一：环境变量（推荐）**

```bash
# Windows CMD
set DMXAPI_KEY=your_api_key_here

# Windows PowerShell
$env:DMXAPI_KEY="your_api_key_here"

# Linux/Mac
export DMXAPI_KEY=your_api_key_here
```

**方式二：配置文件**

编辑 `config/default.yaml`：

```yaml
api_key: "your_api_key_here"
```

### 2. 基本使用

```bash
cd E:\fl-file\basePy\image-gen-skill

# 生成图像
python -m cli.main generate --prompt "一只可爱的猫咪"

# 指定输出目录
python -m cli.main generate --prompt "夕阳下的海滩" --output ./my_images

# 指定文件名
python -m cli.main generate --prompt "星空" --filename stars.png

# JSON格式输出
python -m cli.main generate --prompt "山水画" --json
```

---

## 命令行参数

```
python -m cli.main generate [OPTIONS]
```

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--prompt` | `-p` | 图像描述文本（必填） | - |
| `--size` | `-s` | 图像尺寸 | `1024x1024` |
| `--quality` | `-q` | 图像质量 | `high` |
| `--format` | `-f` | 输出格式 | `png` |
| `--n` | - | 生成数量(1-10) | `1` |
| `--output` | `-o` | 输出目录 | `./output` |
| `--filename` | - | 自定义文件名 | 自动生成 |
| `--no-save` | - | 不保存文件 | `false` |
| `--json` | - | JSON格式输出 | `false` |
| `--config` | - | 配置文件路径 | `config/default.yaml` |

### 支持的尺寸

| 尺寸 | 说明 |
|------|------|
| `auto` | 自动选择 |
| `1024x1024` | 正方形 |
| `1536x1024` | 横版 3:2 |
| `1024x1536` | 竖版 2:3 |
| `2048x2048` | 2K正方形 |
| `2048x1152` | 2K横版 16:9 |
| `3840x2160` | 4K横版 16:9 |
| `2160x3840` | 4K竖版 9:16 |

### 支持的质量

| 质量 | 说明 |
|------|------|
| `auto` | 自动选择 |
| `high` | 高质量 |
| `medium` | 中等质量 |
| `low` | 低质量（更快） |

### 支持的格式

| 格式 | 说明 |
|------|------|
| `png` | 无损格式（默认） |
| `jpeg` | 压缩格式 |
| `webp` | 现代格式 |

---

## Python模块调用

### 基本使用

```python
from skill import ImageGenSkill

# 初始化
skill = ImageGenSkill()

# 生成图像
result = skill.generate(
    prompt="一只可爱的猫咪在阳光下",
    size="1024x1024",
    quality="high"
)

# 检查结果
if result.success:
    print(f"保存路径: {result.saved_path}")
    print(f"图像大小: {len(result.image_bytes)} bytes")
else:
    print(f"错误: {result.error}")
```

### 获取图像数据

```python
result = skill.generate(
    prompt="描述内容",
    save=False  # 不保存文件
)

if result.success:
    image_bytes = result.image_bytes
    # 处理图像数据...
    with open("my_image.png", "wb") as f:
        f.write(image_bytes)
```

### 带重试的生成

```python
result = skill.generate_with_retry(
    prompt="描述内容",
    max_retries=3
)
```

### 获取结构化数据

```python
data = result.to_dict()
# {
#   "success": true,
#   "image_url": null,
#   "saved_path": "output/generated_xxx.png",
#   "error": null,
#   "metadata": {...}
# }
```

---

## 返回结构

```python
@dataclass
class ImageResult:
    success: bool          # 是否成功
    image_bytes: bytes     # 图像二进制数据
    image_url: str         # 图像URL（如有）
    saved_path: str       # 保存路径（如有）
    error: str             # 错误信息（如有）
    metadata: dict         # 元数据
```

### metadata字段

```python
{
    "model": "gpt-image-2",
    "size": "1024x1024",
    "quality": "high",
    "format": "png",
    "prompt": "描述内容..."
}
```

---

## 配置文件

### 配置路径

- 默认: `config/default.yaml`
- 用户目录: `~/.image-gen-skill/config.yaml`
- 当前目录: `./config/default.yaml`

优先级: 环境变量 > 配置文件 > 默认值

### 配置示例

```yaml
# API配置
api_key: ""  # 建议使用环境变量
api_url: "https://www.dmxapi.cn/v1/images/generations"

# 默认参数
default_model: "gpt-image-2"
default_size: "1024x1024"
default_quality: "high"
default_format: "png"

# 输出配置
output_dir: "./output"

# 请求配置
timeout: 300  # 秒
max_retries: 3
```

### 环境变量

| 变量 | 说明 |
|------|------|
| `DMXAPI_KEY` | API密钥 |
| `DMXAPI_URL` | API地址（可选） |

---

## 错误处理

### 捕获异常

```python
from skill import ImageGenSkill
from skill.exceptions import ConfigError, APIError, ValidationError

try:
    skill = ImageGenSkill()
    result = skill.generate("描述...")
except ConfigError as e:
    print(f"配置错误: {e}")
except APIError as e:
    print(f"API错误: {e}")
    print(f"状态码: {e.status_code}")
```

### 检查返回结果

```python
result = skill.generate("描述...")

if not result.success:
    print(f"生成失败: {result.error}")
    # 查看元数据中的错误详情
    print(result.metadata)
```

---

## 使用示例

### 示例1：生成高质量图像

```bash
python -m cli.main generate \
  --prompt "中国山水画，水墨风格，远处群山，近处小桥流水" \
  --size "2048x2048" \
  --quality "high" \
  --output ./artworks \
  --filename landscape.png
```

### 示例2：批量生成

```python
from skill import ImageGenSkill

skill = ImageGenSkill()
prompts = [
    "一只橘猫在窗台晒太阳",
    "一只黑猫在玩毛线球",
    "一只白猫在草地上奔跑"
]

for i, prompt in enumerate(prompts):
    result = skill.generate(
        prompt=prompt,
        filename=f"cat_{i+1}.png"
    )
    if result.success:
        print(f"生成成功: {result.saved_path}")
```

### 示例3：集成到应用

```python
from skill import ImageGenSkill

class ImageService:
    def __init__(self):
        self.skill = ImageGenSkill()

    def generate_avatar(self, description: str) -> str:
        """生成头像并返回路径"""
        result = self.skill.generate(
            prompt=f"头像，{description}",
            size="1024x1024",
            quality="high",
            output_dir="./avatars"
        )
        return result.saved_path if result.success else None
```

---

## 查看配置

```bash
python -m cli.main config --show
```

输出：
```
当前配置:
  API URL: https://www.dmxapi.cn/v1/images/generations
  默认模型: gpt-image-2
  默认尺寸: 1024x1024
  默认质量: high
  输出目录: ./output
  超时时间: 300s
  最大重试: 3
```

---

## 文件结构

```
image-gen-skill/
├── skill/
│   ├── __init__.py     # 模块入口
│   ├── core.py         # 核心类ImageGenSkill
│   ├── models.py       # 数据模型
│   ├── config.py       # 配置管理
│   └── exceptions.py   # 异常定义
├── cli/
│   └── main.py         # 命令行入口
├── config/
│   └── default.yaml    # 默认配置
├── output/             # 输出目录
└── skill.md            # 本文档
```

---

## 常见问题

### Q: 提示"API Key未配置"

A: 设置环境变量或在配置文件中填写api_key：
```bash
set DMXAPI_KEY=your_api_key_here
```

### Q: 生成超时

A: 增加timeout配置（默认300秒）：
```yaml
timeout: 600  # 10分钟
```

### Q: 图像质量不理想

A: 尝试优化prompt描述，越具体效果越好：
```bash
--prompt "写实风格，高清细节，描述具体场景和元素"
```
