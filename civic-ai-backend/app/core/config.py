
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


class Settings:
    # Application Configuration
    APP_NAME: str = os.getenv("APP_NAME", "Civic AI Backend")
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_DEBUG: bool = os.getenv("APP_DEBUG", "False").lower() == "true"

    # Database Configuration
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "civic_ai_user")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "civic_ai_db")

    # Leakage Detection Configuration
    LEAKAGE_THRESHOLD_PERCENT: float = float(
        os.getenv("LEAKAGE_THRESHOLD_PERCENT", "10")
    )

    LEAKAGE_MIN_DURATION_SECONDS: int = int(
        os.getenv("LEAKAGE_MIN_DURATION_SECONDS", "60")
    )

    LEAKAGE_MIN_READINGS: int = int(
        os.getenv("LEAKAGE_MIN_READINGS", "3")
    )

    LEAKAGE_MAX_READING_GAP_SECONDS: int = int(
        os.getenv("LEAKAGE_MAX_READING_GAP_SECONDS", "90")
    )

    LEAKAGE_MIN_INLET_FLOW: float = float(
        os.getenv("LEAKAGE_MIN_INLET_FLOW", "0.1")
    )

    LEAKAGE_HIGH_SEVERITY_PERCENT: float = float(
        os.getenv("LEAKAGE_HIGH_SEVERITY_PERCENT", "30")
    )

    # JWT Configuration
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")

    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )

    # Valve Control Configuration
    CONTROL_DEVICE_MAX_AGE_SECONDS: int = int(
        os.getenv("CONTROL_DEVICE_MAX_AGE_SECONDS", "120")
    )


settings = Settings()


# Validate JWT Configuration
if not settings.JWT_SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY is missing in .env file")

if settings.JWT_ALGORITHM != "HS256":
    raise ValueError("Only HS256 algorithm is supported")

if settings.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
    raise ValueError(
        "ACCESS_TOKEN_EXPIRE_MINUTES must be greater than 0"
    )

# Validate Leakage Detection Configuration
if settings.LEAKAGE_THRESHOLD_PERCENT <= 0:
    raise ValueError("LEAKAGE_THRESHOLD_PERCENT must be greater than 0")

if settings.LEAKAGE_MIN_DURATION_SECONDS <= 0:
    raise ValueError("LEAKAGE_MIN_DURATION_SECONDS must be greater than 0")

if settings.LEAKAGE_MIN_READINGS < 2:
    raise ValueError("LEAKAGE_MIN_READINGS must be at least 2")

if settings.LEAKAGE_MAX_READING_GAP_SECONDS <= 0:
    raise ValueError("LEAKAGE_MAX_READING_GAP_SECONDS must be greater than 0")

if settings.LEAKAGE_MIN_INLET_FLOW < 0:
    raise ValueError("LEAKAGE_MIN_INLET_FLOW cannot be negative")

if settings.LEAKAGE_HIGH_SEVERITY_PERCENT <= settings.LEAKAGE_THRESHOLD_PERCENT:
    raise ValueError(
        "LEAKAGE_HIGH_SEVERITY_PERCENT must be greater than "
        "LEAKAGE_THRESHOLD_PERCENT"
    )

