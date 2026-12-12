"""Настройка пользовательской модели в админке."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Добавляет поля профиля к стандартной форме пользователя."""

    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительные данные', {'fields': ('avatar', 'phone', 'country')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительные данные', {'fields': ('avatar', 'phone', 'country')}),
    )
