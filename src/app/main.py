from os import getenv
from uuid import uuid4

from app.client import JsonObject, SampleApisCoffeeClient
from app.exceptions import CoffeeApiError, CoffeeNotFoundError


def check_fields(drink: JsonObject, expected: JsonObject) -> None:
    different = [name for name, value in expected.items() if drink.get(name) != value]
    if different:
        raise CoffeeApiError(f"Сохранённые поля отличаются от запроса: {', '.join(different)}.")


def main() -> int:
    base_url = getenv("COFFEE_BASE_URL")
    client = SampleApisCoffeeClient(base_url) if base_url else SampleApisCoffeeClient()
    marker = uuid4().hex[:8]
    created_id = None
    try:
        drinks = client.list_drinks()
        print(f"GET: в каталоге {len(drinks)} напитков.")

        payload = {
            "title": f"Кофе группы {marker}",
            "description": "Чёрный кофе",
            "ingredients": ["Вода", "Кофе"],
            "image": "https://example.com/coffee.jpg",
        }
        created = client.create_drink(payload)
        created_id = created["id"]
        print(f"POST: создан напиток id={created_id}, метка {marker}.")
        check_fields(client.get_drink(created_id), {**payload, "id": created_id})
        print("GET: все поля нового напитка подтверждены.")

        replacement = {
            "title": f"Латте группы {marker}",
            "description": "Эспрессо с молоком",
            "ingredients": ["Эспрессо", "Молоко"],
            "image": "https://example.com/latte.jpg",
        }
        client.replace_drink(created_id, replacement)
        check_fields(client.get_drink(created_id), {**replacement, "id": created_id})
        print("PUT и GET: все поля напитка заменены.")

        changes = {"description": "Латте с тёплым молоком"}
        client.update_drink(created_id, changes)
        expected = {**replacement, **changes, "id": created_id}
        check_fields(client.get_drink(created_id), expected)
        print("PATCH и GET: изменено описание, остальные поля сохранились.")

        client.delete_drink(created_id)
        try:
            client.get_drink(created_id)
        except CoffeeNotFoundError:
            print("DELETE и GET: получен ожидаемый HTTP 404.")
            created_id = None
        else:
            raise CoffeeApiError("После DELETE напиток по-прежнему доступен.")
    except (CoffeeApiError, ValueError) as error:
        print(f"Ошибка: {error}. Метка группы: {marker}")
        return 1
    finally:
        if created_id is not None:
            try:
                drink = client.get_drink(created_id)
                title = drink.get("title")
                if isinstance(title, str) and marker in title:
                    client.delete_drink(created_id)
                else:
                    print(f"У записи id={created_id} уже другая метка. Удаление пропущено.")
            except CoffeeNotFoundError:
                pass
            except CoffeeApiError as error:
                print(f"Не удалось удалить id={created_id}: {error}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
