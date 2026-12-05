# Сводка по городу

Утилита получает текущую погоду из Open-Meteo и курс выбранной валюты к рублю из Frankfurter. По умолчанию используется USD.

## Установка и запуск

Нужны Python 3.10 или новее и доступ к интернету. Выполняйте команды из папки с `main.py`.

```bash
python -m pip install -r requirements.txt
python main.py --city Moscow
python main.py --city Moscow --currency EUR
python main.py --city "Moscow, Russia" --json
```

Флаг `--json` выводит сводку в формате JSON. При поиске города используется первый результат Open-Meteo. Если у нескольких городов одно название, можно указать страну после запятой.

В сводке `warm_clothes` равно `true` при температуре ниже 0 °C, а `expensive` равно `true` при курсе выше 100 рублей за единицу валюты.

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
