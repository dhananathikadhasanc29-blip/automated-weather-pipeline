import requests


def extract():
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": 11.34,
        "longitude": 77.73,
        "current": "temperature_2m,relative_humidity_2m"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()

    print("Weather Data Extracted Successfully!")

    return data


def transform(data):
    current = data["current"]

    clean_data = {
        "city": "Erode",
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "recorded_at": current["time"]
    }

    print("Weather Data Transformed Successfully!")
    print(clean_data)

    return clean_data


if __name__ == "__main__":
    raw_data = extract()
    clean_data = transform(raw_data)

import requests
import mysql.connector


def extract():
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": 11.34,
        "longitude": 77.73,
        "current": "temperature_2m,relative_humidity_2m"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()

    print("Weather Data Extracted Successfully!")
    return data


def transform(data):
    current = data["current"]

    clean_data = {
        "city": "Erode",
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "recorded_at": current["time"]
    }

    print("Weather Data Transformed Successfully!")
    return clean_data


def load(data):
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD",
        database="weather_db"
    )

    cursor = connection.cursor()

    sql = """
        INSERT INTO weather_data
        (city, temperature, humidity, recorded_at)
        VALUES (%s, %s, %s, %s)
    """

    values = (
        data["city"],
        data["temperature"],
        data["humidity"],
        data["recorded_at"]
    )

    cursor.execute(sql, values)
    connection.commit()

    cursor.close()
    connection.close()

    print("Weather Data Loaded Successfully!")


if __name__ == "__main__":
    raw_data = extract()
    clean_data = transform(raw_data)
    load(clean_data)

    print("Weather Pipeline Completed!")


