from __future__ import annotations

from uuid import uuid4

import requests

from app.client import DrinkId, JsonObject, SampleApisCoffeeClient
from app.exceptions import CoffeeApiError, CoffeeNotFoundError


def check_fields(actual: JsonObject, expected: JsonObject, stage: str) -> None:
    """Проверяет, что ответ содержит все ожидаемые значения."""
    for key, expected_value in expected.items():
        if actual.get(key) != expected_value:
            raise ValueError(
                f"{stage}: поле {key!r} ожидалось {expected_value!r}, "
                f"получено {actual.get(key)!r}"
            )


def main() -> int:
    client = SampleApisCoffeeClient()
    marker = uuid4().hex[:8]
    created_id: DrinkId | None = None

    try:
        print("1. Получаем список горячих напитков...")
        drinks = client.list_drinks()
        print(f"   Получено записей: {len(drinks)}")

        new_drink: JsonObject = {
            "title": f"Workshop coffee {marker}",
            "description": "Created during the HTTP and API workshop",
            "ingredients": ["Water", "Coffee"],
            "image": "https://example.com/workshop-coffee.jpg",
        }

        print("2. Создаём тестовый напиток...")
        try:
            created = client.create_drink(new_drink)
        except CoffeeApiError as error:
            if isinstance(error.__cause__, requests.Timeout):
                print(
                    "   POST завершился тайм-аутом. Сервер мог создать запись, "
                    "но ответ не дошёл. Повторять POST нельзя."
                )
                print(
                    f"   Сохраните метку {marker!r} и проверьте запись вручную "
                    "по ней."
                )
            raise

        # Сохраняем ID сразу после получения ответа POST, чтобы finally мог
        # удалить запись даже при ошибке на любом следующем этапе.
        candidate_id = created.get("id")
        if isinstance(candidate_id, bool) or not isinstance(candidate_id, (int, str)):
            raise ValueError("В ответе POST отсутствует корректный id")
        if isinstance(candidate_id, str) and not candidate_id:
            raise ValueError("В ответе POST получен пустой id")
        created_id = candidate_id
        print(f"   Создан напиток с id={created_id}")

        print("3. Получаем созданный напиток и сверяем поля...")
        fetched = client.get_drink(created_id)
        check_fields(fetched, new_drink, "GET после POST")
        print("   Поля совпадают.")

        put_drink: JsonObject = {
            "title": f"Updated workshop coffee {marker}",
            "description": "All fields replaced using PUT",
            "ingredients": ["Espresso", "Steamed milk"],
            "image": "https://example.com/updated-workshop-coffee.jpg",
        }

        print("4. Полностью заменяем напиток через PUT...")
        client.replace_drink(created_id, put_drink)
        after_put = client.get_drink(created_id)
        check_fields(after_put, put_drink, "GET после PUT")
        print("   Все поля после PUT совпадают.")

        patch_changes: JsonObject = {
            "description": "Description changed using PATCH",
        }
        expected_after_patch = {**put_drink, **patch_changes}

        print("5. Частично обновляем описание через PATCH...")
        client.update_drink(created_id, patch_changes)
        after_patch = client.get_drink(created_id)
        check_fields(after_patch, expected_after_patch, "GET после PATCH")
        print("   Описание изменено, остальные поля сохранены.")

        print("6. Удаляем созданный напиток...")
        client.delete_drink(created_id)

        print("7. Проверяем, что удалённый напиток больше не найден...")
        try:
            client.get_drink(created_id)
        except CoffeeNotFoundError:
            print("   Получен ожидаемый HTTP 404. Удаление подтверждено.")
            created_id = None
        else:
            raise ValueError("После DELETE запись всё ещё доступна через GET")

        print(f"Готово. Все этапы CRUD пройдены. Метка группы: {marker}")
        return 0

    except (CoffeeApiError, ValueError) as error:
        print(f"Ошибка: {error}. Метка группы: {marker}")
        return 1
    finally:
        if created_id is not None:
            try:
                print(f"Очистка: пробуем удалить оставшуюся запись id={created_id}...")
                client.delete_drink(created_id)
            except CoffeeNotFoundError:
                pass
            except CoffeeApiError as error:
                print(f"Не удалось удалить id={created_id}: {error}")


if __name__ == "__main__":
    raise SystemExit(main())
