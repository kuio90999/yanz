import os

# 搜索关键词
KEYWORDS = [
    "机械工程师",
    "机械设计",
    "设备工程师",
    "工程造价",
    "土建造价工程师",
]

# 目标城市 (Boss直聘城市编码)
# 嘉兴: 101210300
CITY_CODE = "101210300"
CITY_NAME = "嘉兴"

# 目标区域（从职位地点文本中筛选）
TARGET_DISTRICTS = ["秀洲区", "南湖区", "海盐县"]

# 工作经验过滤：只保留 5 年以下的职位
# Boss直聘工作经验字段格式：经验不限, 1年以内, 1-3年, 3-5年, 5-10年, 10年以上
MAX_EXPERIENCE_YEARS = 5

# 邮件配置（从环境变量读取）
SMTP_HOST = "smtp.163.com"
SMTP_PORT = 465
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")  # 163邮箱的授权码
MAIL_TO = os.environ.get("MAIL_TO", "woaitomato2@163.com")

# Boss直聘搜索 URL 模板
SEARCH_URL_TEMPLATE = "https://www.zhipin.com/web/geek/job?query={keyword}&city={city_code}"
