"""HTTP-клиент для коллекции SampleAPIs Coffee.

Создание горячего напитка
-------------------------

Запрос: ``POST https://api.sampleapis.com/coffee/hot``.

Заголовки:
- ``Accept: application/json`` — клиент ожидает JSON в ответе.
- ``Content-Type: application/json`` — тело запроса отправляется в формате JSON.

Тело запроса — JSON-объект со всеми четырьмя полями:
- ``title`` — название напитка;
- ``description`` — описание;
- ``ingredients`` — список ингредиентов;
- ``image`` — строка со ссылкой на изображение (может быть пустой строкой в
  локальном снимке данных).

Поле ``id`` клиент не задаёт: его назначает сервер и возвращает в созданном
объекте. По описанному в workshop контракту успешное создание возвращает
HTTP 201 и JSON-объект с полями запроса и ``id``; для совместимости также
принимается HTTP 200.

Предоставленный mock_server воспроизводит правила, сверенные авторами задания
с публичным API: при POST обязательны все четыре ключа, а ответ содержит
созданную запись. При этом сервер не проверяет типы и содержимое значений.
Клиент не вводит дополнительную предметную валидацию: он проверяет HTTP-статус,
JSON Content-Type и возможность разобрать JSON, а также ожидаемый тип данных
(список или объект). Тела ответов с ошибочными HTTP-статусами не разбираются.
"""

from __future__ import annotations

import requests

from app.exceptions import CoffeeApiError, CoffeeNotFoundError

JsonObject = dict[str, object]
DrinkId = int | str


class SampleApisCoffeeClient:
    def __init__(
        self,
        base_url: str = "https://api.sampleapis.com/coffee/hot",
        timeout: float = 10.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def list_drinks(self) -> list[JsonObject]:
        response = self._request("GET")
        data = self._parse_json(response)
        if not isinstance(data, list) or not all(
            isinstance(drink, dict) for drink in data
        ):
            raise CoffeeApiError("API вернуло некорректный список напитков")
        return data

    def get_drink(self, drink_id: DrinkId) -> JsonObject:
        response = self._request("GET", f"/{drink_id}")
        data = self._parse_json(response)
        if not isinstance(data, dict):
            raise CoffeeApiError("API вернуло некорректный объект напитка")
        return data

    def create_drink(self, payload: JsonObject) -> JsonObject:
        response = self._request("POST", payload=payload)
        data = self._parse_json(response)
        if not isinstance(data, dict):
            raise CoffeeApiError("API вернуло некорректный объект созданного напитка")
        return data

    def replace_drink(
        self,
        drink_id: DrinkId,
        payload: JsonObject,
    ) -> JsonObject:
        response = self._request("PUT", f"/{drink_id}", payload)
        data = self._parse_json(response)
        if not isinstance(data, dict):
            raise CoffeeApiError("API вернуло некорректный объект напитка после PUT")
        return data

    def update_drink(
        self,
        drink_id: DrinkId,
        changes: JsonObject,
    ) -> JsonObject:
        response = self._request("PATCH", f"/{drink_id}", changes)
        data = self._parse_json(response)
        if not isinstance(data, dict):
            raise CoffeeApiError("API вернуло некорректный объект напитка после PATCH")
        return data

    def delete_drink(self, drink_id: DrinkId) -> None:
        self._request("DELETE", f"/{drink_id}")

    def _request(
        self,
        method: str,
        path: str = "",
        payload: JsonObject | None = None,
    ) -> requests.Response:
        method = method.upper()
        url = f"{self._base_url}{path}"
        headers = {"Accept": "application/json"}
        request_options: dict[str, object] = {
            "method": method,
            "url": url,
            "headers": headers,
            "timeout": self._timeout,
        }

        if payload is not None:
            headers["Content-Type"] = "application/json"
            request_options["json"] = payload

        try:
            response = requests.request(**request_options)
        except requests.Timeout as error:
            raise CoffeeApiError(
                f"Тайм-аут при запросе {method} {url}"
            ) from error
        except requests.RequestException as error:
            raise CoffeeApiError(
                f"Сетевая ошибка при запросе {method} {url}"
            ) from error

        # Сначала проверяем статус. Например, HTML-страница с кодом 500 не
        # должна приводить к JSONDecodeError вместо CoffeeApiError.
        if response.status_code == 404:
            raise CoffeeNotFoundError(f"Напиток не найден: {url}")

        expected_statuses = {
            "GET": {200},
            "POST": {200, 201},
            "PUT": {200},
            "PATCH": {200},
            "DELETE": {200},
        }
        allowed = expected_statuses.get(method)
        if allowed is None or response.status_code not in allowed:
            raise CoffeeApiError(
                f"Неожиданный HTTP-статус {response.status_code} "
                f"для {method} {url}"
            )

        return response

    @staticmethod
    def _parse_json(response: requests.Response) -> object:
        content_type = response.headers.get("Content-Type", "")
        media_type = content_type.split(";", maxsplit=1)[0].strip().lower()
        is_json = media_type == "application/json" or (
            media_type.startswith("application/") and media_type.endswith("+json")
        )
        if not is_json:
            raise CoffeeApiError(
                f"Ожидался JSON, получен Content-Type: {content_type or 'не указан'}"
            )

        try:
            return response.json()
        except (ValueError, requests.exceptions.JSONDecodeError) as error:
            raise CoffeeApiError("API вернуло некорректный JSON") from error
