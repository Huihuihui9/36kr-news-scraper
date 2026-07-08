"""
数据存储模块

负责将新闻数据保存为各种格式
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
from config import config
from utils import print_info, print_success, sanitize_filename

logger = logging.getLogger("36kr-news")


class NewsStorage:
    """新闻数据存储器"""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        初始化存储器

        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir or config.OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        news_list: List[Dict],
        format: str = "both",
        date_str: Optional[str] = None
    ) -> Dict[str, Path]:
        """
        保存新闻数据

        Args:
            news_list: 新闻列表
            format: 输出格式 (markdown/json/both)
            date_str: 日期字符串

        Returns:
            保存的文件路径字典
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        # 创建日期目录
        date_dir = self.output_dir / date_str
        date_dir.mkdir(parents=True, exist_ok=True)

        saved_files = {}

        # 保存Markdown格式
        if format in ("markdown", "both"):
            md_path = self._save_markdown(news_list, date_dir, date_str)
            saved_files["markdown"] = md_path
            print_success(f"Markdown报告已保存: {md_path}")

        # 保存JSON格式
        if format in ("json", "both"):
            json_path = self._save_json(news_list, date_dir, "news_report.json")
            saved_files["json"] = json_path
            print_success(f"JSON报告已保存: {json_path}")

        # 始终保存原始数据
        raw_path = self._save_json(news_list, date_dir, "news_data.json")
        saved_files["raw"] = raw_path

        logger.info(f"数据保存完成，共 {len(news_list)} 条新闻")
        return saved_files

    def _save_markdown(
        self,
        news_list: List[Dict],
        output_dir: Path,
        date_str: str
    ) -> Path:
        """
        保存为Markdown格式

        Args:
            news_list: 新闻列表
            output_dir: 输出目录
            date_str: 日期字符串

        Returns:
            文件路径
        """
        # 格式化日期显示
        try:
            date_display = datetime.strptime(date_str, "%Y-%m-%d").strftime("%Y年%m月%d日")
        except:
            date_display = date_str

        # 生成Markdown内容
        lines = []

        # 标题
        lines.append(f"# 📰 36氪新闻摘要 - {date_display}")
        lines.append("")
        lines.append(f"> 🤖 由AI自动生成 | 抓取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        lines.append("---")
        lines.append("")

        # 新闻列表
        for idx, news in enumerate(news_list, 1):
            title = news.get("title", "无标题")
            source = news.get("source", "36氪")
            publish_time = news.get("publish_time", "未知时间")
            url = news.get("url", "#")

            # 标题
            lines.append(f"## {idx}. {title}")
            lines.append("")
            lines.append(f"**来源**: {source} | **时间**: {publish_time}")
            lines.append("")

            # AI摘要
            if news.get("has_ai_summary"):
                lines.append("### AI摘要")
                lines.append("")
                lines.append(news.get("ai_summary", "暂无摘要"))
                lines.append("")

                # 关键要点
                key_points = news.get("key_points", [])
                if key_points:
                    lines.append("### 关键要点")
                    lines.append("")
                    for point in key_points:
                        lines.append(f"- ✅ {point}")
                    lines.append("")

                # 标签
                tags = news.get("tags", [])
                if tags:
                    lines.append("**标签**: " + ", ".join([f"`{tag}`" for tag in tags]))
                    lines.append("")

                # 重要性
                importance = news.get("importance", "")
                if importance:
                    importance_emoji = {"高": "🔴", "中": "🟡", "低": "🟢"}.get(importance, "⚪")
                    lines.append(f"**重要性**: {importance_emoji} {importance}")
                    lines.append("")
            else:
                # 简单摘要
                lines.append("### 摘要")
                lines.append("")
                lines.append(news.get("summary", "暂无摘要"))
                lines.append("")

            # 原文链接
            lines.append(f"🔗 [阅读原文]({url})")
            lines.append("")
            lines.append("---")
            lines.append("")

        # 统计信息
        lines.append("## 📊 统计信息")
        lines.append("")
        lines.append(f"- **总新闻数**: {len(news_list)}")
        lines.append(f"- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        ai_count = sum(1 for n in news_list if n.get("has_ai_summary"))
        lines.append(f"- **AI摘要数**: {ai_count}")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("*本报告由36氪新闻AI摘要系统自动生成*")

        # 写入文件
        content = "\n".join(lines)
        file_path = output_dir / "news_report.md"
        file_path.write_text(content, encoding="utf-8")

        return file_path

    def _save_json(
        self,
        data: any,
        output_dir: Path,
        filename: str
    ) -> Path:
        """
        保存为JSON格式

        Args:
            data: 要保存的数据
            output_dir: 输出目录
            filename: 文件名

        Returns:
            文件路径
        """
        file_path = output_dir / filename

        # 添加元数据
        output_data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "source": "36氪",
                "version": "1.0.0"
            },
            "count": len(data) if isinstance(data, list) else 1,
            "data": data
        }

        # 写入JSON文件
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(
                output_data,
                f,
                ensure_ascii=False,
                indent=2
            )

        return file_path

    def load_json(self, file_path: Path) -> Optional[Dict]:
        """
        加载JSON文件

        Args:
            file_path: 文件路径

        Returns:
            加载的数据
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载JSON失败: {e}")
            return None

    def get_output_summary(self, date_str: Optional[str] = None) -> Dict:
        """
        获取输出目录摘要

        Args:
            date_str: 日期字符串

        Returns:
            目录摘要信息
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        date_dir = self.output_dir / date_str

        if not date_dir.exists():
            return {"exists": False, "files": []}

        files = list(date_dir.glob("*"))
        return {
            "exists": True,
            "date": date_str,
            "directory": str(date_dir),
            "files": [f.name for f in files if f.is_file()],
            "file_count": len([f for f in files if f.is_file()])
        }


# 创建全局实例
storage = NewsStorage()
