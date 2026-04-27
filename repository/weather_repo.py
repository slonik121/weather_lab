"""
Repository layer — весь доступ до БД через цей модуль.
"""
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from datetime import date
from typing import Optional, List

from models import WeatherRecord, AirQuality


class WeatherRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_record(self, record: WeatherRecord) -> WeatherRecord:
        self.session.add(record)
        self.session.flush()
        return record

    def get_by_country_and_date(
        self,
        country: str,
        target_date: date,
        location: Optional[str] = None
    ) -> List[WeatherRecord]:
        stmt = (
            select(WeatherRecord)
            .where(
                and_(
                    WeatherRecord.country.ilike(f"%{country}%"),
                    WeatherRecord.last_updated == target_date,
                )
            )
        )
        if location:
            stmt = stmt.where(WeatherRecord.location_name.ilike(f"%{location}%"))
        return list(self.session.scalars(stmt).all())

    def get_all(self, limit: int = 100) -> List[WeatherRecord]:
        stmt = select(WeatherRecord).limit(limit)
        return list(self.session.scalars(stmt).all())


class AirQualityRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, aq: AirQuality) -> AirQuality:
        self.session.add(aq)
        self.session.flush()
        return aq

    def recalculate_safe_flag(self) -> int:
        """Перераховує is_safe_to_go_outside для всіх записів."""
        records = self.session.scalars(select(AirQuality)).all()
        updated = 0
        for aq in records:
            aq.is_safe_to_go_outside = _compute_safe(aq)
            updated += 1
        self.session.flush()
        return updated


def _compute_safe(aq: AirQuality) -> Optional[bool]:
    """
    Формула «Чи варто виходити на вулицю?»:
      - NULL  → якщо обидва показники відсутні
      - False → якщо PM2.5 > 35 мкг/м³ АБО US EPA Index >= 3
      - True  → інакше
    """
    if aq.air_quality_pm2_5 is None and aq.air_quality_us_epa_index is None:
        return None
    if (aq.air_quality_pm2_5 is not None and aq.air_quality_pm2_5 > 35) or \
       (aq.air_quality_us_epa_index is not None and aq.air_quality_us_epa_index >= 3):
        return False
    return True
