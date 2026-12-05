from clients.http import NotFoundError, ServiceError, get_json, is_finite_number


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_DESCRIPTIONS = {
    0: "ясно",
    1: "преимущественно ясно",
    2: "переменная облачность",
    3: "пасмурно",
    45: "туман",
    48: "туман с изморозью",
    51: "слабая морось",
    53: "умеренная морось",
    55: "сильная морось",
    56: "слабая ледяная морось",
    57: "сильная ледяная морось",
    61: "слабый дождь",
    63: "умеренный дождь",
    65: "сильный дождь",
    66: "слабый ледяной дождь",
    67: "сильный ледяной дождь",
    71: "слабый снег",
    73: "умеренный снег",
    75: "сильный снег",
    77: "снежные зёрна",
    80: "небольшой ливень",
    81: "умеренный ливень",
    82: "сильный ливень",
    85: "слабый снежный заряд",
    86: "сильный снежный заряд",
    95: "гроза",
    96: "гроза с небольшим градом",
    97: "сильная гроза",
    99: "гроза с сильным градом",
}


def get_weather(city: str) -> dict:
    search = get_json(
        GEOCODING_URL,
        service="Open-Meteo",
        params={"name": city, "count": 1},
    )
    locations = search.get("results")
    # При пустом поиске Open-Meteo может опустить поле results.
    if "results" not in search and is_finite_number(search.get("generationtime_ms")):
        locations = []
    if not isinstance(locations, list):
        raise ServiceError("Open-Meteo вернул некорректный список городов.")
    if not locations:
        raise NotFoundError(f"Город «{city}» не найден.")

    location = locations[0]
    if not isinstance(location, dict):
        raise ServiceError("Open-Meteo вернул некорректные данные о городе.")
    latitude = location.get("latitude")
    longitude = location.get("longitude")
    if not (
        is_finite_number(latitude)
        and -90 <= latitude <= 90
        and is_finite_number(longitude)
        and -180 <= longitude <= 180
    ):
        raise ServiceError("Open-Meteo вернул некорректные координаты города.")

    forecast = get_json(
        FORECAST_URL,
        service="Open-Meteo",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,weather_code",
            "temperature_unit": "celsius",
        },
    )
    current = forecast.get("current")
    if not isinstance(current, dict):
        raise ServiceError("Open-Meteo не вернул текущую погоду.")

    temperature = current.get("temperature_2m")
    if not is_finite_number(temperature):
        raise ServiceError("Open-Meteo вернул некорректную температуру.")

    weather_code = current.get("weather_code")
    if not is_finite_number(weather_code) or weather_code not in WEATHER_DESCRIPTIONS:
        raise ServiceError("Open-Meteo вернул неизвестный код погоды.")

    return {
        "temp_c": float(temperature),
        "description": WEATHER_DESCRIPTIONS[weather_code],
    }
