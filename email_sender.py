"""
邮件发送模块

负责将新闻报告通过邮件发送
"""

import logging
from pathlib import Path

logger = logging.getLogger("36kr-news")


def send_report(report_path: Path, recipient: str = None) -> bool:
    """
    发送新闻报告邮件

    Args:
        report_path: 报告文件路径
        recipient: 收件人地址，默认为配置中的 EMAIL_TO

    Returns:
        bool: 是否发送成功
    """
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    from email.mime.base import MIMEBase
    from email import encoders
    from config import config

    to_addr = recipient or config.EMAIL_TO
    if not to_addr:
        logger.warning("未配置收件人地址 EMAIL_TO")
        return False

    smtp_user = config.EMAIL_USER
    smtp_pass = config.EMAIL_PASSWORD
    if not smtp_user or not smtp_pass:
        logger.warning("未配置邮件账号 EMAIL_USER / EMAIL_PASSWORD")
        return False

    try:
        msg = MIMEMultipart()
        msg["From"] = smtp_user
        msg["To"] = to_addr
        msg["Subject"] = f"【36只新闻摘要】{report_path.parent.name} 日报"

        # 正文
        if report_path.suffix == ".md":
            html_content = _md_to_html(report_path)
            msg.attach(MIMEText(html_content, "html", "utf-8"))
        else:
            text = report_path.read_text(encoding="utf-8")
            msg.attach(MIMEText(text, "plain", "utf-8"))

        # 附件
        if report_path.exists():
            with open(report_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={report_path.name}"
                )
                msg.attach(part)

        # 发送
        smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465 if config.EMAIL_PORT == 465 else 587)
        smtp.login(smtp_user, smtp_pass)
        smtp.send_message(msg)
        smtp.quit()

        logger.info(f"邮件发送成功: {to_addr}")
        return True

    except Exception as e:
        logger.error(f"邮件发送失败: {e}")
        return False


def _md_to_html(md_path: Path) -> str:
    """Markdown 转 HTML"""
    text = md_path.read_text(encoding="utf-8")
    lines = text.split("\n")
    html_parts = ["<html><body style='font-family: sans-serif;'>"]

    for line in lines:
        line = line.strip()
        if not line:
            html_parts.append("<br>")
        elif line.startswith("# "):
            html_parts.append(f"<h1>{line[2:]}</h1>")
        elif line.startswith("## "):
            html_parts.append(f"<h2>{line[3:]}</h2>")
        elif line.startswith("### "):
            html_parts.append(f"<h3>{line[4:]}</h3>")
        elif line.startswith("- ") or line.startswith("* "):
            html_parts.append(f"<li>{line[2:]}</li>")
        elif line.startswith("> "):
            html_parts.append(f"<blockquote>{line[2:]}</blockquote>\n")
        elif line.startswith("---"):
            html_parts.append("<hr>")
        elif "**" in line:
            html_parts.append(f"<p>{line}</p>")
        else:
            html_parts.append(f"<p>{line}</p>")

    html_parts.append("</body></html>")
    return "\n".join(html_parts)
