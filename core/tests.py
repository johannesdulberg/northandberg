from django.core.management import call_command
from django.test import TestCase
from wagtail.models import Site

from core.models import SiteSettings
from pages.models import StandardPage


class SiteTests(TestCase):
    def setUp(self):
        self.site = Site.objects.get(is_default_site=True)

    def test_home_renders_with_brand(self):
        html = self.client.get("/").content.decode()
        self.assertIn("North &amp; Berg", html)
        self.assertIn("Fine Art Prints aus den Bergen.", html)

    def test_legal_pages_once_and_in_footer(self):
        call_command("seite_einrichten", stdout=open("/dev/null", "w"))
        call_command("seite_einrichten", stdout=open("/dev/null", "w"))
        self.assertEqual(StandardPage.objects.count(), 5)
        self.assertEqual(self.client.get("/prints/").status_code, 200)
        html = self.client.get("/").content.decode()
        footer = html[html.index("<footer") :]
        for slug in ["impressum", "datenschutz", "agb", "widerruf", "versand"]:
            self.assertIn(f'href="/{slug}/"', footer)
        nav = html[html.index('id="main-nav"') : html.index("</nav>")]
        self.assertNotIn("Impressum", nav)
        self.assertEqual(self.client.get("/agb/").status_code, 200)

    def test_footer_contact_from_settings(self):
        settings = SiteSettings.for_site(self.site)
        settings.email = "hallo@example.com"
        settings.save()
        self.assertIn("mailto:hallo@example.com", self.client.get("/").content.decode())
