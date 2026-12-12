"""Настройка блога в админке."""

from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    """Список статей с фильтром по публикации."""

    list_display = ('id', 'title', 'is_published', 'views', 'created_at')
    list_filter = ('is_published',)
    search_fields = ('title', 'content')
