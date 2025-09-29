from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .models import Product, Order, OrderItem
from .forms import LoginForm, RegisterForm, CheckoutForm, CartAddForm
from django.contrib import messages

# Вспомогательная функция для получения корзины из сессии
def get_cart(request):
    cart = request.session.get('cart', {})
    return cart

def update_cart_session(request, cart):
    request.session['cart'] = cart
    request.session.modified = True

def get_cart_details(request):
    cart = get_cart(request)
    cart_items = []
    cart_total = 0
    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            item_total = product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total_price': item_total
            })
            cart_total += item_total
        except Product.DoesNotExist:
            pass # Обработка случая, если товар удален
    return cart_items, cart_total

def get_cart_item_count(request):
    cart = get_cart(request)
    return sum(cart.values())

def index(request):
    products = Product.objects.all().order_by('name')
    cart_item_count = get_cart_item_count(request)
    return render(request, 'bakery/index.html', {'products': products, 'cart_item_count': cart_item_count})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_form = CartAddForm()
    cart_item_count = get_cart_item_count(request)
    return render(request, 'bakery/product_detail.html', {
        'product': product,
        'cart_form': cart_form,
        'cart_item_count': cart_item_count
    })

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    form = CartAddForm(request.POST)

    if form.is_valid():
        quantity = form.cleaned_data['quantity']
        if str(product_id) in cart:
            cart[str(product_id)] += quantity
        else:
            cart[str(product_id)] = quantity
        update_cart_session(request, cart)
        messages.success(request, f'"{product.name}" добавлен в корзину.')
    else:
        messages.error(request, "Некорректное количество.")

    return redirect('index') # Или редирект на страницу товара

@login_required
def cart_view(request):
    cart_items, cart_total = get_cart_details(request)
    cart_item_count = get_cart_item_count(request)
    return render(request, 'bakery/cart.html', {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'cart_item_count': cart_item_count
    })

@login_required
def update_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    form = CartAddForm(request.POST)

    if form.is_valid():
        quantity = form.cleaned_data['quantity']
        if quantity > 0:
            cart[str(product_id)] = quantity
        else:
            if str(product_id) in cart:
                del cart[str(product_id)]
        update_cart_session(request, cart)
    return redirect('cart')

@login_required
def remove_from_cart(request, product_id):
    cart = get_cart(request)
    if str(product_id) in cart:
        del cart[str(product_id)]
        update_cart_session(request, cart)
    return redirect('cart')

@login_required
def checkout_view(request):
    cart_items, cart_total = get_cart_details(request)
    cart_item_count = get_cart_item_count(request)

    if request.method == 'POST':
        checkout_form = CheckoutForm(request.POST)
        if checkout_form.is_valid():
            order = Order.objects.create(
                user=request.user,
                total_amount=cart_total
            )
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    quantity=item['quantity'],
                    price=item['product'].price # Сохраняем цену на момент заказа
                )
            order.calculate_total() # Пересчитываем на всякий случай
            request.session['cart'] = {} # Очищаем корзину
            request.session.modified = True
            messages.success(request, "Ваш заказ успешно оформлен!")
            return redirect('index') # Перенаправить на страницу успеха или главную
    else:
        checkout_form = CheckoutForm(initial={'user': request.user})

    return render(request, 'bakery/checkout.html', {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'checkout_form': checkout_form,
        'cart_item_count': cart_item_count
    })

# Аутентификация
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                messages.success(request, f"Добро пожаловать, {user.username}!")
                return redirect('index')
            else:
                messages.error(request, "Неправильное имя пользователя или пароль.")
    else:
        form = LoginForm()
    cart_item_count = get_cart_item_count(request)
    return render(request, 'bakery/login.html', {'login_form': form, 'cart_item_count': cart_item_count})

def logout_view(request):
    logout(request)
    messages.info(request, "Вы вышли из системы.")
    return redirect('index')

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Автоматический вход после регистрации
            messages.success(request, "Регистрация прошла успешно!")
            return redirect('index')
    else:
        form = RegisterForm()
    cart_item_count = get_cart_item_count(request)
    return render(request, 'bakery/register.html', {'register_form': form, 'cart_item_count': cart_item_count})


def index(request):
    products = Product.objects.all().order_by('name')
    cart_item_count = get_cart_item_count(request) # Предполагаем, что эта функция существует
    return render(request, 'bakery/index.html', {
        'products': products,
        'cart_item_count': cart_item_count
    })