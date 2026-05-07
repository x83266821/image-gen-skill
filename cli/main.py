# -*- coding: utf-8 -*-
"""
命令行入口
"""
import argparse
import sys
import json

from skill import ImageGenSkill, ImageResult


def main():
    """CLI主入口"""
    parser = argparse.ArgumentParser(
        description="图像生成技能 - 通过AI生成图像",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python -m image_gen_skill generate --prompt "一只可爱的猫咪"
  python -m image_gen_skill generate --prompt "..." --size "2048x2048" --quality "high"
  python -m image_gen_skill generate --prompt "..." --output ./output --filename my_image

环境变量:
  DMXAPI_KEY: API密钥（必须设置）
  DMXAPI_URL: API地址（可选）
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # generate 子命令
    gen_parser = subparsers.add_parser("generate", help="生成图像")
    gen_parser.add_argument(
        "--prompt", "-p",
        required=True,
        help="图像描述文本"
    )
    gen_parser.add_argument(
        "--size", "-s",
        choices=["auto", "1024x1024", "1536x1024", "1024x1536",
                 "2048x2048", "2048x1152", "3840x2160", "2160x3840"],
        default="1024x1024",
        help="图像尺寸"
    )
    gen_parser.add_argument(
        "--quality", "-q",
        choices=["auto", "high", "medium", "low"],
        default="high",
        help="图像质量"
    )
    gen_parser.add_argument(
        "--format", "-f",
        choices=["png", "jpeg", "webp"],
        default="png",
        help="输出格式"
    )
    gen_parser.add_argument(
        "--n",
        type=int,
        default=1,
        choices=range(1, 11),
        metavar="1-10",
        help="生成数量"
    )
    gen_parser.add_argument(
        "--output", "-o",
        default=".",
        help="输出目录"
    )
    gen_parser.add_argument(
        "--filename",
        help="自定义文件名"
    )
    gen_parser.add_argument(
        "--no-save",
        action="store_true",
        help="不保存文件，仅返回数据"
    )
    gen_parser.add_argument(
        "--json",
        action="store_true",
        help="输出JSON格式结果"
    )
    gen_parser.add_argument(
        "--config",
        help="配置文件路径"
    )

    # config 子命令
    config_parser = subparsers.add_parser("config", help="查看配置")
    config_parser.add_argument(
        "--show",
        action="store_true",
        help="显示当前配置"
    )

    args = parser.parse_args()

    if args.command == "generate":
        run_generate(args)
    elif args.command == "config":
        run_config(args)
    else:
        parser.print_help()
        sys.exit(1)


def run_generate(args):
    """执行生成命令"""
    print(f"正在生成图像...")
    print(f"Prompt: {args.prompt[:50]}{'...' if len(args.prompt) > 50 else ''}")
    print(f"尺寸: {args.size}, 质量: {args.quality}, 格式: {args.format}")

    skill = ImageGenSkill(config_path=args.config)

    result = skill.generate(
        prompt=args.prompt,
        size=args.size,
        quality=args.quality,
        n=args.n,
        output_format=args.format,
        save=not args.no_save,
        output_dir=args.output,
        filename=args.filename
    )

    if args.json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        if result.success:
            print(f"\n✓ 生成成功!")
            if result.saved_path:
                print(f"  保存路径: {result.saved_path}")
            if result.image_url:
                print(f"  图像URL: {result.image_url}")
            print(f"  元数据: {result.metadata}")
        else:
            print(f"\n✗ 生成失败: {result.error}")
            sys.exit(1)


def run_config(args):
    """执行配置命令"""
    if args.show:
        skill = ImageGenSkill()
        config = skill.get_config()
        print("当前配置:")
        print(f"  API URL: {config.api_url}")
        print(f"  默认模型: {config.default_model}")
        print(f"  默认尺寸: {config.default_size}")
        print(f"  默认质量: {config.default_quality}")
        print(f"  输出目录: {config.output_dir}")
        print(f"  超时时间: {config.timeout}s")
        print(f"  最大重试: {config.max_retries}")
        # 注意: 不打印API Key


if __name__ == "__main__":
    main()
