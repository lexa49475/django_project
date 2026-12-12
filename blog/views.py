"""Представления для чтения и редактирования блога."""

from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .models import BlogPost


class BlogPostListView(ListView):
    """Показывает только опубликованные статьи."""

    model = BlogPost
    template_name = 'blog/blogpost_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return super().get_queryset().filter(is_published=True)


class BlogPostDetailView(DetailView):
    """Открывает статью и увеличивает количество её просмотров."""

    model = BlogPost
    template_name = 'blog/blogpost_detail.html'
    context_object_name = 'post'

    def get_object(self, queryset=None):
        # Сохраняем только счётчик, чтобы не перезаписывать остальные поля.
        post = super().get_object(queryset)
        post.views += 1
        post.save(update_fields=['views'])
        return post


class BlogPostCreateView(CreateView):
    """Создаёт новую статью."""

    model = BlogPost
    fields = ['title', 'content', 'preview', 'is_published']
    template_name = 'blog/blogpost_form.html'
    success_url = reverse_lazy('blog_list')


class BlogPostUpdateView(UpdateView):
    """Редактирует статью и возвращает на её страницу."""

    model = BlogPost
    fields = ['title', 'content', 'preview', 'is_published']
    template_name = 'blog/blogpost_form.html'

    def get_success_url(self):
        return reverse('blog_detail', kwargs={'pk': self.object.pk})


class BlogPostDeleteView(DeleteView):
    """Удаляет статью после подтверждения."""

    model = BlogPost
    template_name = 'blog/blogpost_confirm_delete.html'
    success_url = reverse_lazy('blog_list')
