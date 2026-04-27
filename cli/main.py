"""
CLI — консольний інтерфейс (Завдання 4).
Використання:
  python cli/main.py query --country Ukraine --date 2023-01-15
  python cli/main.py import --file GlobalWeatherRepository.csv --limit 500
  python cli/main.py recalculate
"""
import argparse
import sys
import os
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config.database import ACTIVE_DB_URL
from services import WeatherImportService, WeatherQueryService
from repository import AirQualityRepository


def get_session():
    engine = create_engine(ACTIVE_DB_URL)
    Session = sessionmaker(bind=engine)
    return Session()


# ── QUERY ────────────────────────────────────────────────────────────────────
def cmd_query(args):
    session = get_session()
    try:
        target_date = date.fromisoformat(args.date)
        svc = WeatherQueryService(session)
        records = svc.query(args.country, target_date, args.location)

        if not records:
            print(f"\n⚠️  Записів не знайдено для country='{args.country}' date='{args.date}'")
            return

        print(f"\n📍 Знайдено {len(records)} записів:\n")
        print("=" * 80)
        for r in records:
            print(f"  Країна:        {r.country}")
            print(f"  Місто:         {r.location_name}")
            print(f"  Дата:          {r.last_updated}")
            print(f"  Температура:   {r.temperature_c}°C (відчувається {r.feels_like_c}°C)")
            print(f"  Вологість:     {r.humidity}%")
            print(f"  Вітер:         {r.wind_kph} км/г, {r.wind_direction}, {r.wind_degree}°")
            print(f"  Схід/захід:    {r.sunrise} / {r.sunset}")

            if r.air_quality:
                aq = r.air_quality
                print(f"  ── Якість повітря ──")
                print(f"  CO:            {aq.air_quality_co} мкг/м³")
                print(f"  O3:            {aq.air_quality_ozone} мкг/м³")
                print(f"  NO2:           {aq.air_quality_no2} мкг/м³")
                print(f"  SO2:           {aq.air_quality_so2} мкг/м³")
                print(f"  PM2.5:         {aq.air_quality_pm2_5} мкг/м³")
                print(f"  PM10:          {aq.air_quality_pm10} мкг/м³")
                print(f"  US EPA Index:  {aq.air_quality_us_epa_index}")
                print(f"  GB DEFRA:      {aq.air_quality_gb_defra_index}")
                safe = aq.is_safe_to_go_outside
                if safe is None:
                    icon = "❓"
                    text = "Даних недостатньо"
                elif safe:
                    icon = "✅"
                    text = "ТАК — виходити безпечно"
                else:
                    icon = "❌"
                    text = "НІ — повітря забруднене"
                print(f"  Виходити?      {icon} {text}")
            print("-" * 80)
    finally:
        session.close()


# ── IMPORT ───────────────────────────────────────────────────────────────────
def cmd_import(args):
    session = get_session()
    try:
        svc = WeatherImportService(session)
        print(f"⏳ Завантаження файлу: {args.file} (limit={args.limit})")
        n = svc.import_csv(args.file, limit=args.limit)
        print(f"✅ Імпортовано {n} записів.")
    finally:
        session.close()


# ── RECALCULATE ──────────────────────────────────────────────────────────────
def cmd_recalculate(args):
    session = get_session()
    try:
        repo = AirQualityRepository(session)
        n = repo.recalculate_safe_flag()
        session.commit()
        print(f"✅ Перераховано is_safe_to_go_outside для {n} записів.")
    finally:
        session.close()


# ── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Weather DB CLI")
    sub = parser.add_subparsers(dest="command")

    # query
    q = sub.add_parser("query", help="Запит погоди за країною та датою")
    q.add_argument("--country",  required=True, help="Назва країни (частина)")
    q.add_argument("--date",     required=True, help="Дата YYYY-MM-DD")
    q.add_argument("--location", default=None,  help="Назва міста (опціонально)")

    # import
    i = sub.add_parser("import", help="Завантажити CSV у БД")
    i.add_argument("--file",  required=True, help="Шлях до CSV файлу")
    i.add_argument("--limit", type=int, default=None, help="Максимальна кількість рядків")

    # recalculate
    sub.add_parser("recalculate", help="Перерахувати is_safe_to_go_outside")

    args = parser.parse_args()

    if args.command == "query":
        cmd_query(args)
    elif args.command == "import":
        cmd_import(args)
    elif args.command == "recalculate":
        cmd_recalculate(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
