import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(BASE_DIR, "data_analytics.db")

SECRET_KEY = os.environ.get("SECRET_KEY", "data-analytics-hub-secret-key-2024")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_UPLOAD_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".csv", ".json"}

APP_TITLE = "DataAnalyticsHub"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "数据分析仪表板平台 - 支持数据导入、SQL查询、图表可视化和报表生成"