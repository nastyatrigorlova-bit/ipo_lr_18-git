from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Product, CartItem, Category, Manufacturer

# 1. Список товаров с поиском и фильтрацией
def product_list(request):
    products = Product.objects.all()
    
    # Получаем параметры фильтрации из GET-запроса
    category_id = request.GET.get('category')
    manufacturer_id = request.GET.get('manufacturer')
    query = request.GET.get('q')
    
    # Фильтрация по категориям и производителям через ORM
    if category_id:
        products = products.filter(category_id=category_id)
    if manufacturer_id:
        products = products.filter(manufacturer_id=manufacturer_id)
        
    # Поиск по названию или описанию с помощью Q-объектов
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
        
    # Передаем категории и производителей для отображения в выпадающих списках фильтра
    categories = Category.objects.all()
    manufacturers = Manufacturer.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
        'manufacturers': manufacturers
    }
    return render(request, 'shop/product_list.html', context)


# 2. Детальная информация о товаре
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'shop/product_detail.html', {'product': product})


# 6. Просмотр корзины
@login_required  # Доступ только авторизованны
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    # Считаем общую стоимость корзины на основе поля price вашей модели Product
    total_price = sum(item.quantity * item.product.price for item in cart_items)
    
    return render(request, 'shop/cart.html', {'cart_items': cart_items, 'total_price': total_price})


# 3. Добавление товара в корзину
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    
    if not created:
        # Проверяем по вашему полю 'stock'
        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()
    else:
        cart_item.quantity = 1
        cart_item.save()
        
    return redirect('plants:cart_view')



# 4. Обновление количества товара в корзине
@login_required
def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 1))
        # Валидация: количество не должно превышать остаток на складе (поле stock)
        if qty <= cart_item.product.stock and qty > 0:
            cart_item.quantity = qty
            cart_item.save()
    return redirect('plants:cart_view')


# 5. Удаление товара из корзины
@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    cart_item.delete()
    return redirect('plants:cart_view')
