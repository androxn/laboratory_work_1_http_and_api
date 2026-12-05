"""Клиент каталога горячего кофе SampleAPIs.

Создание выполняет POST https://api.sampleapis.com/coffee/hot.
Запрос передаёт Content-Type application/json и Accept application/json.
Клиент отправляет объект с обязательными полями title (название, строка),
description (описание, строка), ingredients (массив строк) и image (URL
изображения, строка). Для выдачи идентификатора сервером id опускается.

Мок подтверждает HTTP 201 с созданным объектом и целым id. Запрос без
обязательного ключа получает 400. Наличие ключей проверяет сервер, а
указанные типы описывают используемую форму данных. Клиент проверяет
статус, Content-Type и форму ответа, а для POST ещё и целочисленный id.
Также принимается HTTP 200 с тем же объектом.
"""

import requests

from app.exceptions import CoffeeApiError, CoffeeNotFoundError

JsonObject = dict[str, object]


class SampleApisCoffeeClient:
    def __init__(
        self,
        base_url: str = "https://api.sampleapis.com/coffee/hot",
        timeout: float = 10.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def list_drinks(self) -> list[JsonObject]:
        data = self._read_json(self._request("GET"))
        if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
            raise CoffeeApiError("Список напитков должен быть массивом объектов.")
        return data

    def get_drink(self, drink_id: int) -> JsonObject:
        return self._request_object("GET", f"/{drink_id}")

    def create_drink(self, payload: JsonObject) -> JsonObject:
        created = self._request_object("POST", payload=payload)
        if type(created.get("id")) is not int:
            raise CoffeeApiError("Ответ POST должен содержать целочисленный id.")
        return created

    def replace_drink(
        self,
        drink_id: int,
        payload: JsonObject,
    ) -> JsonObject:
        return self._request_object("PUT", f"/{drink_id}", payload)

    def update_drink(
        self,
        drink_id: int,
        changes: JsonObject,
    ) -> JsonObject:
        return self._request_object("PATCH", f"/{drink_id}", changes)

    def delete_drink(self, drink_id: int) -> None:
        response = self._request("DELETE", f"/{drink_id}")
        if response.content:
            self._read_json(response)

    def _request_object(
        self, method: str, path: str = "", payload: JsonObject | None = None
    ) -> JsonObject:
        data = self._read_json(self._request(method, path, payload))
        if not isinstance(data, dict):
            raise CoffeeApiError(f"{method} должен вернуть JSON-объект.")
        return data

    @staticmethod
    def _read_json(response: requests.Response) -> object:
        content_type = response.headers.get("Content-Type", "").partition(";")[0]
        content_type = content_type.strip().lower()
        if content_type != "application/json" and not content_type.endswith("+json"):
            raise CoffeeApiError(f"Ожидался JSON, получен Content-Type {content_type!r}.")
        if not response.content:
            raise CoffeeApiError("Сервер вернул пустое тело вместо JSON.")
        try:
            return response.json()
        except ValueError as error:
            raise CoffeeApiError("Сервер вернул некорректный JSON.") from error

    def _request(
        self,
        method: str,
        path: str = "",
        payload: JsonObject | None = None,
    ) -> requests.Response:
        url = f"{self._base_url}{path}"
        try:
            response = requests.request(
                method,
                url,
                json=payload,
                headers={"Accept": "application/json"},
                timeout=self._timeout,
                allow_redirects=False,
            )
        except requests.Timeout as error:
            message = f"Истёк таймаут запроса {method} {url}."
            if method == "POST":
                message += " Запись могла быть создана. Проверьте её по метке."
            raise CoffeeApiError(message) from error
        except requests.RequestException as error:
            raise CoffeeApiError(f"Не удалось выполнить {method} {url}.") from error

        if response.status_code == 404:
            raise CoffeeNotFoundError(f"{method} {url} вернул HTTP 404.")
        if not 200 <= response.status_code < 300:
            raise CoffeeApiError(f"{method} {url} вернул HTTP {response.status_code}.")
        return response
