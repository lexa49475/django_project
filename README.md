# Django-проект

Учебный проект интернет-магазина на Django. Домашняя работа 26.1.

## Запуск

1. Создайте базу PostgreSQL.
2. Скопируйте `.env.example` в `.env` и укажите данные подключения.
3. Установите зависимости, примените миграции и запустите сервер:

```bash
poetry install
poetry run python manage.py migrate
poetry run python manage.py runserver
```

Проект откроется на http://127.0.0.1:8000/.

## Страницы

- `/` — главная со списком товаров;
- `/products/create/` — добавление товара;
- `/products/<pk>/` — подробная информация о товаре;
- `/products/<pk>/edit/` — редактирование товара;
- `/products/<pk>/delete/` — удаление товара;
- `/blogs/` — блог;
- `/blogs/<pk>/` — статья блога;
- `/blogs/create/` — добавление статьи;
- `/contacts/` — контакты;
- `/admin/` — административная панель.

## Команды

```bash
poetry run python manage.py createsuperuser
poetry run python manage.py shell -i ipython
poetry run python manage.py load_catalog
```

`load_catalog` загружает тестовые категории и продукты из фикстур.

## Структура

- `config/` — настройки и корневые URL;
- `catalog/` — модели, формы, админка, шаблоны, фикстуры и команда;
- `blog/` — блог с CRUD-операциями;
- `static/` — Bootstrap и изображения.
