"""Пользователь проекта с авторизацией по email."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Пользователь Django, у которого вход выполняется по email."""

    email = models.EmailField(unique=True, verbose_name='email')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='аватар')
    phone = models.CharField(max_length=20, blank=True, verbose_name='телефон')
    country = models.CharField(max_length=100, blank=True, verbose_name='страна')

    # Django будет искать пользователя и проверять пароль по email.
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email
