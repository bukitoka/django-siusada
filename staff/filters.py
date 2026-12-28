import django_filters as filters

from shop.models import Checkout, Product


class ProductFilter(filters.FilterSet):
    class Meta:
        model = Product
        fields = [
            "owner",
        ]


class OrderFilter(filters.FilterSet):
    class Meta:
        model = Checkout
        fields = [
            "owner",
        ]


class ConfirmedFilter(filters.FilterSet):
    class Meta:
        model = Checkout
        fields = [
            "owner",
            "status",
        ]
