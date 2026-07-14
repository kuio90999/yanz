import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from datetime import datetime
from src.scraper import Job


def build_html(jobs: list[Job], keyword: str) -> str:
    if not jobs:
        return f"<p>今日没有找到匹配的 <b>{keyword}</b> 职位。</p>"

    rows = ""
    for job in jobs:
        url = job.url if job.url else "#"
        rows += f"""
        <tr>
            <td style="padding:10px;border-bottom:1px solid #eee;">{job.title}</td>
            <td style="padding:10px;border-bottom:1px solid #eee;">{job.company}</td>
            <td style="padding:10px;border-bottom:1px solid #eee;color:#f40;font-weight:bold;">{job.salary}</td>
            <td style="padding:10px;border-bottom:1px solid #eee;">{job.experience}</td>
            <td style="padding:10px;border-bottom:1px solid #eee;">{job.education}</td>
            <td style="padding:10px;border-bottom:1px solid #eee;">{job.location}</td>
            <td style="padding:10px;border-bottom:1px solid #eee;"><a href="{url}" target="_blank">查看</a></td>
        </tr>"""

    return f"""
    <html>
    <body style="font-family: 'Microsoft YaHei', sans-serif; max-width: 900px; margin: 0 auto;">
        <h2 style="color:#333;">今日职位推送 - {keyword}</h2>
        <p style="color:#666;">更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        <table style="width:100%;border-collapse:collapse;font-size:14px;">
            <thead>
                <tr style="background:#f5f5f5;">
                    <th style="padding:10px;text-align:left;">职位</th>
                    <th style="padding:10px;text-align:left;">公司</th>
                    <th style="padding:10px;text-align:left;">薪资</th>
                    <th style="padding:10px;text-align:left;">经验</th>
                    <th style="padding:10px;text-align:left;">学历</th>
                    <th style="padding:10px;text-align:left;">地点</th>
                    <th style="padding:10px;text-align:left;">链接</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
        <p style="color:#999;font-size:12px;margin-top:20px;">—— 本邮件由自动化脚本定时发送 ——</p>
    </body>
    </html>
    """


def send_email(html_content: str, smtp_host: str, smtp_port: int,
               smtp_user: str, smtp_pass: str, mail_to: str,
               subject: str = "每日职位推送") -> bool:
    msg = MIMEMultipart("alternative")
    msg["From"] = Header(f"职位搜索 <{smtp_user}>")
    msg["To"] = Header(mail_to)
    msg["Subject"] = Header(subject, "utf-8")
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    try:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=30) as server:
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_user, [mail_to], msg.as_string())
        return True
    except Exception as e:
        print(f"邮件发送失败: {e}")
        return False
