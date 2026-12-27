from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Product


class CatalogueTests(TestCase):
    def test_admin_product_lifecycle(self):
        self.client.force_login(get_user_model().objects.create_superuser(username="tester"))
        data = {"name": "Oak table", "price": "120.00", "visible": "on"}
        self.assertEqual(self.client.post(reverse("admin:store_product_add"), data).status_code, 302)
        item = Product.objects.get()
        for page in ("home", "services", "products"):
            self.assertContains(self.client.get(reverse(page)), "Oak table")
        edit = reverse("admin:store_product_change", args=[item.pk])
        data.update(price="99.00", name="Oak desk")
        self.assertEqual(self.client.post(edit, data).status_code, 302)
        self.assertContains(self.client.get(reverse("products")), "$99.00")
        data.pop("visible")
        self.client.post(edit, data)
        self.assertNotContains(self.client.get(reverse("products")), "Oak desk")
        self.client.post(reverse("admin:store_product_delete", args=[item.pk]), {"post": "yes"})
        self.assertFalse(Product.objects.exists())


class DashboardTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_superuser(username="manager"))

    def test_dashboard_and_order(self):
        from .models import Customer, Order
        customer = Customer.objects.create(name="Test buyer")
        product = Product.objects.create(name="Oak chair", price=40)
        dashboard = self.client.get(reverse("admin:index"))
        self.assertContains(dashboard, "store/admin.css")
        self.assertContains(dashboard, 'class="metrics"')
        for model in ("category", "customer", "product", "order"):
            for action in ("add", "changelist"):
                self.assertEqual(self.client.get(reverse(f"admin:store_{model}_{action}")).status_code, 200)
        data = {
            "customer": customer.pk, "status": "new",
            "items-TOTAL_FORMS": 1, "items-INITIAL_FORMS": 0,
            "items-0-product": product.pk, "items-0-quantity": 3,
            "items-0-unit_price": "40.00",
        }
        self.assertEqual(self.client.post(reverse("admin:store_order_add"), data).status_code, 302)
        order = Order.objects.get()
        product.delete()
        self.assertEqual(order.total, 120)
        self.assertEqual(order.items.get().product_name, "Oak chair")
        self.assertContains(self.client.get(reverse("admin:store_order_change", args=[order.pk])), "$120.00")

    def test_staff_without_store_access(self):
        self.client.force_login(get_user_model().objects.create_user(username="staff", is_staff=True))
        self.assertNotContains(self.client.get(reverse("admin:index")), 'class="metrics"')


class AccountTests(TestCase):
    def test_customer_registration_and_login(self):
        from .models import Customer
        password = "Test-only-8319-example"
        data = {"username": "buyer", "email": "buyer@example.com",
                "password1": password, "password2": password}
        self.assertContains(self.client.get("/login/"), "/register/")
        self.assertContains(self.client.post("/register/", data, follow=True), "Sign out")
        customer = Customer.objects.get()
        self.assertContains(self.client.get("/"), ">buyer</span>")
        customer.name = "Asha Kumar"
        customer.save()
        self.assertContains(self.client.get("/products/"), ">Asha Kumar</span>")
        self.assertEqual(customer.user.email, data["email"])
        self.assertFalse(customer.user.is_staff)
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        self.assertContains(self.client.post("/logout/", follow=True), "Sign in")
        self.assertNotContains(self.client.get("/"), "Asha Kumar")
        self.assertContains(self.client.post("/register/", data), "already exists")
        self.assertEqual(Customer.objects.count(), 1)
        self.assertContains(self.client.post("/login/", {
            "username": "buyer", "password": password
        }, follow=True), "Sign out")


class ShoppingTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(name="Teak chair", price="50.00")
        self.url = reverse("change_cart", args=[self.product.pk])
        self.details = {"recipient": "Asha", "phone": "1234567890", "address": "Test address"}

    def test_guest_registration_order_and_admin(self):
        from .models import CartItem, Order
        self.assertContains(self.client.get("/products/"), "Add to cart")
        self.assertContains(self.client.post(self.url, {"action": "add"}, follow=True), "$50.00")
        self.client.post(self.url, {"action": "update", "quantity": 2})
        self.assertContains(self.client.get("/checkout/", follow=True), "/register/?checkout=1")
        password = "Testing-unique-18473"
        response = self.client.post("/register/?checkout=1", {
            "username": "asha", "email": "a@example.com",
            "password1": password, "password2": password,
        }, follow=True)
        self.assertContains(response, "$100.00")
        payload = dict(self.details, review=response.context["review"], total="0")
        self.assertContains(self.client.post("/checkout/", payload, follow=True), "Thank you, Asha")
        self.client.post("/checkout/", payload)
        order = Order.objects.get()
        self.assertEqual(order.total, 100)
        self.assertEqual(order.customer.user.username, "asha")
        self.assertFalse(CartItem.objects.exists())
        self.client.force_login(get_user_model().objects.create_superuser(username="manager"))
        self.assertRedirects(self.client.get("/thankyou/"), "/cart/")
        self.assertContains(self.client.get(reverse("admin:store_order_change", args=[order.pk])), "Test address")

    def test_price_change_and_remove(self):
        from .models import Order
        self.client.force_login(get_user_model().objects.create_user(username="customer"))
        self.client.post(self.url, {"action": "add"})
        token = self.client.get("/checkout/").context["review"]
        self.product.price = 90
        self.product.save()
        response = self.client.post("/checkout/", dict(self.details, review=token))
        self.assertContains(response, "prices changed")
        self.assertContains(response, "$90.00")
        self.assertFalse(Order.objects.exists())
        self.assertContains(self.client.post(self.url, {"action": "remove"}, follow=True), "cart is empty")


class ProfileTests(TestCase):
    def test_orders_are_private_and_current(self):
        from .models import Customer, Order, OrderItem
        self.assertRedirects(self.client.get("/profile/"), "/login/?next=/profile/")
        buyer = get_user_model().objects.create_user(username="buyer")
        customer = Customer.objects.create(name="Asha Kumar", user=buyer)
        order = Order.objects.create(customer=customer, address="Private delivery address")
        OrderItem.objects.create(order=order, product_name="Walnut chair", quantity=2, unit_price=35)
        self.client.force_login(buyer)
        self.assertContains(self.client.get("/"), "Walnut chair")
        order.status = Order.Status.PROCESSING
        order.save()
        page = self.client.get("/profile/")
        for value in ["Processing", "$70.00", "Private delivery address", "Walnut chair"]:
            self.assertContains(page, value)
        self.client.force_login(get_user_model().objects.create_user(username="another"))
        for path in ["/", "/profile/"]:
            page = self.client.get(path)
            self.assertNotContains(page, "Walnut chair")
            self.assertNotContains(page, "Private delivery address")


class ShopFilterTests(TestCase):
    def setUp(self):
        from .models import Category
        chairs = Category.objects.create(name="Chairs")
        self.oak = Product.objects.create(name="Oak chair", category=chairs, price=90)
        self.pine = Product.objects.create(name="Pine chair", category=chairs, price=60)
        Product.objects.create(name="Oak desk", price=110)
        hidden = Category.objects.create(name="Unreleased")
        Product.objects.create(name="Oak bench", category=hidden, price=75, visible=False)

    def test_combined_filters_and_visibility(self):
        response = self.client.get("/products/", {"q": " OAK ", "category": "Chairs"})
        self.assertEqual(list(response.context["products"]), [self.oak])
        self.assertNotContains(response, "Unreleased")
        self.assertNotContains(self.client.get("/products/?q=oak"), "Oak bench")

    def test_sort_and_empty_results(self):
        for sort, expected in [("price", [self.pine, self.oak]), ("-price", [self.oak, self.pine])]:
            page = self.client.get("/products/", {"sort": sort, "category": "Chairs"})
            self.assertEqual(list(page.context["products"]), expected)
        self.assertContains(self.client.get("/products/?q=sofa"), "No matching products")
