from django.conf import settings
from .models import Product

class Wishlist:
    def __init__(self, request):
        self.session = request.session
        wishlist = self.session.get(settings.WISHLIST_SESSION_ID)
        if not wishlist:
            wishlist = self.session[settings.WISHLIST_SESSION_ID] = []
        self.wishlist = wishlist

    def add(self, product):
        product_id = str(product.id)
        if product_id not in self.wishlist:
            self.wishlist.append(product_id)
            self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.wishlist:
            self.wishlist.remove(product_id)
            self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = self.wishlist
        products = Product.objects.filter(id__in=product_ids)
        return products

    def clear(self):
        del self.session[settings.WISHLIST_SESSION_ID]
        self.save()