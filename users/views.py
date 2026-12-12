"""Представления приложения пользователей."""

from django.conf import settings
from django.contrib.auth import login
from django.core.mail import send_mail
from django.urls import reverse_lazy
from django.views.generic import FormView

from .forms import CustomUserCreationForm


class RegisterView(FormView):
    """Создаёт пользователя, авторизует его и отправляет приветствие."""

    template_name = 'users/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        """Сохраняет пользователя и отправляет письмо после валидации."""
        user = form.save()
        login(self.request, user)
        send_mail(
            'Добро пожаловать!',
            'Спасибо за регистрацию на нашем сайте.',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
        )
        return super().form_valid(form)
