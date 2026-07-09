@echo off
chcp 65001 > nul
echo ========================================
echo   36只新闻AI摘要 - 定时任务启动器
echo ========================================
echo.

cd /d %~dp0

echo 开始执行: %date% %time%
echo.

:: 运行爬虫 + AI摘要 + 发邮件
python main.py --email

echo.
echo 执行完成: %date% %time%
pause
