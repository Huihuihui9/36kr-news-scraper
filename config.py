"""
配置管理模块

负责加载环境变量和管理项目配置
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Config:
    """项目配置类"""

    # API配置
    CLAUDE_API_KEY: str = os.getenv("CLAUDE_API_KEY", "")

    # 路径配置
    BASE_DIR: Path = Path(__file__).parent
    OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "./output"))
    LOG_DIR: Path = Path(os.getenv("LOG_DIR", "./logs"))

    # 抓取配置
    MAX_NEWS_COUNT: int = int(os.getenv("MAX_NEWS_COUNT", "10"))
    REQUEST_DELAY: float = float(os.getenv("REQUEST_DELAY", "1"))
    MAX_CONCURRENCY: int = int(os.getenv("MAX_CONCURRENCY", "3"))

    # 请求配置
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    RETRY_COUNT: int = int(os.getenv("RETRY_COUNT", "3"))

    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # 36氪配置
    KR36_BASE_URL: str = "https://36kr.com"
    KR36_NEWS_API: str = "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot"

    # 请求头
    DEFAULT_HEADERS: dict = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": "https://36kr.com/",
    }

    # Claude API配置
    CLAUDE_MODEL: str = "claude-3-5-sonnet-20241022"
    MAX_TOKENS: int = 1024
    TEMPERATURE: float = 0.3

    @classmethod
    def validate(cls) -> bool:
        """验证配置是否有效"""
        if not cls.CLAUDE_API_KEY:
            print("❌ 错误: 未配置CLAUDE_API_KEY")
            print("请在.env文件中设置CLAUDE_API_KEY")
            return False
        return True

    @classmethod
    def create_directories(cls) -> None:
        """创建必要的目录"""
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_output_path(cls, date_str: Optional[str] = None) -> Path:
        """获取输出路径"""
        if date_str is None:
            from datetime import datetime
            date_str = datetime.now().strftime("%Y-%m-%d")

        output_path = cls.OUTPUT_DIR / date_str
        output_path.mkdir(parents=True, exist_ok=True)
        return output_path


# 创建全局配置实例
config = Config()
