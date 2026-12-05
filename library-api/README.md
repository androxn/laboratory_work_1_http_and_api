# Контракт сервиса «Библиотека»

В [openapi.yaml](openapi.yaml) описаны книги, читатели и выдачи по OpenAPI 3.1.
Файл можно открыть в Swagger Editor или проверить локально.

```bash
python -m pip install openapi-spec-validator
openapi-spec-validator openapi.yaml
```

Для просмотра просроченных выдач используйте `GET /v1/loans?status=overdue`.
Правила оформления описаны в [STYLE.md](STYLE.md), саморевью и таблица совместимости с v2 — в [REVIEW.md](REVIEW.md).
