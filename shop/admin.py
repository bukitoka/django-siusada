from django.contrib import admin

from .models import Address, Category, Checkout, Order, OrderItem, Payment, Product, RealOrderItem

admin.site.register(Category)
admin.site.register(Address)
admin.site.register(Product)
admin.site.register(OrderItem)
admin.site.register(RealOrderItem)
admin.site.register(Order)
admin.site.register(Payment)
admin.site.register(Checkout)
