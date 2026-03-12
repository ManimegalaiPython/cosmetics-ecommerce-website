# ----------------------
# IMPORTS
# ----------------------
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.conf import settings

import razorpay
import json
from decimal import Decimal

from .models import (
    Ingredient, Product, Category, Testimonial,
    Offer, NewsletterSubscriber, HeroBanner,
    Cart, CartItem, Wishlist, Order, OrderItem
)

from .forms import LoginForm, SignupForm, PasswordResetRequestForm


# ----------------------
# AUTHENTICATION
# ----------------------

def login_view(request):
    form = LoginForm(request, data=request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('store:home')

    return render(request, 'store/login.html', {
        'login_form': form,
        'active_tab': 'login'
    })


def signup_view(request):
    form = SignupForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account created! Please log in.')
        return redirect('store:login')

    return render(request, 'store/signup.html', {
        'signup_form': form
    })


def password_reset_view(request):
    form = PasswordResetRequestForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        messages.success(request, 'Password reset link sent (demo).')
        return redirect('store:login')

    return render(request, 'store/login.html', {
        'reset_form': form,
        'active_tab': 'reset'
    })


def logout_view(request):
    logout(request)
    return redirect("store:home")


# ----------------------
# HOME PAGE
# ----------------------

def home(request):
    hero_images = HeroBanner.objects.filter(is_active=True, page='home')
    testimonials = Testimonial.objects.filter(is_active=True)

    context = {
        'ingredients': Ingredient.objects.all(),
        'featured_products': Product.objects.filter(is_featured=True),
        'categories': Category.objects.all(),
        'testimonials': testimonials,
        'hero_images': hero_images,
    }

    return render(request, 'store/home.html', context)


# ----------------------
# SHOP & PRODUCTS
# ----------------------

def shop(request):

    products = Product.objects.filter(is_featured=False)
    categories = Category.objects.all()

    category_slug = request.GET.get('category')

    if category_slug:
        products = products.filter(category__slug=category_slug)

    return render(request,'store/shop.html',{
        'products':products,
        'categories':categories
    })


def product_detail(request, pk):

    product = get_object_or_404(Product, id=pk)
    products = Product.objects.all()

    return render(request, "store/product_detail.html", {
        "product": product,
        "products": products
    })


def products(request):

    products = Product.objects.select_related('category').all()
    categories = Category.objects.filter(is_active=True)

    return render(request, "store/product_detail.html", {
        "products": products,
        "categories": categories
    })


# ----------------------
# OFFERS
# ----------------------

def offers(request):

    hero_images = HeroBanner.objects.filter(is_active=True, page='offers')[:2]

    bogo_offers = Offer.objects.filter(category='bogo', is_active=True)
    exclusive_kit = Offer.objects.filter(category='exclusive', is_active=True).first()

    if request.method == 'POST' and 'email' in request.POST:

        email = request.POST.get('email')

        if email:
            subscriber, created = NewsletterSubscriber.objects.get_or_create(email=email)

            if created:
                messages.success(request, 'Thank you for subscribing!')
            else:
                messages.warning(request, 'This email is already subscribed.')

        return redirect('store:offers')

    return render(request, 'store/offers.html', {
        'bogo_offers': bogo_offers,
        'exclusive_kit': exclusive_kit,
        'hero_images': hero_images
    })


# ----------------------
# STATIC PAGES
# ----------------------

def about(request):

    hero_images = HeroBanner.objects.filter(is_active=True, page='about').order_by('order')

    return render(request, 'store/about.html', {
        'hero_images': hero_images
    })


def contact(request):

    hero_images = HeroBanner.objects.filter(is_active=True, page='contact').order_by('order')

    latest_order = None

    if request.user.is_authenticated:
        latest_order = Order.objects.filter(user=request.user).order_by('-id').first()

    return render(request, 'store/contact.html', {
        'hero_images': hero_images,
        'latest_order': latest_order
    })


# ----------------------
# CART
# ----------------------

@login_required
def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    cart, created = Cart.objects.get_or_create(user=request.user)

    item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    if not created:
        item.quantity += 1
        item.save()

    return redirect("store:cart")


@login_required
def cart_view(request):

    cart = Cart.objects.filter(user=request.user).first()

    if not cart:
        cart = Cart.objects.create(user=request.user)

    items = cart.items.all()

    subtotal = Decimal(0)

    for item in items:
        item.line_total = item.subtotal()
        subtotal += item.line_total

    shipping = Decimal(50) if subtotal > 0 else Decimal(0)
    gst = subtotal * Decimal('0.05')
    total = subtotal + shipping + gst

    return render(request, 'store/cart.html', {
        'cart': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'gst': gst,
        'total': total
    })


@login_required
def update_cart(request, item_id, action):

    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    if action == 'increase':
        cart_item.quantity += 1

    elif action == 'decrease':

        if cart_item.quantity > 1:
            cart_item.quantity -= 1
        else:
            cart_item.delete()
            return redirect('store:cart')

    cart_item.save()

    return redirect('store:cart')


@login_required
def remove_cart_item(request, item_id):

    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    cart_item.delete()

    return redirect('store:cart')


# ----------------------
# WISHLIST
# ----------------------

@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    return render(request, "store/wishlist.html", {"wishlist_items": wishlist_items})


@require_POST
@login_required
def add_to_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    existing = Wishlist.objects.filter(user=request.user, product=product).first()

    if existing:
        existing.delete()
        added = False
    else:
        Wishlist.objects.create(user=request.user, product=product)
        added = True

    count = Wishlist.objects.filter(user=request.user).count()

    return JsonResponse({
        'success': True,
        'wishlist_count': count,
        'added': added
    })





from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Wishlist

@login_required
def wishlist_remove(request, item_id):
    wishlist_item = get_object_or_404(Wishlist, id=item_id, user=request.user)
    wishlist_item.delete()
    return redirect('store:wishlist')
# ----------------------
# CHECKOUT
# ----------------------

@login_required
def checkout(request):

    cart = Cart.objects.get(user=request.user)
    cart_items = cart.items.all()

    subtotal = sum(item.product.price * item.quantity for item in cart_items)

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    payment = client.order.create({
        "amount": int(subtotal * 100),
        "currency": "INR",
        "payment_capture": "1"
    })

    return render(request, "store/checkout.html", {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "total": subtotal,
        "razorpay_order_id": payment["id"],
        "razorpay_key": settings.RAZORPAY_KEY_ID,
    })


# ----------------------
# PAYMENT
# ----------------------

def payment_success(request, order_id):

    payment_id = request.GET.get('payment_id')

    order = get_object_or_404(Order, id=order_id, user=request.user)

    order.status = 'paid'
    order.save()

    cart = Cart.objects.get(user=request.user)
    cart.items.all().delete()

    subtotal = sum(item.price * item.quantity for item in order.items.all())

    shipping_gst = order.total_amount - subtotal

    return render(request, "store/payment_success.html", {
        "payment_id": payment_id,
        "order": order,
        "subtotal": subtotal,
        "shipping_gst": shipping_gst,
    })


# ----------------------
# ORDER TRACKING
# ----------------------

def track_order(request, order_id):

    order = get_object_or_404(Order, id=order_id)

    return render(request, "store/track_order.html", {
        "order": order
    })


# ----------------------
# INITIATE PAYMENT (AJAX)
# ----------------------

@csrf_exempt
@login_required
def initiate_payment(request):

    if request.method == 'POST':

        data = json.loads(request.body)

        full_name = f"{data.get('first_name')} {data.get('last_name')}".strip()
        email = data.get('email')
        address = data.get('address')
        city = data.get('city')
        pincode = data.get('pincode')

        shipping = data.get('shipping')
        shipping_cost = 50 if shipping == 'standard' else 100

        cart = Cart.objects.get(user=request.user)

        subtotal = sum(item.product.price * item.quantity for item in cart.items.all())

        gst = subtotal * Decimal('0.05')

        total = subtotal + shipping_cost + gst

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            address=address,
            city=city,
            pincode=pincode,
            total_amount=total,
            status='pending'
        )

        for item in cart.items.all():

            OrderItem.objects.create(
                order=order,
                product=item.product,
                price=item.product.price,
                quantity=item.quantity
            )

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        razorpay_order = client.order.create({
            "amount": int(total * 100),
            "currency": "INR",
            "payment_capture": "1"
        })

        return JsonResponse({
            'success': True,
            'order_id': order.id,
            'razorpay_order_id': razorpay_order['id'],
            'razorpay_key': settings.RAZORPAY_KEY_ID,
            'amount': int(total * 100)
        })

    return JsonResponse({'error': 'Invalid request'}, status=400)