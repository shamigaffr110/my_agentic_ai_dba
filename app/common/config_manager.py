# =========================================================
# Configuration Manager
# Autonomous AI DBA Operations Platform
# =========================================================

import os
from dotenv import load_dotenv

load_dotenv()

# =========================================================
# DATABASE CONFIGURATION
# =========================================================

SQL_SERVER = os.getenv("DB_SERVER", "localhost")
DATABASE_NAME = os.getenv("DB_DATABASE", "AdventureWorks2019")
DB_USERNAME = os.getenv("DB_USERNAME", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# =========================================================
# AI CONFIGURATION
# =========================================================

OPENROUTER_API_KEY = os.getenv("OPENAI_API_KEY", "YOUR_API_KEY")
AI_MODEL = "openai/gpt-4o-mini"
AI_BASE_URL = "https://openrouter.ai/api/v1"

# =========================================================
# AUTHENTICATION CONFIGURATION
# =========================================================

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "ai-dba-platform-super-secret-key-2026-change-in-prod")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 480

# =========================================================
# AZURE CONFIGURATION
# =========================================================

AZURE_SUBSCRIPTION_ID = os.getenv("AZURE_SUBSCRIPTION_ID", "")
AZURE_RESOURCE_GROUP = os.getenv("AZURE_RESOURCE_GROUP", "")
AZURE_SQL_SERVER = os.getenv("AZURE_SQL_SERVER", "")
AZURE_KEY_VAULT_URL = os.getenv("AZURE_KEY_VAULT_URL", "")

# =========================================================
# STORAGE CONFIGURATION
# =========================================================

REPORT_FOLDER = "reports"
AUDIT_FOLDER = "audit_logs"
EXCEL_FOLDER = "reports/excel"
DATA_FOLDER = "data"

# =========================================================
# MONITORING THRESHOLDS
# =========================================================

CPU_THRESHOLD = int(os.getenv("CPU_THRESHOLD", "10000"))
LONG_QUERY_THRESHOLD = int(os.getenv("LONG_QUERY_THRESHOLD", "30000"))
BLOCKING_THRESHOLD = int(os.getenv("BLOCKING_THRESHOLD", "5"))
DB_SIZE_WARNING_GB = float(os.getenv("DB_SIZE_WARNING_GB", "50.0"))

# =========================================================
# NOTIFICATION CONFIGURATION
# =========================================================

EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "True").lower() == "true"
EMAIL_SMTP_HOST = os.getenv("EMAIL_SMTP_HOST", "smtp.office365.com")
EMAIL_SMTP_PORT = int(os.getenv("EMAIL_SMTP_PORT", "587"))
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "dba-alerts@company.com")
EMAIL_RECIPIENTS = os.getenv("EMAIL_RECIPIENTS", "dba-team@company.com").split(",")
EMAIL_USERNAME = os.getenv("EMAIL_USERNAME", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")

TEAMS_ENABLED = os.getenv("TEAMS_ENABLED", "True").lower() == "true"
TEAMS_WEBHOOK_URL = os.getenv("TEAMS_WEBHOOK_URL", "")

# =========================================================
# SCHEDULER CONFIGURATION
# =========================================================

SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "True").lower() == "true"
SCHEDULER_INTERVAL_SECONDS = int(os.getenv("SCHEDULER_INTERVAL_SECONDS", "30"))

# =========================================================
# PLATFORM SETTINGS
# =========================================================

PLATFORM_NAME = "Autonomous AI DBA Operations Platform"
PLATFORM_VERSION = "2.0.0"
PLATFORM_ENV = os.getenv("PLATFORM_ENV", "development")
