"""
工具函数模块

提供日志、格式化等通用功能
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

# 创建Rich控制台
console = Console()


def setup_logging(
    log_level: str = "INFO",
    log_dir: Optional[Path] = None
) -> logging.Logger:
    """
    配置日志系统

    Args:
        log_level: 日志级别
        log_dir: 日志目录

    Returns:
        配置好的logger实例
    """
    # 创建logger
    logger = logging.getLogger("36kr-news")
    logger.setLevel(getattr(logging, log_level.upper()))

    # 清除现有处理器
    logger.handlers.clear()

    # 控制台处理器（使用Rich美化）
    console_handler = RichHandler(
        console=console,
        show_time=True,
        show_path=False,
        rich_tracebacks=True
    )
    console_handler.setLevel(getattr(logging, log_level.upper()))
    logger.addHandler(console_handler)

    # 文件处理器
    if log_dir:
        log_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"scraper_{timestamp}.log"

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger


def create_progress_bar() -> Progress:
    """创建进度条"""
    return Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console
    )


def print_news_table(news_list: list) -> None:
    """
    打印新闻表格

    Args:
        news_list: 新闻列表
    """
    table = Table(title="📰 抓取到的新闻", show_lines=True)

    table.add_column("序号", style="cyan", width=6)
    table.add_column("标题", style="white", max_width=50)
    table.add_column("来源", style="green", width=15)
    table.add_column("时间", style="yellow", width=20)

    for idx, news in enumerate(news_list, 1):
        title = news.get("title", "无标题")
        if len(title) > 47:
            title = title[:47] + "..."

        table.add_row(
            str(idx),
            title,
            news.get("source", "未知"),
            news.get("publish_time", "未知")
        )

    console.print(table)


def print_summary_panel(summary: str, title: str = "AI摘要") -> None:
    """
    打印摘要面板

    Args:
        summary: 摘要内容
        title: 面板标题
    """
    panel = Panel(
        summary,
        title=f"🤖 {title}",
        border_style="blue",
        padding=(1, 2)
    )
    console.print(panel)


def format_timestamp(timestamp: Optional[datetime] = None) -> str:
    """
    格式化时间戳

    Args:
        timestamp: 时间戳，默认为当前时间

    Returns:
        格式化后的时间字符串
    """
    if timestamp is None:
        timestamp = datetime.now()
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")


def sanitize_filename(filename: str) -> str:
    """
    清理文件名，移除非法字符

    Args:
        filename: 原始文件名

    Returns:
        清理后的文件名
    """
    # 移除或替换非法字符
    illegal_chars = '<>:"/\\|?*'
    for char in illegal_chars:
        filename = filename.replace(char, '_')

    # 限制长度
    if len(filename) > 200:
        filename = filename[:200]

    return filename.strip()


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    截断文本

    Args:
        text: 原始文本
        max_length: 最大长度

    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def print_success(message: str) -> None:
    """打印成功消息"""
    rprint(f"✅ [green]{message}[/green]")


def print_error(message: str) -> None:
    """打印错误消息"""
    rprint(f"❌ [red]{message}[/red]")


def print_warning(message: str) -> None:
    """打印警告消息"""
    rprint(f"⚠️ [yellow]{message}[/yellow]")


def print_info(message: str) -> None:
    """打印信息消息"""
    rprint(f"ℹ️ [blue]{message}[/blue]")


def confirm_action(message: str) -> bool:
    """
    确认操作

    Args:
        message: 确认消息

    Returns:
        用户确认结果
    """
    response = console.input(f"\n{message} (y/n): ").strip().lower()
    return response in ('y', 'yes', '是', '确认')
