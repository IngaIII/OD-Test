from __future__ import annotations

from pathlib import Path
import requests
import pandas as pd

"""
Collect hourly weather and irradiance data from the Open-Meteo archive API.

This script fetches:
- shortwave_radiation (GHI)
- global_tilted_irradiance (GTI)
- temperature_2m
- wind_speed_10m

Notes
-----
- The script requests wind speed in m/s.
"""

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
BASE_DIR = Path(__file__).resolve().parent

def fetch_openmeteo_day(
    tilt: float,
    azimuth: float,
    latitude: float,
    longitude: float,
    date_start_str: str,
    date_end_str: str,
) -> pd.DataFrame:
    
# data to sent on the API
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": date_start_str,
        "end_date": date_end_str,
        "tilt": tilt,
        "azimuth": azimuth,
        "hourly": "shortwave_radiation,global_tilted_irradiance,temperature_2m,wind_speed_10m",
        "timezone": "auto",
        "wind_speed_unit": "ms",
    }
    # Sends request to the API  and collect data
    response = requests.get(ARCHIVE_URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json() # converts response into python dictionary


    if "hourly" not in data:
        raise ValueError(f"Unexpected API response: {data}")

    hourly = data["hourly"]
    required = [
        "time",
        "shortwave_radiation",
        "global_tilted_irradiance",
        "temperature_2m",
        "wind_speed_10m",
    ]
    missing = [k for k in required if k not in hourly]
    if missing:
        raise ValueError(f"Missing hourly fields in API response: {missing}")

    df = pd.DataFrame(
        {
            "time": pd.to_datetime(hourly["time"]),
            "tilt": tilt,
            "azimuth": azimuth,
            "latitude": latitude,
            "longitude": longitude,
            "shortwave_radiation": hourly["shortwave_radiation"],
            "global_tilted_irradiance": hourly["global_tilted_irradiance"],
            "temperature_2m": hourly["temperature_2m"],
            "wind_speed_10m": hourly["wind_speed_10m"],
        }
    )

    #df.to_csv("meteo-data.csv", index=False)
    return df
