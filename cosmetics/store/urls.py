from django.urls import path
from . import views

app_name = "store"

urlpatterns = [

    # HOME
    path('', views.home, name='home'),

    # AUTHENTICATION
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('password-reset/', views.password_reset_view, name='password_reset'),

    # SHOP & PRODUCTS
    path('shop/', views.shop, name='shop'),
    path('products/', views.products, name='products'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),

    # CART
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),

    # WISHLIST
    path('wishlist/', views.wishlist_view, name='wishlist_view'),
    path('add-to-wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/remove/<int:item_id>/', views.wishlist_remove, name='wishlist_remove'),

    # CHECKOUT & ORDERS
    path('checkout/', views.checkout, name='checkout'),
    path('track-order/<int:order_id>/', views.track_order, name='track_order'),

    # PAYMENT
    path('initiate-payment/', views.initiate_payment, name='initiate_payment'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),

    # OTHER PAGES
    path('offers/', views.offers, name='offers'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # Order Tracking (public form & detail)
    path('track-order/', views.track_order, name='track_order'),                # form (no ID)
    path('track-order/<int:order_id>/', views.track_order, name='track_order'), # details (with ID)     


]