"""
??????

???????????????
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Config:
    """?????"""

    # AI???: claude ? deepseek
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "claude")

    # Claude API??
    CLAUDE_API_KEY: str = os.getenv("CLAUDE_API_KEY", "")
    CLAUDE_MODEL: str = "claude-3-5-sonnet-20241022"

    # DeepSeek API??
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_MODEL: str = "deepseek-chat"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/v1"
    # Email配置
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 465
    EMAIL_USER: str = os.getenv("EMAIL_USER", "")
    EMAIL_PASSWORD: str = os.getenv("EMAIL_PASSWORD", "")
    EMAIL_TO: str = os.getenv("EMAIL_TO", "")


    # ????
    BASE_DIR: Path = Path(__file__).parent
    OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "./output"))
    LOG_DIR: Path = Path(os.getenv("LOG_DIR", "./logs"))

    # ????
    MAX_NEWS_COUNT: int = int(os.getenv("MAX_NEWS_COUNT", "10"))
    REQUEST_DELAY: float = float(os.getenv("REQUEST_DELAY", "1"))
    MAX_CONCURRENCY: int = int(os.getenv("MAX_CONCURRENCY", "3"))

    # ????
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    RETRY_COUNT: int = int(os.getenv("RETRY_COUNT", "3"))

    # ????
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    KR36_BASE_URL: str = "https://36kr.com"
    KR36_NEWS_API: str = "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot"

    DEFAULT_HEADERS: dict = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": "https://36kr.com/",
    }

    MAX_TOKENS: int = 1024
    TEMPERATURE: float = 0.3

    @classmethod
    def validate(cls) -> bool:
        return True

    @classmethod
    def create_directories(cls) -> None:
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_output_path(cls, date_str=None) -> Path:
        if date_str is None:
            from datetime import datetime
            date_str = datetime.now().strftime("%Y-%m-%d")
        output_path = cls.OUTPUT_DIR / date_str
        output_path.mkdir(parents=True, exist_ok=True)
        return output_path


config = Config()
