
from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Product, Order, OrderItem


# HOME PAGE AND PRODUCT SEARCH
def home(request):
    query = request.GET.get('q', '')

    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()

    return render(request, 'store/home.html', {
        'products': products,
        'query': query
    })


# USER SIGNUP
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not username or not email or not password:
            messages.error(request, 'All fields are required!')
            return redirect('signup')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return redirect('signup')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            'Account created successfully! Please login.'
        )
        return redirect('login')

    return render(request, 'store/signup.html')


# CUSTOMER PROFILE AND PROFILE UPDATE
@login_required
def profile(request):
    if request.method == 'POST':
        user = request.user

        new_username = request.POST.get('username', '').strip()
        new_email = request.POST.get('email', '').strip()

        if not new_username or not new_email:
            messages.error(
                request,
                'Username and email are required!'
            )
            return redirect('profile')

        if User.objects.filter(
            username=new_username
        ).exclude(id=user.id).exists():
            messages.error(request, 'Username already taken!')
            return redirect('profile')

        if User.objects.filter(
            email=new_email
        ).exclude(id=user.id).exists():
            messages.error(request, 'Email already registered!')
            return redirect('profile')

        user.username = new_username
        user.email = new_email
        user.first_name = request.POST.get(
            'first_name', ''
        ).strip()
        user.last_name = request.POST.get(
            'last_name', ''
        ).strip()

        user.save()

        messages.success(
            request,
            'Profile updated successfully!'
        )
        return redirect('profile')

    return render(request, 'store/profile.html', {
        'user_profile': request.user
    })


# PRODUCT DETAILS
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return render(request, 'store/product_detail.html', {
        'product': product
    })


# ADD PRODUCT TO CART
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})
    product_id = str(product_id)

    cart[product_id] = cart.get(product_id, 0) + 1

    request.session['cart'] = cart

    return redirect('cart')


# VIEW CART
def cart(request):
    cart_data = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=product_id)

        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# UPDATE CART QUANTITY
def update_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        product_id = str(product_id)

        if product_id in cart:
            quantity = int(request.POST.get('quantity', 1))

            if quantity > 0:
                cart[product_id] = quantity
            else:
                del cart[product_id]

        request.session['cart'] = cart

    return redirect('cart')


# REMOVE PRODUCT FROM CART
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]

    request.session['cart'] = cart

    return redirect('cart')


# CHECKOUT AND ORDER PLACEMENT
def checkout(request):
    cart_data = request.session.get('cart', {})

    if not cart_data:
        return redirect('cart')

    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=product_id)

        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    if request.method == 'POST':
        try:
            with transaction.atomic():

                locked_items = []

                for product_id, quantity in cart_data.items():
                    product = Product.objects.select_for_update().get(
                        id=product_id
                    )

                    if quantity > product.stock:
                        raise ValueError(
                            f"Only {product.stock} units of "
                            f"{product.name} are available."
                        )

                    locked_items.append((product, quantity))

                # CREATE ORDER AND LINK TO LOGGED-IN USER
                order = Order.objects.create(
                    user=(
                        request.user
                        if request.user.is_authenticated
                        else None
                    ),
                    customer_name=request.POST.get('customer_name'),
                    email=request.POST.get('email'),
                    phone=request.POST.get('phone'),
                    address=request.POST.get('address')
                )

                for product, quantity in locked_items:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity
                    )

                    product.stock -= quantity
                    product.save(update_fields=['stock'])

            request.session['cart'] = {}

            return render(request, 'store/order_success.html', {
                'order': order
            })

        except ValueError as error:
            return render(request, 'store/checkout.html', {
                'cart_items': cart_items,
                'total': total,
                'error': str(error)
            })

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })


# MY ORDERS / ORDER HISTORY
@login_required
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'store/my_orders.html', {
        'orders': orders
    })
