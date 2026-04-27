"""
Service layer — бізнес-логіка.
Layered Architecture:
  CLI → Service → Repository → DB
"""
import re
from datetime import date, time, datetime
from typing import Optional, List

import pandas as pd
from sqlalchemy.orm import Session

from models import WeatherRecord, AirQuality, WindDirectionEnum
from repository import WeatherRepository, AirQualityRepository
from repository.weather_repo import _compute_safe


# ── Парсинг часу формату "06:30 AM" ─────────────────────────────────────────
def _parse_time(val) -> Optional[time]:
    if not val or pd.isna(val):
        return None
    s = str(val).strip()
    for fmt in ("%I:%M %p", "%H:%M"):
        try:
            return datetime.strptime(s, fmt).time()
        except ValueError:
            pass
    return None


def _parse_date(val) -> Optional[date]:
    if not val or pd.isna(val):
        return None
    s = str(val).strip()[:10]   # беремо тільки дату "YYYY-MM-DD"
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def _safe_float(val) -> Optional[float]:
    try:
        return float(val) if val and not pd.isna(val) else None
    except (TypeError, ValueError):
        return None


def _safe_int(val) -> Optional[int]:
    try:
        return int(val) if val and not pd.isna(val) else None
    except (TypeError, ValueError):
        return None


def _parse_wind_dir(val) -> Optional[WindDirectionEnum]:
    if not val or pd.isna(val):
        return None
    s = str(val).strip().upper()
    try:
        return WindDirectionEnum(s)
    except ValueError:
        return None


# ── Сервіс завантаження CSV ──────────────────────────────────────────────────
class WeatherImportService:
    """Зчитування CSV та збереження в БД."""

    def __init__(self, session: Session):
        self.session = session
        self.weather_repo = WeatherRepository(session)
        self.aq_repo = AirQualityRepository(session)

    def import_csv(self, filepath: str, limit: Optional[int] = None) -> int:
        df = pd.read_csv(filepath)
        if limit:
            df = df.head(limit)

        count = 0
        for _, row in df.iterrows():
            record = WeatherRecord(
                country       = str(row.get("country", "")).strip(),
                location_name = str(row.get("location_name", "")).strip(),
                wind_degree   = _safe_int(row.get("wind_degree")),
                wind_kph      = _safe_float(row.get("wind_kph")),
                wind_mph      = _safe_float(row.get("wind_mph")),
                gust_kph      = _safe_float(row.get("gust_kph")),
                wind_direction= _parse_wind_dir(row.get("wind_direction")),
                last_updated  = _parse_date(row.get("last_updated")),
                sunrise       = _parse_time(row.get("sunrise")),
                sunset        = _parse_time(row.get("sunset")),
                temperature_c = _safe_float(row.get("temperature_celsius")),
                feels_like_c  = _safe_float(row.get("feels_like_celsius")),
                humidity      = _safe_int(row.get("humidity")),
            )
            self.weather_repo.add_record(record)

            aq = AirQuality(
                weather_record_id        = record.id,
                air_quality_co           = _safe_float(row.get("air_quality_Carbon_Monoxide")),
                air_quality_ozone        = _safe_float(row.get("air_quality_Ozone")),
                air_quality_no2          = _safe_float(row.get("air_quality_Nitrogen_dioxide")),
                air_quality_so2          = _safe_float(row.get("air_quality_Sulphur_dioxide")),
                air_quality_pm2_5        = _safe_float(row.get("air_quality_PM2.5")),
                air_quality_pm10         = _safe_float(row.get("air_quality_PM10")),
                air_quality_us_epa_index = _safe_int(row.get("air_quality_us-epa-index")),
                air_quality_gb_defra_index = _safe_int(row.get("air_quality_gb-defra-index")),
            )
            aq.is_safe_to_go_outside = _compute_safe(aq)
            self.aq_repo.add(aq)
            count += 1

        self.session.commit()
        return count


# ── Сервіс запитів (Завдання 4) ──────────────────────────────────────────────
class WeatherQueryService:
    def __init__(self, session: Session):
        self.session = session
        self.repo = WeatherRepository(session)

    def query(
        self,
        country: str,
        target_date: date,
        location: Optional[str] = None
    ) -> List[WeatherRecord]:
        return self.repo.get_by_country_and_date(country, target_date, location)
