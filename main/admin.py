from django.contrib import admin
from .models import Book, User, Cart, CartItem, Order, OrderItem

admin.site.register(Book)
admin.site.register(User)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)
