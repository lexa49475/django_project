"""Команда загрузки демонстрационных данных каталога."""

from django.core.management import call_command
from django.core.management.base import BaseCommand

from catalog.models import Category, Product


class Command(BaseCommand):
    """Очищает каталог и загружает категории и продукты из фикстур."""

    help = 'Загружает тестовые категории и продукты из фикстур'

    def handle(self, *args, **options):
        # Сначала удаляем продукты: они ссылаются на категории.
        Product.objects.all().delete()
        Category.objects.all().delete()

        call_command('loaddata', 'categories.json')
        call_command('loaddata', 'products.json')

        self.stdout.write(self.style.SUCCESS('Тестовые данные загружены'))
