"""Формы каталога и проверка данных продукта."""

from django import forms
from django.core.exceptions import ValidationError

from .models import Product

# Слова, которые нельзя использовать в названии и описании.
FORBIDDEN_WORDS = (
    'казино',
    'криптовалюта',
    'крипта',
    'биржа',
    'дешево',
    'бесплатно',
    'обман',
    'полиция',
    'радар',
)


class ProductForm(forms.ModelForm):
    """Форма создания и редактирования продукта."""

    class Meta:
        model = Product
        fields = [
            'name',
            'description',
            'image',
            'category',
            'price',
            'is_published',
        ]

    def __init__(self, *args, user=None, **kwargs):
        """Настраивает виджеты и ограничивает снятие с публикации."""
        super().__init__(*args, **kwargs)

        self.fields['name'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите название продукта',
        })
        self.fields['description'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите описание продукта',
            'rows': 4,
        })
        self.fields['image'].widget.attrs.update({
            'class': 'form-control',
        })
        self.fields['category'].widget.attrs.update({
            'class': 'form-select',
        })
        self.fields['price'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите цену',
            'step': '0.01',
        })
        self.fields['is_published'].widget.attrs.update({
            'class': 'form-check-input',
        })

        if (
            user
            and self.instance.pk
            and self.instance.is_published
            and not user.has_perm('catalog.can_unpublish_product')
        ):
            self.fields['is_published'].disabled = True

    def clean_price(self):
        """Не разрешает отрицательную цену."""
        price = self.cleaned_data.get('price')

        if price is not None and price < 0:
            raise ValidationError('Цена не может быть отрицательной.')

        return price

    def clean(self):
        """Проверяет название и описание на запрещённые слова."""
        cleaned_data = super().clean()

        for field_name in ('name', 'description'):
            value = (cleaned_data.get(field_name) or '').lower()

            for word in FORBIDDEN_WORDS:
                if word in value:
                    self.add_error(
                        field_name,
                        f'Слово «{word}» запрещено использовать.',
                    )

        return cleaned_data
