# Django-проект

Учебный проект интернет-магазина на Django. Домашняя работа 28.

## Запуск

1. Создайте базу PostgreSQL.
2. Скопируйте `.env.example` в `.env` и укажите данные подключения и `SECRET_KEY`.
3. Установите зависимости, примените миграции, загрузите группу модераторов и запустите сервер:

```bash
poetry install
poetry run python manage.py migrate
poetry run python manage.py loaddata moderator_group.json
poetry run python manage.py runserver
```

Проект откроется на http://127.0.0.1:8000/.

## Страницы

- `/` — главная со списком товаров;
- `/login/` — вход по email;
- `/logout/` — выход (POST);
- `/register/` — регистрация;
- `/products/create/` — добавление товара;
- `/products/<pk>/` — подробная информация о товаре;
- `/products/<pk>/edit/` — редактирование товара;
- `/products/<pk>/delete/` — удаление товара;
- `/blogs/` — блог;
- `/blogs/<pk>/` — статья блога;
- `/blogs/create/` — добавление статьи;
- `/contacts/` — контакты;
- `/admin/` — административная панель.

Главная страница доступна всем. Гость видит только опубликованные товары. Владелец дополнительно видит свои неопубликованные товары с пометкой «Не опубликован».

Просмотр товара, создание, редактирование и удаление требуют входа.

## Публикация и права

У продукта есть поля:

- `owner` — владелец, заполняется автоматически при создании;
- `is_published` — статус публикации, по умолчанию `False`.

Правила:

- владелец может редактировать и удалять свой продукт;
- модератор может редактировать и удалять любой продукт;
- снимать продукт с публикации может только пользователь с правом `catalog.can_unpublish_product`.

Для модераторов используется группа **«Модератор продуктов»**. Она загружается фикстурой:

```bash
poetry run python manage.py loaddata moderator_group.json
```

В группу входят права:

```text
catalog.can_unpublish_product
catalog.delete_product
```

Пользователя добавляют в группу через админку: **Users → нужный пользователь → Groups**.

## Почта

Для локальной проверки в `.env` можно оставить console-backend — письмо выведется в терминал.

Для отправки через Яндекс используются настройки из `.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.yandex.ru
EMAIL_PORT=465
EMAIL_USE_TLS=False
EMAIL_USE_SSL=True
EMAIL_HOST_USER=your_email@yandex.ru
EMAIL_HOST_PASSWORD=your_app_password
DEFAULT_FROM_EMAIL=your_email@yandex.ru
```

`EMAIL_HOST_PASSWORD` — пароль приложения Яндекс ID, не обычный пароль от почты.

## Команды

```bash
poetry run python manage.py createsuperuser
poetry run python manage.py shell -i ipython
poetry run python manage.py load_catalog
poetry run python manage.py loaddata moderator_group.json
```

`load_catalog` загружает тестовые категории и продукты из фикстур.

## Структура

- `config/` — настройки и корневые URL;
- `users/` — кастомная модель пользователя и авторизация;
- `catalog/` — модели, права, формы, админка, шаблоны, фикстуры и команда;
- `blog/` — блог с CRUD-операциями;
- `static/` — Bootstrap и изображения.
