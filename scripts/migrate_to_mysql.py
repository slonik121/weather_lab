"""
Завдання 5: Міграція PostgreSQL → MySQL
Скрипт:
  1. Зчитує всі дані з PostgreSQL
  2. Накочує всі Alembic-міграції на MySQL
  3. Записує дані в MySQL
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config.database import POSTGRES_URL, MYSQL_URL
from models import Base, WeatherRecord, AirQuality


def migrate_pg_to_mysql():
    print("=" * 60)
    print("  PostgreSQL → MySQL Migration")
    print("=" * 60)

    # ── 1. Підключення до PostgreSQL ────────────────────────────
    print("\n[1/4] Підключення до PostgreSQL...")
    
    # Жорстко задаємо правильний URL з pg8000 (замініть ВАШ_ПАРОЛЬ на пароль від бази)
    safe_pg_url = "postgresql+pg8000://postgres:21122005@localhost:5432/weather_db"
    
    pg_engine = create_engine(safe_pg_url)
    PGSession = sessionmaker(bind=pg_engine)
    pg_session = PGSession()

    # ── 2. Зчитуємо всі дані з PostgreSQL ───────────────────────
    print("[2/4] Зчитування даних...")
    records = pg_session.query(WeatherRecord).all()
    print(f"      Знайдено {len(records)} записів у weather_records")

    # Збираємо дані в plain dicts (поза сесією)
    data = []
    for r in records:
        aq_data = None
        if r.air_quality:
            aq = r.air_quality
            aq_data = dict(
                air_quality_co=aq.air_quality_co,
                air_quality_ozone=aq.air_quality_ozone,
                air_quality_no2=aq.air_quality_no2,
                air_quality_so2=aq.air_quality_so2,
                air_quality_pm2_5=aq.air_quality_pm2_5,
                air_quality_pm10=aq.air_quality_pm10,
                air_quality_us_epa_index=aq.air_quality_us_epa_index,
                air_quality_gb_defra_index=aq.air_quality_gb_defra_index,
                is_safe_to_go_outside=aq.is_safe_to_go_outside,
            )
        data.append((
            dict(
                country=r.country,
                location_name=r.location_name,
                wind_degree=r.wind_degree,
                wind_kph=r.wind_kph,
                wind_mph=r.wind_mph,
                gust_kph=r.gust_kph,
                wind_direction=r.wind_direction.value if r.wind_direction else None,
                last_updated=r.last_updated,
                sunrise=r.sunrise,
                sunset=r.sunset,
                temperature_c=r.temperature_c,
                feels_like_c=r.feels_like_c,
                humidity=r.humidity,
            ),
            aq_data
        ))
    pg_session.close()

    # ── 3. Накочуємо схему на MySQL ──────────────────────────────
    print("[3/4] Створення схеми на MySQL (Alembic)...")
    os.environ["ACTIVE_DB_URL"] = MYSQL_URL
    result = os.system(
        f"cd {os.path.dirname(__file__)}/.."
        f" && ACTIVE_DB_URL='{MYSQL_URL}' alembic upgrade head"
    )
    if result != 0:
        print("      ⚠️  Alembic завершився з помилкою. Спробуємо через SQLAlchemy...")
        mysql_engine = create_engine(MYSQL_URL)
        Base.metadata.create_all(mysql_engine)
    else:
        mysql_engine = create_engine(MYSQL_URL)

    # ── 4. Записуємо дані в MySQL ────────────────────────────────
    print("[4/4] Запис даних у MySQL...")
    MSession = sessionmaker(bind=mysql_engine)
    m_session = MSession()

    from models import WindDirectionEnum
    inserted = 0
    for rec_data, aq_data in data:
        wd_val = rec_data.pop("wind_direction")
        new_rec = WeatherRecord(
            **rec_data,
            wind_direction=WindDirectionEnum(wd_val) if wd_val else None
        )
        m_session.add(new_rec)
        m_session.flush()

        if aq_data:
            new_aq = AirQuality(weather_record_id=new_rec.id, **aq_data)
            m_session.add(new_aq)
        inserted += 1

    m_session.commit()
    m_session.close()

    print(f"\n✅ Готово! Перенесено {inserted} записів у MySQL.")
    print("   Тепер обидві БД містять однакові дані.")
    print("=" * 60)


if __name__ == "__main__":
    migrate_pg_to_mysql()
