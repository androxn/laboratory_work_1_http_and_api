from clients.http import NotFoundError, ServiceError, get_json, is_finite_number


def get_rate(currency: str) -> float:
    url = f"https://api.frankfurter.dev/v2/rate/{currency}/RUB"
    try:
        data = get_json(url, service="Frankfurter", not_found_statuses=(404, 422))
    except NotFoundError as error:
        raise NotFoundError(
            f"Курс {currency} к RUB не найден. Проверьте код валюты."
        ) from error

    if data.get("base") != currency or data.get("quote") != "RUB":
        raise ServiceError("Frankfurter вернул ответ без запрошенной валютной пары.")

    rate = data.get("rate")
    if not is_finite_number(rate) or rate <= 0:
        raise ServiceError("Frankfurter вернул некорректный курс.")
    return float(rate)
