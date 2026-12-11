from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase
from wagtail.images.tests.utils import get_test_image_file
from wagtail.images import get_image_model
from wagtail.models import Site

from shop.models import ProductImage, ProductPage, ProductVariant, ShopIndexPage
from shop.templatetags.shop_tags import euro


class EuroTests(TestCase):
    def test_format(self):
        self.assertEqual(euro(Decimal("39.5")), "39,50 €")
        self.assertEqual(euro(Decimal("1249")), "1.249,00 €")


class ShopTests(TestCase):
    def setUp(self):
        call_command("seite_einrichten", stdout=open("/dev/null", "w"))
        self.shop = ShopIndexPage.objects.get()
        image = get_image_model().objects.create(title="Test", file=get_test_image_file())
        self.product = self.shop.add_child(instance=ProductPage(title="Nebelwald", slug="nebelwald", location="Sauerland"))
        ProductImage.objects.create(page=self.product, image=image)
        ProductVariant.objects.create(page=self.product, paper="Hahnemühle Photo Rag", paper_description="308 g/m², matt", size="A3", price=Decimal("89"), stock=0, sort_order=0)
        ProductVariant.objects.create(page=self.product, paper="Baryta", size="A4", price=Decimal("49"), stock=1, sort_order=1)
        self.product.save_revision().publish()

    def test_overview_and_home_list_product_with_lowest_available_price(self):
        for url in ["/prints/", "/"]:
            html = self.client.get(url).content.decode()
            self.assertIn("Nebelwald", html)
            self.assertIn("49,00 €", html)
            self.assertNotIn("ab 49,00 €", html)  # nur eine Variante lieferbar

    def test_product_page_shows_variants_and_stock(self):
        html = self.client.get("/prints/nebelwald/").content.decode()
        self.assertIn("Hahnemühle Photo Rag · A3", html)
        self.assertIn("308 g/m², matt", html)
        self.assertIn("Ausverkauft", html)
        self.assertIn("Nur noch 1 Stück", html)
        self.assertIn("inkl. MwSt., zzgl. Versand", html)
        baryta = ProductVariant.objects.get(size="A4")
        self.assertRegex(html, rf'value="{baryta.pk}" class="peer sr-only"\s+checked')

    def test_sold_out_when_no_stock(self):
        ProductVariant.objects.update(stock=0)
        html = self.client.get("/prints/nebelwald/").content.decode()
        self.assertIn("disabled", html[html.index('type="submit"') - 10 : html.index('type="submit"') + 40])
        self.assertIn("Ausverkauft", self.client.get("/prints/").content.decode())

    def test_prints_in_menu(self):
        html = self.client.get("/").content.decode()
        nav = html[html.index('id="main-nav"') : html.index("</nav>")]
        self.assertIn(">Prints</a>", nav)


class AdminMenuTests(TestCase):
    def test_menu_links_lead_to_prints(self):
        from django.contrib.auth import get_user_model

        call_command("seite_einrichten", stdout=open("/dev/null", "w"))
        shop = ShopIndexPage.objects.get()
        user = get_user_model().objects.create_superuser("admin", "a@example.com", "pw")
        self.client.force_login(user)
        self.assertRedirects(self.client.get("/admin/motive/"), f"/admin/pages/{shop.pk}/", fetch_redirect_response=False)
        self.assertRedirects(
            self.client.get("/admin/motive/neu/"), f"/admin/pages/add/shop/productpage/{shop.pk}/", fetch_redirect_response=False
        )
        self.assertEqual(self.client.get(f"/admin/pages/add/shop/productpage/{shop.pk}/").status_code, 200)
        self.assertIn("Neues Motiv", self.client.get("/admin/").content.decode())


class ExamplePrintsTests(TestCase):
    def test_creates_six_prints_and_hero_once(self):
        import tempfile

        from django.test import override_settings

        from home.models import HomePage

        with tempfile.TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            call_command("beispielprints", stdout=open("/dev/null", "w"))
            call_command("beispielprints", stdout=open("/dev/null", "w"))
            self.assertEqual(ProductPage.objects.live().count(), 6)
            self.assertEqual(ProductVariant.objects.count(), 12)
            self.assertIsNotNone(HomePage.objects.get().hero_image)
            html = self.client.get("/").content.decode()
            self.assertIn("Bergsee im Morgennebel", html)
            self.assertEqual(self.client.get("/prints/unter-segeln/").status_code, 200)


class CartTests(TestCase):
    def setUp(self):
        call_command("seite_einrichten", stdout=open("/dev/null", "w"))
        shop = ShopIndexPage.objects.get()
        image = get_image_model().objects.create(title="Test", file=get_test_image_file())
        product = shop.add_child(instance=ProductPage(title="Nebelwald", slug="nebelwald"))
        ProductImage.objects.create(page=product, image=image)
        self.a3 = ProductVariant.objects.create(page=product, paper="Rag", size="A3", price=Decimal("89"), stock=2)
        self.a4 = ProductVariant.objects.create(page=product, paper="Baryta", size="A4", price=Decimal("49"), stock=1)
        product.save_revision().publish()

    def add(self, variant):
        return self.client.post("/warenkorb/hinzufuegen/", {"variant": variant.pk}, follow=True)

    def test_add_shows_lines_total_and_header_count(self):
        self.add(self.a3)
        html = self.add(self.a4).content.decode()
        self.assertIn("Rag · A3", html)
        self.assertIn("Baryta · A4", html)
        self.assertIn("138,00 €", html)  # 89 + 49
        self.assertIn("Warenkorb, 2 Artikel", html)
        self.assertIn("liegt im Warenkorb", html)

    def test_never_more_than_stock(self):
        self.add(self.a4)
        html = self.add(self.a4).content.decode()
        self.assertIn("Mehr als 1", html)
        self.assertEqual(self.client.session["warenkorb"], {str(self.a4.pk): 1})

    def test_update_and_remove(self):
        self.add(self.a3)
        self.client.post("/warenkorb/aendern/", {"variant": self.a3.pk, "quantity": 5})
        self.assertEqual(self.client.session["warenkorb"], {str(self.a3.pk): 2})  # auf Bestand begrenzt
        self.client.post("/warenkorb/aendern/", {"variant": self.a3.pk, "remove": "1"})
        self.assertIn("Dein Warenkorb ist leer", self.client.get("/warenkorb/").content.decode())

    def test_sold_out_in_the_meantime_is_removed(self):
        self.add(self.a3)
        ProductVariant.objects.filter(pk=self.a3.pk).update(stock=0)
        html = self.client.get("/warenkorb/").content.decode()
        self.assertIn("inzwischen ausverkauft", html)
        self.assertIn("Dein Warenkorb ist leer", html)

    def test_product_form_posts_to_cart(self):
        html = self.client.get("/prints/nebelwald/").content.decode()
        self.assertIn('action="/warenkorb/hinzufuegen/"', html)
        self.assertIn("csrfmiddlewaretoken", html)
