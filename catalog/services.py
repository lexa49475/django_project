from django.core.cache import cache

from .models import Product

CACHE_TTL = 60 * 15


def get_products_by_category(category_id):
    cache_key = f'category_{category_id}'
    products = cache.get(cache_key)

    if products is None:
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
    cache.delete(f'category_{category_id}')


def clear_detail_cache():
    # Ключи cache_page зависят от cookie, поэтому проще очистить весь кеш.
    cache.clear()
