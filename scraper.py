"""
新闻抓取模块

负责从36氪抓取新闻数据
"""

import time
import logging
import requests
from typing import List, Dict, Optional
from datetime import datetime
from bs4 import BeautifulSoup
from config import config
from utils import print_info, print_error, print_warning

logger = logging.getLogger("36kr-news")


class NewsScraper:
    """36氪新闻抓取器"""

    def __init__(self):
        """初始化抓取器"""
        self.session = requests.Session()
        self.session.headers.update(config.DEFAULT_HEADERS)
        self.base_url = config.KR36_BASE_URL
        self.allow_fallback = True

    def _make_request(
        self,
        url: str,
        method: str = "GET",
        **kwargs
    ) -> Optional[requests.Response]:
        """
        发送HTTP请求

        Args:
            url: 请求URL
            method: 请求方法
            **kwargs: 其他请求参数

        Returns:
            Response对象或None
        """
        for attempt in range(config.RETRY_COUNT):
            try:
                response = self.session.request(
                    method,
                    url,
                    timeout=config.REQUEST_TIMEOUT,
                    **kwargs
                )
                response.raise_for_status()
                return response

            except requests.RequestException as e:
                logger.warning(f"请求失败 (尝试 {attempt + 1}/{config.RETRY_COUNT}): {e}")
                if attempt < config.RETRY_COUNT - 1:
                    time.sleep(config.REQUEST_DELAY * (attempt + 1))

        return None

    def fetch_hot_news(self, count: int = 10) -> List[Dict]:
        """
        获取热门新闻列表

        Args:
            count: 获取数量

        Returns:
            新闻列表
        """
        print_info(f"开始抓取 {count} 条热门新闻...")

        # 方法1: 使用API
        news_list = self._fetch_from_api(count)

        # 方法2: 如果API失败，使用网页抓取
        if not news_list:
            print_warning("API抓取失败，尝试网页抓取...")
            news_list = self._fetch_from_web(count)

        # 方法3: 如果都失败，使用备用方案（可控）
        if not news_list and self.allow_fallback:
            print_warning("网页抓取失败，使用备用方案...")
            news_list = self._fetch_fallback(count)
        elif not news_list:
            print_warning("网页抓取失败，已禁用示例数据兜底")
        return news_list[:count]

    def _fetch_from_api(self, count: int) -> List[Dict]:
        """
        从API获取新闻

        Args:
            count: 获取数量

        Returns:
            新闻列表
        """
        try:
            # 36氪热门新闻API
            url = "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot"
            params = {
                "partner_id": "wap",
                "param": {
                    "siteId": 1,
                    "platformId": 2
                },
                "timestamp": int(datetime.now().timestamp() * 1000)
            }

            response = self._make_request(url, method="POST", json=params)
            if not response:
                return []

            data = response.json()
            if data.get("code") != 0:
                logger.error(f"API返回错误: {data.get('message')}")
                return []

            news_list = []
            items = data.get("data", {}).get("hotRankList", [])

            for item in items[:count]:
                news = {
                    "title": item.get("templateMaterial", {}).get("widgetTitle", ""),
                    "url": f"{self.base_url}/p/{item.get('itemId', '')}",
                    "summary": item.get("templateMaterial", {}).get("widgetContent", ""),
                    "source": "36氪",
                    "publish_time": self._format_timestamp(
                        item.get("templateMaterial", {}).get("publishTime")
                    ),
                    "author": item.get("templateMaterial", {}).get("authorName", "未知"),
                    "category": item.get("templateMaterial", {}).get("categoryName", "科技"),
                    "item_id": item.get("itemId", ""),
                    "scraped_at": datetime.now().isoformat()
                }

                if news["title"]:
                    news_list.append(news)

            return news_list

        except Exception as e:
            logger.error(f"API抓取失败: {e}")
            return []

    def _fetch_from_web(self, count: int) -> List[Dict]:
        """
        从网页抓取新闻

        Args:
            count: 获取数量

        Returns:
            新闻列表
        """
        try:
            # 抓取首页
            response = self._make_request(self.base_url)
            if not response:
                return []

            soup = BeautifulSoup(response.text, 'lxml')
            news_list = []

            # 查找新闻列表（根据实际页面结构调整选择器）
            article_items = soup.find_all('div', class_='article-item') or \
                           soup.find_all('div', class_='kr-flow-article-item') or \
                           soup.find_all('article')

            for item in article_items[:count]:
                try:
                    # 提取标题
                    title_elem = item.find('a', class_='article-item-title') or \
                                item.find('a', class_='title') or \
                                item.find('h2')

                    if not title_elem:
                        continue

                    title = title_elem.get_text(strip=True)
                    url = title_elem.get('href', '')

                    if url and not url.startswith('http'):
                        url = f"{self.base_url}{url}"

                    # 提取摘要
                    summary_elem = item.find('a', class_='article-item-description') or \
                                  item.find('p', class_='summary') or \
                                  item.find('div', class_='description')

                    summary = summary_elem.get_text(strip=True) if summary_elem else ""

                    # 提取作者
                    author_elem = item.find('a', class_='kr-flow-bar-author') or \
                                 item.find('span', class_='author')

                    author = author_elem.get_text(strip=True) if author_elem else "未知"

                    news = {
                        "title": title,
                        "url": url,
                        "summary": summary,
                        "source": "36氪",
                        "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "author": author,
                        "category": "科技",
                        "item_id": "",
                        "scraped_at": datetime.now().isoformat()
                    }

                    news_list.append(news)

                except Exception as e:
                    logger.warning(f"解析新闻项失败: {e}")
                    continue

            return news_list

        except Exception as e:
            logger.error(f"网页抓取失败: {e}")
            return []

    def _fetch_fallback(self, count: int) -> List[Dict]:
        """
        备用抓取方案

        Args:
            count: 获取数量

        Returns:
            新闻列表（示例数据）
        """
        # 返回示例数据用于测试
        sample_news = [
            {
                "title": "OpenAI发布最新模型，AI能力再升级",
                "url": "https://36kr.com/p/example1",
                "summary": "OpenAI今日发布了最新的AI模型，在多项基准测试中表现优异，标志着人工智能技术的又一次重大突破。",
                "source": "36氪",
                "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "author": "36氪",
                "category": "AI",
                "item_id": "example1",
                "scraped_at": datetime.now().isoformat()
            },
            {
                "title": "字节跳动推出新一代大语言模型",
                "url": "https://36kr.com/p/example2",
                "summary": "字节跳动今日正式发布其最新研发的大语言模型，在中文理解和生成方面达到了新的高度。",
                "source": "36氪",
                "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "author": "36氪",
                "category": "AI",
                "item_id": "example2",
                "scraped_at": datetime.now().isoformat()
            },
            {
                "title": "苹果发布Vision Pro 2，混合现实再进化",
                "url": "https://36kr.com/p/example3",
                "summary": "苹果公司今日发布了第二代混合现实头显Vision Pro 2，在显示效果、佩戴舒适度和交互体验方面均有显著提升。",
                "source": "36氪",
                "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "author": "36氪",
                "category": "硬件",
                "item_id": "example3",
                "scraped_at": datetime.now().isoformat()
            }
        ]

        print_warning("使用示例数据进行演示")
        return sample_news[:count]

    def fetch_article_content(self, url: str) -> str:
        """
        获取文章正文内容

        Args:
            url: 文章URL

        Returns:
            文章正文
        """
        try:
            response = self._make_request(url)
            if not response:
                return ""

            soup = BeautifulSoup(response.text, 'lxml')

            # 查找文章正文（根据实际页面结构调整）
            article_content = soup.find('div', class_='article-content') or \
                            soup.find('div', class_='post-content') or \
                            soup.find('article')

            if article_content:
                # 清理HTML标签
                text = article_content.get_text(separator='\n', strip=True)
                # 移除多余空行
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                return '\n'.join(lines)

            return ""

        except Exception as e:
            logger.error(f"获取文章内容失败: {e}")
            return ""

    def _format_timestamp(self, timestamp) -> str:
        """格式化时间戳"""
        if not timestamp:
            return datetime.now().strftime("%Y-%m-%d %H:%M")

        try:
            if isinstance(timestamp, (int, float)):
                # 毫秒时间戳
                if timestamp > 1e12:
                    timestamp = timestamp / 1000
                dt = datetime.fromtimestamp(timestamp)
                return dt.strftime("%Y-%m-%d %H:%M")
            return str(timestamp)
        except:
            return datetime.now().strftime("%Y-%m-%d %H:%M")


# 创建全局实例
scraper = NewsScraper()


