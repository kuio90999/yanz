from playwright.sync_api import sync_playwright
import time
import random
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Job:
    title: str
    company: str
    salary: str
    location: str
    experience: str
    education: str
    url: str
    source: str = "Boss直聘"


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
]


def random_delay(min_s=1.0, max_s=3.0):
    time.sleep(random.uniform(min_s, max_s))


def scrape_boss(keyword: str, city_code: str, max_pages: int = 3) -> list[Job]:
    jobs: list[Job] = []
    url = f"https://www.zhipin.com/web/geek/job?query={keyword}&city={city_code}"

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ],
        )
        context = browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            viewport={"width": 1920, "height": 1080},
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
        )

        # 注入反检测脚本
        context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
            Object.defineProperty(navigator, 'languages', { get: () => ['zh-CN', 'zh'] });
        """)

        page = context.new_page()

        for page_num in range(1, max_pages + 1):
            page_url = url if page_num == 1 else f"{url}&page={page_num}"
            print(f"  正在爬取第 {page_num} 页: {keyword}")

            try:
                page.goto(page_url, timeout=30000, wait_until="domcontentloaded")
                random_delay(2, 4)

                # 等待职位列表加载
                try:
                    page.wait_for_selector(".job-card-wrapper, .job-list-box, [class*='job-card']", timeout=15000)
                except Exception:
                    print(f"  ⚠ 第 {page_num} 页未加载出职位列表，可能被反爬或已到尾页")
                    break

                random_delay(1, 2)

                # 获取所有职位卡片
                cards = page.query_selector_all(".job-card-wrapper, li:has(.job-name), [class*='job-card']")
                if not cards:
                    # 尝试更通用的选择器
                    cards = page.query_selector_all("a[data-jobid], [class*='job-list'] > *")

                if not cards:
                    print(f"  ⚠ 第 {page_num} 页未找到职位卡片")
                    break

                for card in cards:
                    try:
                        job = _extract_job_info(card)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        print(f"  ⚠ 解析单个职位失败: {e}")
                        continue

                print(f"  ✅ 第 {page_num} 页提取到 {len(cards)} 个职位")

            except Exception as e:
                print(f"  ❌ 第 {page_num} 页爬取失败: {e}")
                break

        browser.close()

    return jobs


def _extract_job_info(card) -> Optional[Job]:
    # 提取标题
    title_el = card.query_selector(".job-name, .job-title, [class*='job-name'], [class*='title']")
    if not title_el:
        return None
    title = title_el.inner_text().strip()

    # 提取公司
    company_el = card.query_selector(".company-name, .company-text, [class*='company-name']")
    company = company_el.inner_text().strip() if company_el else ""

    # 提取薪资
    salary_el = card.query_selector(".salary, .red, [class*='salary']")
    salary = salary_el.inner_text().strip() if salary_el else ""

    # 提取地点
    location_el = card.query_selector(".job-area, .job-location, [class*='job-area']")
    location = location_el.inner_text().strip() if location_el else ""

    # 提取工作经验和学历 (通常在同一个容器里)
    tags_el = card.query_selector(".job-limit, .job-tags, [class*='job-limit'], [class*='tag-list']")
    experience = ""
    education = ""
    if tags_el:
        tag_text = tags_el.inner_text().strip()
        # 尝试拆分出经验和学历
        parts = tag_text.split()
        for part in parts:
            if "经验" in part or "年" in part or "应届" in part:
                experience = part
            elif "学历" in part or "本科" in part or "大专" in part or "硕士" in part or "博士" in part:
                education = part
        if not experience:
            experience = tag_text

    # 提取链接
    link_el = card.query_selector("a[href*='job_detail']")
    href = ""
    if link_el:
        href = link_el.get_attribute("href") or ""
        if href and not href.startswith("http"):
            href = f"https://www.zhipin.com{href}"

    return Job(
        title=title,
        company=company,
        salary=salary,
        location=location,
        experience=experience,
        education=education,
        url=href,
    )
