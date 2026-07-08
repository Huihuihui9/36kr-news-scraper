"""
AI摘要生成模块

使用Claude API生成新闻摘要
"""

import logging
from typing import Optional, List, Dict
from anthropic import Anthropic
from config import config
from utils import print_info, print_error

logger = logging.getLogger("36kr-news")

# 摘要提示词模板
SUMMARY_PROMPT = """你是一位专业的新闻编辑，请对以下新闻内容进行智能摘要。

要求：
1. 提取核心信息（谁、什么、何时、何地、为什么）
2. 生成简洁明了的摘要（150-200字）
3. 提取3-5个关键要点
4. 评估新闻的重要性和影响力（高/中/低）

请按以下JSON格式输出：
{
    "summary": "新闻摘要内容",
    "key_points": ["要点1", "要点2", "要点3"],
    "importance": "高/中/低",
    "tags": ["标签1", "标签2"]
}

新闻标题：{title}

新闻内容：
{content}

请生成摘要："""

BATCH_SUMMARY_PROMPT = """你是一位专业的新闻编辑，请对以下多条新闻进行批量摘要。

要求：
1. 为每条新闻生成简洁摘要（100-150字）
2. 提取每条新闻的2-3个关键要点
3. 保持客观中立的语调

新闻列表：
{news_list}

请按以下JSON数组格式输出：
[
    {{
        "index": 1,
        "summary": "摘要内容",
        "key_points": ["要点1", "要点2"]
    }},
    ...
]

请生成摘要："""


class NewsSummarizer:
    """新闻摘要生成器"""

    def __init__(self):
        """初始化摘要生成器"""
        self.client = None
        if config.CLAUDE_API_KEY and config.CLAUDE_API_KEY != "your_api_key_here":
            self.client = Anthropic(api_key=config.CLAUDE_API_KEY)
            logger.info("Claude API客户端初始化成功")
        else:
            logger.warning("未配置Claude API Key，将使用简单摘要")

    def summarize(self, news: Dict) -> Dict:
        """
        为单条新闻生成摘要

        Args:
            news: 新闻数据字典

        Returns:
            包含摘要的新闻数据
        """
        if not self.client:
            return self._simple_summary(news)

        try:
            # 准备内容
            title = news.get("title", "")
            content = news.get("summary", "") or news.get("content", "")

            if not content:
                logger.warning(f"新闻内容为空: {title}")
                return self._simple_summary(news)

            # 调用API
            prompt = SUMMARY_PROMPT.format(title=title, content=content)

            message = self.client.messages.create(
                model=config.CLAUDE_MODEL,
                max_tokens=config.MAX_TOKENS,
                temperature=config.TEMPERATURE,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # 解析响应
            response_text = message.content[0].text
            ai_summary = self._parse_response(response_text)

            # 更新新闻数据
            news.update({
                "ai_summary": ai_summary.get("summary", ""),
                "key_points": ai_summary.get("key_points", []),
                "importance": ai_summary.get("importance", "中"),
                "tags": ai_summary.get("tags", []),
                "has_ai_summary": True
            })

            logger.info(f"成功生成AI摘要: {title[:30]}...")
            return news

        except Exception as e:
            logger.error(f"AI摘要生成失败: {e}")
            return self._simple_summary(news)

    def summarize_batch(self, news_list: List[Dict]) -> List[Dict]:
        """
        批量生成摘要

        Args:
            news_list: 新闻列表

        Returns:
            包含摘要的新闻列表
        """
        if not self.client:
            return [self._simple_summary(news) for news in news_list]

        print_info(f"正在为 {len(news_list)} 条新闻生成AI摘要...")

        results = []
        for i, news in enumerate(news_list, 1):
            logger.info(f"处理进度: {i}/{len(news_list)}")
            result = self.summarize(news)
            results.append(result)

        return results

    def _simple_summary(self, news: Dict) -> Dict:
        """
        生成简单摘要（无API时使用）

        Args:
            news: 新闻数据

        Returns:
            包含简单摘要的新闻数据
        """
        content = news.get("summary", "") or news.get("content", "")

        # 简单截取前200字作为摘要
        if len(content) > 200:
            simple_summary = content[:200] + "..."
        else:
            simple_summary = content

        # 简单提取关键词（基于词频）
        key_points = self._extract_simple_key_points(content)

        news.update({
            "ai_summary": simple_summary,
            "key_points": key_points,
            "importance": "中",
            "tags": [],
            "has_ai_summary": False
        })

        return news

    def _extract_simple_key_points(self, text: str) -> List[str]:
        """
        简单提取关键点

        Args:
            text: 文本内容

        Returns:
            关键点列表
        """
        # 按句子分割
        sentences = text.replace('。', '.').replace('！', '!').replace('？', '?').split('.')

        # 过滤太短的句子
        valid_sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

        # 取前3个句子作为关键点
        return valid_sentences[:3]

    def _parse_response(self, response_text: str) -> Dict:
        """
        解析API响应

        Args:
            response_text: API返回的文本

        Returns:
            解析后的数据
        """
        import json
        import re

        try:
            # 尝试直接解析JSON
            # 先提取JSON部分（可能包含在markdown代码块中）
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                json_str = json_match.group()
                return json.loads(json_str)

            # 如果不是JSON格式，使用简单解析
            return {
                "summary": response_text[:300],
                "key_points": [],
                "importance": "中",
                "tags": []
            }

        except json.JSONDecodeError:
            logger.warning("JSON解析失败，使用文本摘要")
            return {
                "summary": response_text[:300],
                "key_points": [],
                "importance": "中",
                "tags": []
            }

    def generate_report_intro(self, news_count: int, date_str: str) -> str:
        """
        生成报告引言

        Args:
            news_count: 新闻数量
            date_str: 日期字符串

        Returns:
            引言文本
        """
        if self.client:
            try:
                prompt = f"""请为一份包含{news_count}条新闻的{date_str}新闻摘要报告生成一段简短的引言（50-80字）。
                要求：专业、简洁、概括今日科技热点。"""

                message = self.client.messages.create(
                    model=config.CLAUDE_MODEL,
                    max_tokens=200,
                    temperature=0.7,
                    messages=[{"role": "user", "content": prompt}]
                )

                return message.content[0].text

            except Exception as e:
                logger.error(f"生成引言失败: {e}")

        return f"以下是{date_str}的{news_count}条科技新闻摘要，由AI自动生成。"


# 创建全局实例
summarizer = NewsSummarizer()
