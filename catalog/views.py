"""Представления каталога: главная, продукты, категории и контакты."""

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_cookie
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import ProductForm
from .models import Category, Product
from .services import (
    clear_category_cache,
    clear_detail_cache,
    get_products_by_category,
)


class HomeView(ListView):
    """Главная страница со списком доступных продуктов."""

    model = Product
    template_name = 'catalog/home.html'
    context_object_name = 'products'

    def get_queryset(self):
        # Владелец видит свои черновики, остальные — только опубликованное.
        if self.request.user.is_authenticated:
            return Product.objects.filter(
                Q(is_published=True) | Q(owner=self.request.user)
            )

        return Product.objects.filter(is_published=True)


@method_decorator(cache_page(60 * 15), name='dispatch')
# Vary по cookie не даёт показывать чужие кнопки и данные владельца.
@method_decorator(vary_on_cookie, name='dispatch')
class ProductDetailView(LoginRequiredMixin, DetailView):
    """Детальная страница продукта, кешируется отдельно для каждого пользователя."""

    model = Product
    template_name = 'catalog/product_detail.html'
    context_object_name = 'product'


class CategoryProductsView(DetailView):
    """Список опубликованных продуктов выбранной категории."""

    model = Category
    template_name = 'catalog/category_products.html'
    context_object_name = 'category'

    def get_context_data(self, **kwargs):
        # Список берём через сервис, чтобы работал низкоуровневый кеш.
        context = super().get_context_data(**kwargs)
        context['products'] = get_products_by_category(self.object.pk)
        return context


class ProductCreateView(LoginRequiredMixin, CreateView):
    """Создание продукта от имени текущего пользователя."""

    model = Product
    form_class = ProductForm
    template_name = 'catalog/product_form.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        # Владельца не показываем в форме, а назначаем на сервере.
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        # После изменения продукта сбрасываем связанные кеши.
        clear_category_cache(form.instance.category_id)
        clear_detail_cache()
        return response


class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование продукта владельцем или модератором."""

    model = Product
    form_class = ProductForm
    template_name = 'catalog/product_form.html'
    success_url = reverse_lazy('home')
    raise_exception = True

    def test_func(self):
        # Редактировать может владелец или пользователь с правом модератора.
        product = self.get_object()
        return (
            product.owner == self.request.user
            or self.request.user.has_perm('catalog.delete_product')
        )

    def get_form_kwargs(self):
        # Запоминаем старую категорию до валидации формы.
        self.old_category_id = self.object.category_id
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        """Сохраняет изменения и не даёт снимать товар с публикации без права."""
        old_category_id = self.old_category_id
        was_published = form.initial.get('is_published', False)
        will_be_published = form.cleaned_data.get('is_published', False)

        if (
            was_published
            and not will_be_published
            and not self.request.user.has_perm('catalog.can_unpublish_product')
        ):
            form.add_error(
                'is_published',
                'У вас нет прав снимать продукт с публикации.',
            )
            return self.form_invalid(form)

        response = super().form_valid(form)
        # Товар мог перейти в другую категорию — чистим обе.
        clear_category_cache(old_category_id)
        clear_category_cache(form.instance.category_id)
        clear_detail_cache()
        return response


class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Удаление продукта владельцем или модератором."""

    model = Product
    template_name = 'catalog/product_confirm_delete.html'
    success_url = reverse_lazy('home')
    raise_exception = True

    def test_func(self):
        # Удалять может владелец или пользователь с правом модератора.
        product = self.get_object()
        return (
            product.owner == self.request.user
            or self.request.user.has_perm('catalog.delete_product')
        )

    def form_valid(self, form):
        """Запоминает категорию и очищает связанные кеши после удаления."""
        category_id = self.object.category_id
        response = super().form_valid(form)
        # Удалённый продукт больше не должен оставаться в кеше.
        clear_category_cache(category_id)
        clear_detail_cache()
        return response


class ContactsView(TemplateView):
    """Страница контактов с формой обратной связи."""

    template_name = 'catalog/contacts.html'

    def post(self, request, *args, **kwargs):
        # Форма пока не сохраняет данные: после POST просто показываем страницу.
        return self.get(request, *args, **kwargs)
