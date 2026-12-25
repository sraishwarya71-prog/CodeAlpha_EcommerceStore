
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from .models import Product, Order, OrderItem


# Home page with product search
def home(request):
    search_query = request.GET.get('search', '')

    if search_query:
        products = Product.objects.filter(
            name__icontains=search_query
        )
    else:
        products = Product.objects.all()

    return render(request, 'store/home.html', {
        'products': products,
        'search_query': search_query
    })


# Add product to cart
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})
    product_id = str(product.id)

    current_quantity = cart.get(product_id, 0)

    if current_quantity < product.stock:
        cart[product_id] = current_quantity + 1
        request.session['cart'] = cart

    return redirect('home')


# Remove product from cart
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]

    request.session['cart'] = cart

    return redirect('view_cart')


# Display shopping cart
def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

        total += subtotal

    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# Update product quantity
def update_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        product_id = str(product_id)

        product = get_object_or_404(Product, id=product_id)

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            quantity = 1

        if quantity <= 0:
            cart.pop(product_id, None)
        elif quantity <= product.stock:
            cart[product_id] = quantity

        request.session['cart'] = cart

    return redirect('view_cart')


# Checkout and place order
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('view_cart')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        address = request.POST.get('address')

        payment_method = request.POST.get(
            'payment_method',
            'Cash on Delivery'
        )

        valid_methods = [
            'Cash on Delivery',
            'UPI',
            'Card'
        ]

        if payment_method not in valid_methods:
            payment_method = 'Cash on Delivery'

        if not customer_name or not address:
            return render(request, 'store/checkout.html', {
                'error': 'Please enter your name and address.'
            })

        with transaction.atomic():
            total = 0
            products = []

            for product_id, quantity in cart.items():
                product = get_object_or_404(
                    Product.objects.select_for_update(),
                    id=product_id
                )

                if quantity > product.stock:
                    return render(request, 'store/checkout.html', {
                        'error': f'Not enough stock for {product.name}.'
                    })

                total += product.price * quantity
                products.append((product, quantity))

            order = Order.objects.create(
                customer_name=customer_name,
                address=address,
                total_amount=total,
                payment_method=payment_method
            )

            for product, quantity in products:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )

                product.stock -= quantity
                product.save()

        request.session['cart'] = {}

        return render(request, 'store/order_success.html', {
            'order': order
        })

    return render(request, 'store/checkout.html')


# Customer order details
def order_details(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    order_items = OrderItem.objects.filter(
        order=order
    ).select_related('product')

    return render(request, 'store/order_details.html', {
        'order': order,
        'order_items': order_items
    })


# Customer registration
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'store/register.html', {
        'form': form
    })


# Customer login
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'store/login.html', {
        'form': form
    })


# Customer logout
def user_logout(request):
    logout(request)
    return redirect('home')
