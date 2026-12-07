from django.test import TestCase
from django.urls import reverse
from .models import Order, Product


class ShopFlowTests(TestCase):
    def setUp(self):
        self.a = Product.objects.create(name="Test A", category="Femme", family="Floral", price=100, stock=3)
        self.b = Product.objects.create(name="Test B", category="Homme", family="Boisé", price=200, stock=0)

    def test_pages_load(self):
        for name in ["home", "catalogue", "quiz", "cart"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_filters(self):
        r = self.client.get(reverse("catalogue"), {"cat": "Homme"})
        self.assertContains(r, "Test B")
        self.assertNotContains(r, "Test A")

    def test_cannot_add_out_of_stock(self):
        self.client.post(reverse("cart_add", args=[self.b.pk]))
        self.assertEqual(self.client.session.get("cart", {}), {})

    def test_full_order_decrements_stock(self):
        for _ in range(2):
            self.client.post(reverse("cart_add", args=[self.a.pk]))
        data = {"name": "Fatma", "phone": "22123456", "governorate": "Sousse", "address": "Rue 1"}
        r = self.client.post(reverse("checkout"), data)
        order = Order.objects.get()
        self.assertRedirects(r, reverse("done", args=[order.ref]))
        self.assertEqual(order.total, 207)  # 200 + 7 de livraison
        self.a.refresh_from_db()
        self.assertEqual(self.a.stock, 1)

    def test_free_shipping_from_250(self):
        self.a.stock = 5; self.a.save()
        for _ in range(3):
            self.client.post(reverse("cart_add", args=[self.a.pk]))
        r = self.client.get(reverse("cart"))
        self.assertEqual(r.context["shipping"], 0)

    def test_bad_phone_rejected(self):
        self.client.post(reverse("cart_add", args=[self.a.pk]))
        self.client.post(reverse("checkout"), {"name": "X", "phone": "abc", "governorate": "Tunis", "address": "Y"})
        self.assertEqual(Order.objects.count(), 0)


class ProductTypeTests(TestCase):
    def test_type_filter_and_subtitle(self):
        Product.objects.create(name="Diff Auto", product_type="voiture", family="Frais", price=18, stock=5)
        Product.objects.create(name="Parf F", category="Femme", family="Floral", price=100, stock=5)
        r = self.client.get(reverse("catalogue"), {"type": "voiture"})
        self.assertContains(r, "Diff Auto")
        self.assertNotContains(r, "Parf F")
        self.assertContains(r, "Diffuseur de parfum pour voiture · Frais")
        r = self.client.get(reverse("catalogue"), {"type": "parfum", "cat": "Femme"})
        self.assertContains(r, "Parfum · Femme · Floral")
        self.assertNotContains(r, "Diff Auto")


class SubCategoryTests(TestCase):
    def setUp(self):
        Product.objects.create(name="Amb Maison", product_type="ambiance", family="Frais", price=45, stock=5)
        Product.objects.create(name="Auto Diff", product_type="voiture", family="Frais", price=18, stock=5)
        Product.objects.create(name="Parf Femme", category="Femme", family="Floral", price=100, stock=5)
        Product.objects.create(name="Parf Homme", category="Homme", family="Boisé", price=100, stock=5)

    def test_ambiance_includes_car_diffusers(self):
        r = self.client.get(reverse("catalogue"), {"type": "ambiance"})
        self.assertContains(r, "Amb Maison"); self.assertContains(r, "Auto Diff")
        self.assertNotContains(r, "Parf Femme")

    def test_car_diffuser_subcategory_only(self):
        r = self.client.get(reverse("catalogue"), {"type": "voiture"})
        self.assertContains(r, "Auto Diff"); self.assertNotContains(r, "Amb Maison")

    def test_perfume_has_two_subsets(self):
        r = self.client.get(reverse("catalogue"), {"type": "parfum", "cat": "Homme"})
        self.assertContains(r, "Parf Homme"); self.assertNotContains(r, "Parf Femme")
        self.assertContains(r, "Parfums femme")  # bouton de sous-catégorie

    def test_mixed_perfume_rejected(self):
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            Product(name="X", product_type="parfum", category="Mixte", family="Floral", price=1).full_clean()
