#!/usr/bin/env python3
"""
36氪新闻AI摘要系统 - 主程序

自动抓取36氪新闻，使用AI生成智能摘要

使用方法:
    python main.py                     # 默认抓取5条新闻
    python main.py --count 20          # 抓取20条新闻
    python main.py --no-summary        # 不生成AI摘要
    python main.py --format json       # 仅输出JSON格式
"""

import sys
import os
import click
from datetime import datetime
from pathlib import Path

from config import config
from utils import (
    setup_logging,
    print_news_table,
    print_success,
    print_error,
    print_info,
    print_warning,
    console
)
from scraper import scraper
from summarizer import summarizer
from storage import storage


@click.command()
@click.option(
    '--count', '-c',
    default=5,
    type=int,
    help='抓取新闻数量 (默认: 5)'
)
@click.option(
    '--output', '-o',
    default='./output',
    type=click.Path(),
    help='输出目录 (默认: ./output)'
)
@click.option(
    '--format', '-f',
    'output_format',
    default='both',
    type=click.Choice(['markdown', 'json', 'both']),
    help='输出格式 (默认: both)'
)
@click.option(
    '--no-summary',
    is_flag=True,
    help='不生成AI摘要，仅抓取原文'
)
@click.option(
    '--no-save-raw',
    is_flag=True,
    help='不保存原始JSON数据'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='显示详细日志'
)
@click.option(
    '--allow-fallback',
    'allow_fallback',
    is_flag=True,
    default=False,
    help='抓取失败时允许使用示例数据兜底（默认关闭）'
)
@click.option(
    '--email',
    is_flag=True,
    help='将报告发送至邮箱'
)
def main(
    count: int,
    output: str,
    output_format: str,
    no_summary: bool,
    no_save_raw: bool,
    verbose: bool,
    allow_fallback: bool = False,
    send_email: bool = False
):
    """
    36氪新闻AI摘要系统

    自动抓取36氪科技新闻，使用AI生成智能摘要，支持Markdown和JSON格式输出。
    """
    # 设置日志
    log_level = "DEBUG" if verbose else config.LOG_LEVEL
    logger = setup_logging(log_level, config.LOG_DIR)

    allow_fallback_env = os.getenv('SCRAPER_ALLOW_FALLBACK', 'false').strip().lower() in ('1', 'true', 'yes')
    scraper.allow_fallback = allow_fallback_env or allow_fallback

    # 显示欢迎信息
    show_welcome()

    # 更新配置
    config.OUTPUT_DIR = Path(output)
    config.create_directories()

    try:
        # 步骤1: 抓取新闻
        print_info(f"正在抓取 {count} 条36氪新闻...")
        news_list = scraper.fetch_hot_news(count)

        if not news_list:
            print_error("未能抓取到任何新闻")
            sys.exit(1)

        print_success(f"成功抓取 {len(news_list)} 条新闻")

        # 显示抓取的新闻列表
        print_news_table(news_list)

        # 步骤2: 生成AI摘要
        if not no_summary:
            print_info("正在生成AI摘要...")

            if not config.validate():
                print_warning("API Key未配置，将使用简单摘要模式")
                print_info("如需AI摘要，请在.env文件中配置CLAUDE_API_KEY")

            news_list = summarizer.summarize_batch(news_list)
            print_success("摘要生成完成")
        else:
            print_info("跳过AI摘要生成")

        # 步骤3: 保存结果
        print_info("正在保存结果...")
        date_str = datetime.now().strftime("%Y-%m-%d")

        saved_files = storage.save(
            news_list,
            format=output_format,
            date_str=date_str
        )

        # 显示保存结果
        print_success("数据保存完成!")
        console.print("\n📁 保存的文件:")
        for file_type, file_path in saved_files.items():
            console.print(f"   • {file_type}: {file_path}")

        # 发送邮件
        if send_email:
            from email_sender import send_report
            md_file = saved_files.get("markdown", "")
            if md_file:
                success = send_report(Path(md_file))
                if success:
                    print_success(f"报告已发送至邮箱")
                else:
                    print_warning("邮件发送失败")

        # 显示完成信息
        show_completion(len(news_list), saved_files)

    except KeyboardInterrupt:
        print_warning("\n用户中断操作")
        sys.exit(0)
    except Exception as e:
        logger.error(f"程序运行出错: {e}", exc_info=True)
        print_error(f"程序出错: {e}")
        sys.exit(1)


def show_welcome():
    """显示欢迎信息"""
    welcome_text = """
╔════════════════════════════════════════════════════════════╗
║           🤖 36氪新闻AI摘要系统 v1.0.0                      ║
║                                                            ║
║  自动抓取科技新闻 | AI智能摘要 | 多格式输出                    ║
╚════════════════════════════════════════════════════════════╝
    """
    console.print(welcome_text, style="bold blue")


def show_completion(news_count: int, saved_files: dict):
    """
    显示完成信息

    Args:
        news_count: 新闻数量
        saved_files: 保存的文件
    """
    completion_text = f"""
╔════════════════════════════════════════════════════════════╗
║                    ✅ 任务完成!                              ║
╠════════════════════════════════════════════════════════════╣
║  📊 统计信息:                                               ║
║     • 抓取新闻: {news_count} 条                              ║
║     • 输出格式: {', '.join(saved_files.keys())}            ║
║     • 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')} ║
╠════════════════════════════════════════════════════════════╣
║  💡 提示:                                                   ║
║     • 使用 --count 参数调整抓取数量                          ║
║     • 使用 --no-summary 跳过AI摘要                          ║
║     • 使用 --format 选择输出格式                             ║
╚════════════════════════════════════════════════════════════╝
    """
    console.print(completion_text, style="bold green")


def run_demo():
    """运行演示模式"""
    print_info("运行演示模式...")

    # 使用示例数据
    demo_news = [
        {
            "title": "AI技术突破：GPT-5即将发布",
            "url": "https://36kr.com/p/demo1",
            "summary": "OpenAI即将发布最新一代大语言模型GPT-5，预计将在推理能力、代码生成等方面实现重大突破。",
            "source": "36氪",
            "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "author": "36氪",
            "category": "AI",
            "item_id": "demo1",
            "scraped_at": datetime.now().isoformat()
        },
        {
            "title": "自动驾驶迎来商业化元年",
            "url": "https://36kr.com/p/demo2",
            "summary": "随着技术成熟和政策支持，2024年有望成为自动驾驶商业化的关键一年，多家企业计划大规模部署。",
            "source": "36氪",
            "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "author": "36氪",
            "category": "汽车",
            "item_id": "demo2",
            "scraped_at": datetime.now().isoformat()
        }
    ]

    # 生成摘要
    news_with_summary = summarizer.summarize_batch(demo_news)

    # 保存结果
    saved_files = storage.save(news_with_summary, format="both")
    print_success("演示完成!")


if __name__ == "__main__":
    # 检查是否运行演示模式
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        run_demo()
    else:
        main()





