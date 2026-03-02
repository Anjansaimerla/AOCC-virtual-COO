"""Core configuration — loads env vars and app settings."""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME: str = "AOCC — AI Operations Command Center"
    VERSION: str = "1.0.0"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    # Gemini AI
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = "gemini-2.0-flash"

    # Agent scan intervals (seconds)
    OPS_SCAN_INTERVAL: int = 30
    SALES_SCAN_INTERVAL: int = 45

    # Ops rule thresholds
    CAPACITY_ALERT_THRESHOLD: float = 1.0  # 100%
    VELOCITY_DROP_ALERT_PCT: float = 15.0  # 15% decline
    BLOCKED_TASKS_THRESHOLD: int = 3
    INACTIVITY_HOURS: int = 48
    OVERDUE_IN_PROGRESS_ALERT: bool = True

    # Sales rule thresholds
    STAGNANT_DEAL_DAYS: int = 14
    NEGLECTED_LEAD_DAYS: int = 7
    HIGH_VALUE_THRESHOLD: float = 200000  # ₹2L+
    HOT_LEAD_SCORE: int = 85
    WARM_LEAD_SCORE: int = 50

    @property
    def has_gemini_key(self) -> bool:
        return bool(self.GEMINI_API_KEY)


settings = Settings()
