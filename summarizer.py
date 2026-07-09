"""
AI摘要生成模块

支持 Claude 和 DeepSeek API 生成新闻摘要
"""

import json
import logging
import re
from typing import List, Dict

from config import config
from utils import print_info

logger = logging.getLogger("36kr-news")

SUMMARY_PROMPT_TEMPLATE = """你是一位专业的新闻编辑，请对以下新闻内容进行智能摘要。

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

新闻标题：TITLE_PLACEHOLDER

新闻内容：
CONTENT_PLACEHOLDER

请生成摘要："""


class NewsSummarizer:
    def __init__(self):
        self.client = None
        self.provider = config.AI_PROVIDER
        if self.provider == "deepseek":
            self._init_deepseek()
        elif self.provider == "claude":
            self._init_claude()
        else:
            logger.warning(f"未知的AI服务商: {self.provider}")

    def _init_claude(self):
        if config.CLAUDE_API_KEY and config.CLAUDE_API_KEY != "your_api_key_here":
            from anthropic import Anthropic
            self.client = Anthropic(api_key=config.CLAUDE_API_KEY)
            logger.info("Claude API客户端初始化成功")
        else:
            logger.warning("未配置Claude API Key")

    def _init_deepseek(self):
        if config.DEEPSEEK_API_KEY and config.DEEPSEEK_API_KEY != "your_api_key_here":
            self.client = {"api_key": config.DEEPSEEK_API_KEY, "base_url": config.DEEPSEEK_BASE_URL}
            logger.info("DeepSeek API客户端初始化成功")
        else:
            logger.warning("未配置DeepSeek API Key")

    def _build_prompt(self, title, content):
        """安全构建提示词（避免花括号冲突）"""
        prompt = SUMMARY_PROMPT_TEMPLATE
        prompt = prompt.replace("TITLE_PLACEHOLDER", title)
        prompt = prompt.replace("CONTENT_PLACEHOLDER", content)
        return prompt

    def _call_deepseek(self, prompt: str):
        import requests as req
        try:
            resp = req.post(
                f"{self.client['base_url']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.client['api_key']}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": config.DEEPSEEK_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": config.MAX_TOKENS,
                    "temperature": config.TEMPERATURE
                },
                timeout=30
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"DeepSeek API调用失败: {e}")
            return None

    def _call_claude(self, prompt: str):
        try:
            msg = self.client.messages.create(
                model=config.CLAUDE_MODEL,
                max_tokens=config.MAX_TOKENS,
                temperature=config.TEMPERATURE,
                messages=[{"role": "user", "content": prompt}]
            )
            return msg.content[0].text
        except Exception as e:
            logger.error(f"Claude API调用失败: {e}")
            return None

    def summarize(self, news: Dict) -> Dict:
        if not self.client:
            return self._simple_summary(news)
        try:
            title = news.get("title", "")
            content = news.get("summary", "") or news.get("content", "")
            if not content or len(content) < 20:
                return self._simple_summary(news)
            prompt = self._build_prompt(title, content)
            resp_text = None
            if self.provider == "deepseek":
                resp_text = self._call_deepseek(prompt)
            elif self.provider == "claude":
                resp_text = self._call_claude(prompt)
            if not resp_text:
                return self._simple_summary(news)
            result = self._parse_response(resp_text)
            news.update({
                "ai_summary": result.get("summary", ""),
                "key_points": result.get("key_points", []),
                "importance": result.get("importance", "中"),
                "tags": result.get("tags", []),
                "has_ai_summary": True
            })
            logger.info(f"成功生成AI摘要: {title[:30]}...")
            return news
        except Exception as e:
            logger.error(f"AI摘要生成失败: {e}")
            return self._simple_summary(news)

    def _simple_summary(self, news: Dict) -> Dict:
        content = news.get("summary", "") or news.get("content", "")
        simple = content[:200] + "..." if len(content) > 200 else content
        news.update({
            "ai_summary": simple, "key_points": [],
            "importance": "中", "tags": [],
            "has_ai_summary": False
        })
        return news

    def _parse_response(self, text: str) -> Dict:
        try:
            m = re.search(r"\{[\s\S]*\}", text)
            if m:
                return json.loads(m.group())
            return {"summary": text[:300], "key_points": [], "importance": "中", "tags": []}
        except json.JSONDecodeError:
            return {"summary": text[:300], "key_points": [], "importance": "中", "tags": []}


    def summarize_batch(self, news_list):
        if not self.client:
            return [self._simple_summary(n) for n in news_list]
        print_info(f"正在为 {len(news_list)} 条新闻生成AI摘要...")
        results = []
        for i, news in enumerate(news_list, 1):
            logger.info(f"处理进度: {i}/{len(news_list)}")
            results.append(self.summarize(news))
        return results


summarizer = NewsSummarizer()
