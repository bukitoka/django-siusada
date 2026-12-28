from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from shop.models import Address, Category, Product

DEMO_PASSWORD = "siusada-demo-123"


class Command(BaseCommand):
    help = "Create demo accounts and products for local development."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo creates public passwords; it only runs with DEBUG=True.")

        vendor = self.user("vendor@example.com", "Warung Demo", is_staff=True)
        self.user("customer@example.com", "Pembeli Demo")
        self.user("admin@example.com", "Admin", is_staff=True, is_superuser=True)

        categories = [Category.objects.get_or_create(name=n)[0] for n in ("Food", "Craft")]
        places = [Address.objects.get_or_create(village=n)[0] for n in ("Sampalan", "Toyapakeh")]
        titles = ["Kain Cepuk", "Sambal Matah", "Anyaman Bambu", "Keripik Pisang"]
        for i, title in enumerate(titles):
            product, created = Product.objects.get_or_create(
                slug=title.lower().replace(" ", "-"),
                defaults={
                    "title": title,
                    "image": "product_images/sample.jpg",
                    "description": "Demo product from Nusa Penida.",
                    "price": 15000 * (i + 1),
                    "owner": vendor,
                    "available": True,
                },
            )
            if created:
                product.category.add(categories[i % 2])
                product.address.add(places[i % 2])

        self.stdout.write(f"Demo data ready. Accounts use the password {DEMO_PASSWORD}")

    def user(self, email, name, **flags):
        User = get_user_model()
        user = User.objects.filter(email=email).first()
        if user is None:
            user = User(
                email=email,
                name=name,
                avatar="user_avatar/sample.jpg",
                phone="081234567890",
                user_address="Sampalan",
                biography="Demo account",
                **flags,
            )
            user.set_password(DEMO_PASSWORD)
            user.save()
        EmailAddress.objects.get_or_create(
            user=user, email=email, defaults={"verified": True, "primary": True}
        )
        return user
