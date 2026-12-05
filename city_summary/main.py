import argparse
import json
import re
import sys

from clients.http import NotFoundError, ServiceError
from processing.service import build_city_summary


def print_summary(summary: dict) -> None:
    weather = summary["weather"]
    rates = summary["rates"]
    warm_clothes = "да" if weather["warm_clothes"] else "нет"
    expensive = "да" if rates["expensive"] else "нет"

    print(f"Город: {summary['city']}")
    print(f"Погода: {weather['temp_c']}°C, {weather['description']}")
    print(f"Тёплая одежда: {warm_clothes}")
    print(f"{rates['currency']}→RUB: {rates['rate_to_rub']}")
    print(f"Дорогой курс: {expensive}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Сводка по городу")
    parser.add_argument("--city", required=True, help="Название города")
    parser.add_argument("--currency", default="USD", help="Код валюты, например EUR")
    parser.add_argument("--json", action="store_true", help="Вывести сводку в JSON")
    args = parser.parse_args()

    city = args.city.strip()
    currency = args.currency.strip()
    if not city:
        parser.error("--city должен содержать название города")
    if not re.fullmatch(r"[A-Za-z]{3}", currency):
        parser.error("--currency должен содержать три латинские буквы")

    try:
        summary = build_city_summary(city, currency.upper())
    except NotFoundError as error:
        print(error, file=sys.stderr)
        return 3
    except ServiceError as error:
        print(error, file=sys.stderr)
        return 4

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print_summary(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
