"""Тесты сервисов кеширования и инвалидации кеша каталога."""

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Category, Product
from .services import (
    CACHE_TTL,
    clear_category_cache,
    clear_detail_cache,
    get_products_by_category,
)

LOCMEM_CACHE = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}


@override_settings(CACHES=LOCMEM_CACHE)
class ProductServiceTests(TestCase):
    """Тесты сервиса кеширования продуктов."""

    def setUp(self):
        cache.clear()
        self.user = get_user_model().objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123',
        )
        self.category = Category.objects.create(
            name='Категория',
            description='Описание категории',
        )
        self.published = Product.objects.create(
            name='Опубликованный',
            description='Описание',
            category=self.category,
            price='100.00',
            is_published=True,
            owner=self.user,
        )
        self.draft = Product.objects.create(
            name='Черновик',
            description='Описание',
            category=self.category,
            price='200.00',
            is_published=False,
            owner=self.user,
        )

    def tearDown(self):
        cache.clear()

    def test_returns_only_published_products(self):
        products = get_products_by_category(self.category.pk)

        self.assertEqual(products, [self.published])
        self.assertNotIn(self.draft, products)

    def test_caches_list_instead_of_queryset(self):
        get_products_by_category(self.category.pk)
        cached_products = cache.get(f'category_{self.category.pk}')

        self.assertIsInstance(cached_products, list)
        self.assertEqual(len(cached_products), 1)

    def test_second_call_does_not_query_database(self):
        get_products_by_category(self.category.pk)

        with self.assertNumQueries(0):
            get_products_by_category(self.category.pk)

    def test_empty_category_is_cached(self):
        empty_category = Category.objects.create(
            name='Пустая категория',
            description='Описание',
        )

        products = get_products_by_category(empty_category.pk)

        self.assertEqual(products, [])
        self.assertEqual(
            cache.get(f'category_{empty_category.pk}'),
            [],
        )

    def test_category_cache_is_set_with_ttl(self):
        with patch('catalog.services.cache.set') as cache_set:
            get_products_by_category(self.category.pk)

        cache_set.assert_called_once()
        key, products, timeout = cache_set.call_args.args

        self.assertEqual(key, f'category_{self.category.pk}')
        self.assertIsInstance(products, list)
        self.assertEqual(timeout, CACHE_TTL)

    def test_clear_category_cache_deletes_key(self):
        cache.set(f'category_{self.category.pk}', ['old'], CACHE_TTL)

        clear_category_cache(self.category.pk)

        self.assertIsNone(cache.get(f'category_{self.category.pk}'))

    def test_clear_detail_cache_deletes_cached_page(self):
        cache.set('product_detail_test', 'old html', CACHE_TTL)

        clear_detail_cache()

        self.assertIsNone(cache.get('product_detail_test'))


@override_settings(CACHES=LOCMEM_CACHE)
class ProductCacheInvalidationTests(TestCase):
    """Тесты сброса кеша при изменении продуктов."""

    def setUp(self):
        cache.clear()
        self.user = get_user_model().objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123',
        )
        self.category = Category.objects.create(
            name='Категория',
            description='Описание категории',
        )
        self.other_category = Category.objects.create(
            name='Другая категория',
            description='Описание другой категории',
        )
        self.product = Product.objects.create(
            name='Старый продукт',
            description='Описание',
            category=self.category,
            price='100.00',
            is_published=False,
            owner=self.user,
        )
        self.client.force_login(self.user)

    def tearDown(self):
        cache.clear()

    def test_create_clears_category_cache(self):
        cache.set(f'category_{self.category.pk}', ['old'], CACHE_TTL)

        response = self.client.post(
            reverse('product_create'),
            {
                'name': 'Новый продукт',
                'description': 'Описание',
                'category': self.category.pk,
                'price': '150.00',
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertIsNone(cache.get(f'category_{self.category.pk}'))

    def test_update_clears_old_and_new_category_caches(self):
        cache.set(f'category_{self.category.pk}', ['old'], CACHE_TTL)
        cache.set(f'category_{self.other_category.pk}', ['old'], CACHE_TTL)

        response = self.client.post(
            reverse('product_edit', args=[self.product.pk]),
            {
                'name': 'Изменённый продукт',
                'description': 'Описание',
                'category': self.other_category.pk,
                'price': '150.00',
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertIsNone(cache.get(f'category_{self.category.pk}'))
        self.assertIsNone(cache.get(f'category_{self.other_category.pk}'))

    def test_delete_clears_category_cache(self):
        cache.set(f'category_{self.category.pk}', ['old'], CACHE_TTL)

        response = self.client.post(
            reverse('product_delete', args=[self.product.pk]),
        )

        self.assertEqual(response.status_code, 302)
        self.assertIsNone(cache.get(f'category_{self.category.pk}'))

    def test_detail_page_cache_is_cleared_after_update(self):
        detail_url = reverse('product_detail', args=[self.product.pk])
        self.client.get(detail_url)

        response = self.client.post(
            reverse('product_edit', args=[self.product.pk]),
            {
                'name': 'Новое название',
                'description': 'Описание',
                'category': self.category.pk,
                'price': '150.00',
            },
        )

        self.assertEqual(response.status_code, 302)
        response = self.client.get(detail_url)
        self.assertContains(response, 'Новое название')
        self.assertNotContains(response, 'Старый продукт')
