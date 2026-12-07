# Django-проект

Учебный проект интернет-магазина на Django. Домашняя работа 22.

## Стек

- Python 3.12–3.14
- Django 6.1
- Bootstrap 5.3
- Poetry

## Запуск

```bash
poetry install
poetry run python manage.py runserver
```

Проект откроется на http://127.0.0.1:8000/.

## Страницы

- `/` — главная;
- `/contacts/` — контакты.

## Структура

- `config/` — настройки и корневые URL;
- `catalog/` — приложение с контроллерами, маршрутами и шаблонами;
- `static/` — Bootstrap.

База данных в этой работе не используется.
