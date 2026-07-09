"""  """import sys
from pathlib import Path

import pytest


def _import_project():
    sys.path.insert(0, str(Path.cwd()))


def test_storage_save_creates_files(tmp_path):
    _import_project()
    from storage import NewsStorage

    news_list = [
        {
            "title": "测试新闻标题",
            "url": "https://example.com",
            "summary": "摘要内容",
            "source": "36氪",
            "publish_time": "2026-07-06 08:00",
            "author": "测试作者",
            "category": "AI",
            "item_id": "t1",
            "scraped_at": "2026-07-06T08:00:00",
        }
    ]

    storage = NewsStorage(output_dir=tmp_path)
    saved = storage.save(news_list, format="both", date_str="2026-07-06")

    assert "markdown" in saved
    assert "json" in saved
    assert "raw" in saved

    for p in saved.values():
        assert p.exists(), f"{p} should exist"

    md_content = saved["markdown"].read_text(encoding="utf-8")
    assert "测试新闻标题" in md_content


def test_scraper_fallback_disabled_returns_empty_when_requests_fail(monkeypatch):
    _import_project()
    from scraper import NewsScraper

    s = NewsScraper()
    s.allow_fallback = False

    monkeypatch.setattr(s, "_fetch_from_api", lambda count: [])
    monkeypatch.setattr(s, "_fetch_from_web", lambda count: [])

    result = s.fetch_hot_news(3)
    assert result == []


def test_scraper_fallback_enabled_returns_demo_when_requests_fail(monkeypatch):
    _import_project()
    from scraper import NewsScraper

    s = NewsScraper()
    s.allow_fallback = True

    monkeypatch.setattr(s, "_fetch_from_api", lambda count: [])
    monkeypatch.setattr(s, "_fetch_from_web", lambda count: [])

    result = s.fetch_hot_news(5)
    assert len(result) > 0
    assert all(item.get("title") for item in result)
