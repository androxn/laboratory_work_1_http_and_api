# Сводка по городу

Программа показывает погоду в городе и курс валюты к рублю. Погода берётся из Open-Meteo, курс — из Frankfurter.

## Установка и запуск

Команды запускаются из папки с `main.py`.

```bash
python -m pip install -r requirements.txt
python main.py --city Moscow
python main.py --city Moscow --currency EUR
python main.py --city "Moscow, Russia" --json
```

По умолчанию берётся USD. Страну можно дописать после запятой, если у городов совпадают названия.
`--json` выводит словарь как JSON. `warm_clothes` срабатывает ниже 0 °C, `expensive` — выше 100 ₽ за единицу валюты.

## Коды выхода

| Код | Значение |
|---|---|
| 0 | Сводка получена |
| 2 | Ошибка аргументов |
| 3 | Город или валютная пара не найдены |
| 4 | Ошибка внешнего сервиса или некорректный ответ |

## Проверка правил

```bash
python -m unittest discover -s tests
```

Документация API доступна на сайтах [Open-Meteo](https://open-meteo.com/en/docs) и [Frankfurter](https://frankfurter.dev/).
