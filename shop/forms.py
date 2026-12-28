from django import forms
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator

from .models import Checkout, OrderItem, Payment

User = get_user_model()


class AddToCartForm(forms.ModelForm):
    quantity = forms.IntegerField(min_value=1)

    class Meta:
        model = OrderItem
        fields = [
            "quantity",
        ]

    def __init__(self, *args, **kwargs):
        self.product_id = kwargs.pop("product_id")
        super().__init__(*args, **kwargs)


class AddressForm(forms.ModelForm):
    class Meta:
        model = Checkout
        fields = [
            "address",
            "request",
        ]


class PaymentForm(forms.ModelForm):
    receipt = forms.FileField(
        label="receipt",
        required=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp", "pdf"])],
    )

    class Meta:
        model = Payment
        fields = ["receipt"]
