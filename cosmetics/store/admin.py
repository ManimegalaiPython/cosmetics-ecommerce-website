from django.contrib import admin
from .models import (
    Category, Product, Ingredient, Testimonial, Offer, NewsletterSubscriber,
    HeroBanner, Cart, CartItem, Order, OrderItem, Wishlist
)

# ----------------------
# Category Admin
# ----------------------
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('is_active',)
    search_fields = ('name', 'description')


# ----------------------
# Product Admin
# ----------------------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_featured', 'created_at')
    list_filter = ('category', 'is_featured', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}


# ----------------------
# Ingredient Admin
# ----------------------
@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('title',)
    search_fields = ('title', 'description')


# ----------------------
# Testimonial Admin
# ----------------------
@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'location', 'rating', 'is_active')
    list_filter = ('is_active', 'rating')
    search_fields = ('customer_name', 'location', 'review_text')


# ----------------------
# Offer Admin
# ----------------------
@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'old_price', 'new_price', 'discount_percentage', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('title', 'description')


# ----------------------
# Newsletter Subscriber Admin
# ----------------------
@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    search_fields = ('email',)


# ----------------------
# Hero Banner Admin
# ----------------------
@admin.register(HeroBanner)
class HeroBannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'image', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)


# ----------------------
# Cart and Cart Items
# ----------------------
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')
    search_fields = ('user__username',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'subtotal_display')
    search_fields = ('product__name',)
    
    def subtotal_display(self, obj):
        return obj.subtotal()
    subtotal_display.short_description = 'Subtotal'


# ----------------------
# Orders and Order Items
# ----------------------
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'total_amount', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('full_name', 'email', 'address', 'city')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'price', 'quantity', 'subtotal_display')
    search_fields = ('product__name',)
    
    def subtotal_display(self, obj):
        return obj.subtotal()
    subtotal_display.short_description = 'Subtotal'


# ----------------------
# Wishlist Admin
# ----------------------
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'product')
    search_fields = ('user__username', 'product__name')

