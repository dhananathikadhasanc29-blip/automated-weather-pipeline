import logging
import os
import sys

import pandas as pd
import requests
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(BASE_DIR, "pipeline.log")),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("weather")

CITIES = {
    "Chennai": (13.08, 80.27),
    "Madurai": (9.93, 78.12),
    "Coimbatore": (11.02, 76.96),
    "Trichy": (10.80, 78.69),
    "Thanjavur": (10.79, 79.14),
}
API_URL = "https://api.open-meteo.com/v1/forecast"
DB_NAME = "automated_weather_db"


def extract():
    rows = []
    for city, (lat, lon) in CITIES.items():
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "Asia/Kolkata",
            "forecast_days": 7,
        }
        response = requests.get(API_URL, params=params, timeout=30)
        response.raise_for_status()
        daily = response.json()["daily"]
        for i in range(len(daily["time"])):
            rows.append({
                "city": city,
                "date": daily["time"][i],
                "temp_max": daily["temperature_2m_max"][i],
                "temp_min": daily["temperature_2m_min"][i],
                "rain_mm": daily["precipitation_sum"][i],
            })
        log.info("Extracted %s days for %s", len(daily["time"]), city)
    return rows


def transform(rows):
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["temp_avg"] = ((df["temp_max"] + df["temp_min"]) / 2).round(1)
    df = df.drop_duplicates(subset=["city", "date"])
    log.info("Transformed data: %s rows", len(df))
    return df


def get_engine(database=None):
    password = os.environ.get("MYSQL_PASSWORD")
    if not password:
        raise RuntimeError("MYSQL_PASSWORD setting not found")
    url = URL.create("mysql+pymysql", username="root", password=password,
                     host="localhost", port=3306, database=database)
    return create_engine(url)


def load(df):
    with get_engine().begin() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}"))

    engine = get_engine(DB_NAME)
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS daily_weather (
                city VARCHAR(50) NOT NULL,
                `date` DATE NOT NULL,
                temp_max FLOAT,
                temp_min FLOAT,
                rain_mm FLOAT,
                temp_avg FLOAT,
                loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (city, `date`)
            )
        """))
        records = df.astype(object).where(df.notna(), None).to_dict("records")
        conn.execute(text("""
            INSERT INTO daily_weather (city, `date`, temp_max, temp_min, rain_mm, temp_avg)
            VALUES (:city, :date, :temp_max, :temp_min, :rain_mm, :temp_avg) AS new
            ON DUPLICATE KEY UPDATE
                temp_max = new.temp_max,
                temp_min = new.temp_min,
                rain_mm = new.rain_mm,
                temp_avg = new.temp_avg
        """), records)
        total = conn.execute(text("SELECT COUNT(*) FROM daily_weather")).scalar()
    log.info("Load finished. Rows in table: %s", total)


def main():
    log.info("Pipeline started")
    try:
        rows = extract()
        df = transform(rows)
        load(df)
    except Exception:
        log.exception("Pipeline failed")
        sys.exit(1)
    log.info("Pipeline finished successfully")


if __name__ == "__main__":
    main()