import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "8972722379:AAGb6mnyAIXvu3JxLshUAf9sIeTa3-r0fAA")
GROUP_ID = int(os.getenv("GROUP_ID", "-1004266009003"))  # negative for groups

# Factor ELD
ELD_BASE_URL = os.getenv("ELD_BASE_URL", "https://api.drivehos.app")
PROVIDER_KEY = os.getenv("PROVIDER_KEY", "96629a2842e6d7ada54a17f55fceefaf522327e90a86691c2f659602c621a292")

# Leader ELD
LEADER_API_KEY = os.getenv("LEADER_API_KEY", "")
LEADER_BASE_URL = os.getenv("LEADER_BASE_URL", "https://api.leadereld.com")

# TT ELD
TT_API_KEY = os.getenv("TT_API_KEY", "")
TT_BASE_URL = os.getenv("TT_BASE_URL", "https://api.tteld.com")

# Web panel
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-in-production-super-secret-key")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./eld_bot.db")

# Alert thresholds (minutes)
WARN_THRESHOLD_MIN = 30
ZERO_THRESHOLD_MIN = 0
REPEAT_INTERVAL_MIN = 30   # repeat alert every 30 min when at 0
