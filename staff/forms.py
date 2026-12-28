from django import forms

from shop.models import Checkout, Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["title", "category", "image", "description", "price", "address", "available"]


class OrderConfirmation(forms.ModelForm):
    class Meta:
        model = Checkout
        fields = ["status"]
