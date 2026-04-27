"""
ORM-моделі (Завдання 1)
Таблиця weather_records — загальні дані погоди.
Таблиця air_quality      — стан повітря (категорія 2), винесено після міграції.
"""

import enum
from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    Date, Time, DateTime, Enum, ForeignKey, Text
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class WindDirectionEnum(str, enum.Enum):
    N   = "N"
    NNE = "NNE"
    NE  = "NE"
    ENE = "ENE"
    E   = "E"
    ESE = "ESE"
    SE  = "SE"
    SSE = "SSE"
    S   = "S"
    SSW = "SSW"
    SW  = "SW"
    WSW = "WSW"
    W   = "W"
    WNW = "WNW"
    NW  = "NW"
    NNW = "NNW"


class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id            = Column(Integer, primary_key=True, autoincrement=True)

    country       = Column(String(100), nullable=False, index=True)
    location_name = Column(String(200), nullable=False)

    wind_degree    = Column(Integer, nullable=True)

    wind_kph       = Column(Float,   nullable=True)
    wind_mph       = Column(Float,   nullable=True)
    gust_kph       = Column(Float,   nullable=True)

    wind_direction = Column(Enum(WindDirectionEnum), nullable=True)

    last_updated   = Column(Date,    nullable=True, index=True)

    sunrise        = Column(Time,    nullable=True)
    sunset         = Column(Time,    nullable=True)

    temperature_c  = Column(Float,   nullable=True)
    feels_like_c   = Column(Float,   nullable=True)
    humidity       = Column(Integer, nullable=True)

    air_quality    = relationship(
        "AirQuality",
        back_populates="weather_record",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<WeatherRecord id={self.id} country={self.country} date={self.last_updated}>"


class AirQuality(Base):
    __tablename__ = "air_quality"

    id                   = Column(Integer, primary_key=True, autoincrement=True)
    weather_record_id    = Column(
        Integer,
        ForeignKey("weather_records.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )

    air_quality_co       = Column(Float,   nullable=True)   # CO (мкг/м³)
    air_quality_ozone    = Column(Float,   nullable=True)   # O3 (мкг/м³)
    air_quality_no2      = Column(Float,   nullable=True)   # NO2 (мкг/м³)
    air_quality_so2      = Column(Float,   nullable=True)   # SO2 (мкг/м³)
    air_quality_pm2_5    = Column(Float,   nullable=True)   # PM2.5 (мкг/м³)
    air_quality_pm10     = Column(Float,   nullable=True)   # PM10 (мкг/м³)
    air_quality_us_epa_index  = Column(Integer, nullable=True)  # US EPA AQI (1-6)
    air_quality_gb_defra_index = Column(Integer, nullable=True) # GB DEFRA AQI (1-10)

    
    is_safe_to_go_outside = Column(Boolean, nullable=True, default=None)

    weather_record = relationship("WeatherRecord", back_populates="air_quality")

    def __repr__(self):
        return (
            f"<AirQuality id={self.id} "
            f"pm2_5={self.air_quality_pm2_5} "
            f"safe={self.is_safe_to_go_outside}>"
        )
