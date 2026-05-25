from django.contrib import admin
from .models import Category, Manufacturer, Product, CartItem

# Регистрация категорий и производителей (оставляем простую)
admin.site.register(Category)
admin.site.register(Manufacturer)

# Настройка продвинутого отображения товаров (Задание 5)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock', 'category', 'manufacturer')  # Колонки в таблице
    list_filter = ('category', 'manufacturer')  # Фильтры в правой панели
    search_fields = ('name', 'description')  # Строка поиска по имени и описанию

# Настройка отображения элементов корзины
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity')
    list_filter = ('user',)
