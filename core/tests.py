import tempfile
from io import BytesIO, StringIO

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from shop.models import Checkout, Order, OrderItem, Payment, Product
from userbase.models import User

PASSWORD = "siusada-demo-123"


def png(name="photo.png"):
    buffer = BytesIO()
    Image.new("RGB", (4, 4), "blue").save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class SiusadaTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        with override_settings(DEBUG=True):
            call_command("seed_demo", stdout=StringIO())
        cls.vendor = User.objects.get(email="vendor@example.com")
        cls.customer = User.objects.get(email="customer@example.com")
        cls.other_vendor = User.objects.create(email="other-vendor@example.com", is_staff=True)
        cls.other_customer = User.objects.create(email="other-customer@example.com")
        cls.product = Product.objects.get(slug="kain-cepuk")

    def place_order(self):
        """Add to cart and check out as the demo customer; return the checkout."""
        self.client.force_login(self.customer)
        self.client.post(self.product.get_absolute_url(), {"quantity": 2})
        response = self.client.post(
            reverse("shop:checkout", args=[self.vendor.pk]), {"address": "Sampalan"}
        )
        checkout = Checkout.objects.get()
        self.assertRedirects(response, reverse("shop:payment", args=[checkout.pk]))
        return checkout


class PageTests(SiusadaTestCase):
    def test_public_pages(self):
        for url in [
            "/",
            self.product.get_absolute_url(),
            "/accounts/login/",
            "/accounts/signup/",
            "/accounts/signup/customer",
            "/accounts/signup/vendor",
            "/accounts/password/reset/",
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_account_pages(self):
        self.client.force_login(self.customer)
        for url in [
            "/profile/",
            "/contact/",
            "/shop/cart",
            "/accounts/email/",
            "/accounts/password/change/",
            "/accounts/logout/",
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_vendor_pages(self):
        self.client.force_login(self.vendor)
        for url in [
            "/staff/",
            "/staff/profile/",
            "/staff/products/",
            "/staff/create/",
            "/staff/order/",
            "/staff/order/confirmed",
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_login_with_email(self):
        response = self.client.post(
            "/accounts/login/", {"login": self.customer.email, "password": PASSWORD}
        )
        self.assertRedirects(response, "/")

    def test_signup_sends_verification_email(self):
        for url, email, is_staff in [
            ("/accounts/signup/customer", "new-customer@example.com", False),
            ("/accounts/signup/vendor", "new-vendor@example.com", True),
        ]:
            with self.subTest(url=url):
                self.client.logout()
                mail.outbox.clear()
                response = self.client.post(
                    url,
                    {
                        "email": email,
                        "password1": "a-long-passphrase-42",
                        "password2": "a-long-passphrase-42",
                        "name": "New User",
                        "avatar": png(),
                        "phone": "81234",
                        "user_address": "Sampalan",
                        "biography": "Hello",
                    },
                )
                self.assertEqual(response.status_code, 302)
                self.assertEqual(User.objects.get(email=email).is_staff, is_staff)
                self.assertEqual(len(mail.outbox), 1)


class OrderFlowTests(SiusadaTestCase):
    def test_order_from_cart_to_confirmation(self):
        checkout = self.place_order()
        self.assertEqual(checkout.totalpay, 30000)

        response = self.client.post(reverse("shop:payment", args=[checkout.pk]), {"receipt": png()})
        payment = Payment.objects.get()
        self.assertRedirects(response, reverse("shop:thanks", args=[payment.pk]))
        self.assertEqual(self.client.get(f"/order/{checkout.pk}/").status_code, 200)

        self.client.force_login(self.vendor)
        self.assertEqual(self.client.get(f"/staff/order/{checkout.pk}/").status_code, 200)
        self.client.post(f"/staff/order/{checkout.pk}/confirm-order/", {"status": "on"})
        checkout.refresh_from_db()
        self.assertTrue(checkout.status)

    def test_receipt_rejects_html(self):
        checkout = self.place_order()
        response = self.client.post(
            reverse("shop:payment", args=[checkout.pk]),
            {"receipt": SimpleUploadedFile("evil.html", b"<script></script>")},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Payment.objects.exists())


class OwnershipTests(SiusadaTestCase):
    def test_cannot_edit_another_profile(self):
        self.client.force_login(self.other_customer)
        url = f"/profile/{self.customer.pk}/update/"
        self.assertEqual(self.client.post(url, {"email": "x@example.com"}).status_code, 404)

        self.client.force_login(self.other_vendor)
        url = f"/staff/profile/{self.vendor.pk}/update/"
        self.assertEqual(self.client.post(url, {"email": "x@example.com"}).status_code, 404)

    def test_cannot_touch_another_vendors_product(self):
        self.client.force_login(self.other_vendor)
        for action in ["update", "delete"]:
            url = f"/staff/products/{self.product.pk}/{action}/"
            self.assertEqual(self.client.post(url).status_code, 404)
        self.assertTrue(Product.objects.filter(pk=self.product.pk).exists())

    def test_cannot_see_or_pay_another_order(self):
        checkout = self.place_order()

        self.client.force_login(self.other_customer)
        self.assertEqual(self.client.get(f"/order/{checkout.pk}/").status_code, 404)
        url = reverse("shop:payment", args=[checkout.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

        self.client.force_login(self.other_vendor)
        self.assertEqual(self.client.get(f"/staff/order/{checkout.pk}/").status_code, 404)

    def test_cannot_change_another_cart(self):
        order = Order.objects.create(user=self.customer)
        item = OrderItem(order=order, product=self.product, quantity=1)
        item.save()

        self.client.force_login(self.other_customer)
        for action in ["increase-quantity", "decrease-quantity", "remove-from-cart"]:
            self.assertEqual(self.client.get(f"/shop/{action}/{item.pk}/").status_code, 404)
        item.refresh_from_db()
        self.assertEqual(item.quantity, 1)
