import os
from dotenv import load_dotenv

load_dotenv()

POSTGRES_URL = os.getenv(
    "POSTGRES_URL",
    "postgresql+pg8000://weather_user:weather_pass@localhost:5432/weather_db"
)

MYSQL_URL = os.getenv(
    "MYSQL_URL",
    "mysql+pymysql://weather_user:weather_pass@localhost:3306/weather_db?charset=utf8mb4"
)

ACTIVE_DB_URL = os.getenv("ACTIVE_DB_URL", POSTGRES_URL)