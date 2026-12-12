"""Сервисный слой для работы с кешем каталога."""

from django.core.cache import cache

from .models import Product

CACHE_TTL = 60 * 15  # 15 минут


def get_products_by_category(category_id):
    """Возвращает опубликованные продукты категории."""
    cache_key = f'category_{category_id}'
    products = cache.get(cache_key)

    # None значит, что кеша ещё нет; пустой список — уже готовый результат.
    if products is None:
        # Кешируем list, а не QuerySet, чтобы не выполнять запрос повторно.
        products = list(
            Product.objects.filter(
                category_id=category_id,
                is_published=True,
            )
            .select_related('category')
        )
        cache.set(cache_key, products, CACHE_TTL)

    return products


def clear_category_cache(category_id):
    """Удаляет кеш списка продуктов категории."""
    cache.delete(f'category_{category_id}')


def clear_detail_cache():
    """Сбрасывает кеш детальных страниц после изменения товара."""
    # Ключи cache_page зависят от cookie, поэтому проще очистить весь кеш.
    cache.clear()
