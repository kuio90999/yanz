from src.scraper import scrape_boss
from src.filter import filter_jobs
from src.notifier import build_html, send_email
from config import (
    KEYWORDS, CITY_CODE, CITY_NAME, TARGET_DISTRICTS,
    MAX_EXPERIENCE_YEARS, SMTP_HOST, SMTP_PORT,
    SMTP_USER, SMTP_PASS, MAIL_TO,
)


def main():
    all_html_parts = []
    total_all = 0
    total_matched = 0

    for keyword in KEYWORDS:
        print(f"\n{'='*50}")
        print(f"搜索关键词：{keyword}")
        print(f"{'='*50}")

        # 爬取
        jobs = scrape_boss(keyword, CITY_CODE, max_pages=3)
        print(f"原始结果：{len(jobs)} 个职位")

        # 过滤
        matched = filter_jobs(jobs, TARGET_DISTRICTS, MAX_EXPERIENCE_YEARS)
        print(f"匹配结果：{len(matched)} 个职位")

        # 生成该关键词的 HTML 片段
        html_part = build_html(matched, keyword)
        all_html_parts.append(html_part)
        total_all += len(jobs)
        total_matched += len(matched)

    # 合并全部 HTML
    full_html = f"""
    <html><body style="font-family:'Microsoft YaHei',sans-serif;max-width:960px;margin:20px auto;">
        <h1 style="color:#333;">每日职位推送</h1>
        <p>搜索城市：<b>{CITY_NAME}</b> | 目标区域：<b>{', '.join(TARGET_DISTRICTS)}</b></p>
        <p>今日总计：原始 {total_all} 个 | 匹配 {total_matched} 个</p>
        <hr>
        {''.join(all_html_parts)}
    </body></html>
    """

    # 发送邮件
    if not SMTP_USER or not SMTP_PASS:
        print("\n⚠ 未配置 SMTP_USER 或 SMTP_PASS，跳过邮件发送")
        print(f"共匹配到 {total_matched} 个职位（结果仅打印在控制台）")
        return

    success = send_email(
        html_content=full_html,
        smtp_host=SMTP_HOST,
        smtp_port=SMTP_PORT,
        smtp_user=SMTP_USER,
        smtp_pass=SMTP_PASS,
        mail_to=MAIL_TO,
        subject=f"每日职位推送 - {CITY_NAME} ({len(KEYWORDS)}个关键词, 匹配{total_matched}个)",
    )
    if success:
        print(f"\n✅ 邮件推送成功！共 {total_matched} 个匹配职位")
    else:
        print(f"\n❌ 邮件推送失败")


if __name__ == "__main__":
    main()
