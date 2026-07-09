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
        self.session = requests.Session()
        self.session.headers.update(config.DEFAULT_HEADERS)
        self.base_url = config.KR36_BASE_URL
        self.allow_fallback = True

    def _make_request(self, url, method="GET", **kwargs):
        for attempt in range(config.RETRY_COUNT):
            try:
                resp = self.session.request(method, url, timeout=config.REQUEST_TIMEOUT, **kwargs)
                resp.raise_for_status()
                return resp
            except requests.RequestException as e:
                logger.warning(f"请求失败 (尝试 {attempt + 1}/{config.RETRY_COUNT}): {e}")
                if attempt < config.RETRY_COUNT - 1:
                    time.sleep(config.REQUEST_DELAY * (attempt + 1))
        return None

    def fetch_hot_news(self, count: int = 10) -> List[Dict]:
        print_info(f"开始抓取 {count} 条热门新闻...")
        news_list = self._fetch_from_api(count)
        if not news_list:
            print_warning("API抓取失败，尝试网页抓取...")
            news_list = self._fetch_from_web(count)
        if not news_list and self.allow_fallback:
            print_warning("使用备用方案...")
            news_list = self._fetch_fallback(count)
        # 获取每条新闻的正文内容
        news_list = self._enrich_article_content(news_list)
        return news_list[:count]

    def _enrich_article_content(self, news_list):
        """为新闻列表补充正文内容"""
        if not news_list:
            return news_list
        print_info(f"正在抓取 {len(news_list)} 条新闻的正文内容...")
        for i, news in enumerate(news_list, 1):
            url = news.get("url", "")
            if not url:
                continue
            logger.info(f"正文抓取: {i}/{len(news_list)} - {news.get('title', '')[:30]}...")
            content = self.fetch_article_content(url)
            if content:
                news["summary"] = content
                news["has_content"] = True
                logger.info(f"  OK 获取成功: {len(content)}字")
            else:
                logger.warning(f"  XX 获取失败")
            if i < len(news_list):
                time.sleep(config.REQUEST_DELAY)
        return news_list

    def fetch_article_content(self, url):
        """获取文章正文内容"""
        try:
            resp = self._make_request(url)
            if not resp:
                return ""
            soup = BeautifulSoup(resp.text, "lxml")
            selectors = [
                "div.article-content",
                "div.common-width",
                "div.article-wrapper",
                "article",
                "div.post-content"
            ]
            for sel in selectors:
                container = soup.select_one(sel)
                if container:
                    for tag in container.select("script, style, .ad, .advertisement, .article-ad"):
                        tag.decompose()
                    text = container.get_text(separator="\n", strip=True)
                    if len(text) > 100:
                        lines = [l.strip() for l in text.split("\n") if l.strip()]
                        return "\n".join(lines)
            return ""
        except Exception as e:
            logger.error(f"获取文章内容失败: {e}")
            return ""

    def _fetch_from_api(self, count):
        try:
            url = "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot"
            params = {
                "partner_id": "wap",
                "param": {"siteId": 1, "platformId": 2},
                "timestamp": int(datetime.now().timestamp() * 1000)
            }
            resp = self._make_request(url, method="POST", json=params)
            if not resp:
                return []
            data = resp.json()
            if data.get("code") != 0:
                return []
            news_list = []
            items = data.get("data", {}).get("hotRankList", [])
            for item in items[:count]:
                tm = item.get("templateMaterial", {})
                news = {
                    "title": tm.get("widgetTitle", ""),
                    "url": f"{self.base_url}/p/{item.get('itemId', '')}",
                    "summary": "",
                    "source": "36氪",
                    "publish_time": self._format_timestamp(tm.get("publishTime")),
                    "author": tm.get("authorName", "未知"),
                    "category": tm.get("categoryName", "科技"),
                    "item_id": item.get("itemId", ""),
                    "scraped_at": datetime.now().isoformat(),
                    "has_content": False
                }
                if news["title"]:
                    news_list.append(news)
            return news_list
        except Exception as e:
            logger.error(f"API抓取失败: {e}")
            return []

    def _fetch_from_web(self, count):
        try:
            resp = self._make_request(self.base_url)
            if not resp:
                return []
            soup = BeautifulSoup(resp.text, "lxml")
            news_list = []
            selectors = [
                "div.news-item", "div.kr-article-item", "div.article-item",
                "div.kr-article-new", "a.article-title", "h2 > a",
                "div.story-item", "div.item", "li.article-list-item"
            ]
            items = []
            for sel in selectors:
                items = soup.select(sel)
                if items:
                    break
            if not items:
                items = soup.find_all("a", href=True)
            for item in items:
                if len(news_list) >= count:
                    break
                try:
                    if item.name == "a":
                        title_elem = item
                    else:
                        title_elem = item.find("a") or item.find("h2") or item.find("h3")
                    if not title_elem:
                        continue
                    title = title_elem.get_text(strip=True)
                    href = title_elem.get("href", "")
                    if not title or len(title) < 5:
                        continue
                    if not href.startswith("http"):
                        if href.startswith("/"):
                            href = self.base_url + href
                        elif href.startswith("p/"):
                            href = f"{self.base_url}/{href}"
                        else:
                            continue
                    if "36kr.com/p/" not in href:
                        continue
                    news = {
                        "title": title, "url": href, "summary": "",
                        "source": "36氪", "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "author": "未知", "category": "科技", "item_id": "",
                        "scraped_at": datetime.now().isoformat(), "has_content": False
                    }
                    news_list.append(news)
                except Exception as e:
                    logger.warning(f"解析新闻项失败: {e}")
                    continue
            return news_list
        except Exception as e:
            logger.error(f"网页抓取失败: {e}")
            return []

    def _fetch_fallback(self, count):
        samples = [
            {"title": "OpenAI发布最新模型，AI能力再升级", "url": "https://36kr.com/p/example1", "summary": "示例内容"},
            {"title": "字节跳动推出新一代大语言模型", "url": "https://36kr.com/p/example2", "summary": "示例内容"},
            {"title": "苹果发布Vision Pro 2", "url": "https://36kr.com/p/example3", "summary": "示例内容"}
        ]
        print_warning("使用示例数据进行演示")
        for s in samples:
            s.update({"source": "36氪", "publish_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                      "author": "36氪", "category": "科技", "scraped_at": datetime.now().isoformat(), "has_content": True})
        return samples[:count]

    def _format_timestamp(self, ts):
        if not ts:
            return datetime.now().strftime("%Y-%m-%d %H:%M")
        try:
            if isinstance(ts, (int, float)):
                if ts > 1e12:
                    ts = ts / 1000
                return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")
            return str(ts)
        except:
            return datetime.now().strftime("%Y-%m-%d %H:%M")


scraper = NewsScraper()
