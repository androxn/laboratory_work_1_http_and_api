import time
from math import isfinite

import requests
from requests.exceptions import ConnectionError, RequestException, Timeout


TIMEOUT = 8
MAX_ATTEMPTS = 3
RETRY_STATUSES = {429, 500, 502, 503, 504}


class NotFoundError(Exception):
    """Город или валютная пара не найдены."""


class ServiceError(Exception):
    """Ошибка запроса или некорректный ответ API."""


def is_finite_number(value) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def get_json(url, *, service, params=None, not_found_statuses=()) -> dict:
    for attempt in range(1, MAX_ATTEMPTS + 1):
        last_try = attempt == MAX_ATTEMPTS
        delay = attempt
        try:
            response = requests.get(url, params=params, timeout=TIMEOUT)
        except (Timeout, ConnectionError) as error:
            if last_try:
                raise ServiceError(f"{service} не ответил. Попыток: {MAX_ATTEMPTS}.") from error
        except RequestException as error:
            raise ServiceError(f"Ошибка HTTP-запроса к {service}.") from error
        else:
            status = response.status_code
            if status == 200:
                break
            if status in not_found_statuses:
                raise NotFoundError(f"{service} вернул HTTP {status}.")
            if last_try or status not in RETRY_STATUSES:
                raise ServiceError(f"{service} вернул HTTP {status}.")
            if status == 429:
                retry_after = response.headers.get("Retry-After", "").strip()
                if retry_after.isdecimal():
                    delay = int(retry_after)

        time.sleep(delay)

    try:
        data = response.json()
    except ValueError as error:
        raise ServiceError(f"{service} вернул неверный JSON.") from error

    if not isinstance(data, dict):
        raise ServiceError(f"{service} должен вернуть JSON-объект.")

    return data
