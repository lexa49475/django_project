"""Настройка каталога в админке."""

from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Краткий список категорий."""

    list_display = ('id', 'name')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Список продуктов с фильтрами и поиском."""

    list_display = ('id', 'name', 'price', 'category', 'owner', 'is_published')
    list_filter = ('category', 'is_published')
    search_fields = ('name', 'description')
