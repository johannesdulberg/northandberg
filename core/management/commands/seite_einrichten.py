"""Legt die Pflichtseiten eines Shops an, falls sie fehlen.

    docker compose exec web python manage.py seite_einrichten

Impressum, Datenschutz, AGB, Widerrufsbelehrung, Versand & Zahlung. Die Seiten
sind leer und stehen nicht im Menü, sondern in der Fußzeile. Die Texte müssen
rechtlich passen (z. B. von einem Rechtstext-Anbieter), nicht selbst erfinden.
Läuft beliebig oft, ohne etwas doppelt anzulegen oder zu überschreiben.
"""

from django.core.management.base import BaseCommand
from wagtail.models import Site

from core.checks import require_current_database
from pages.models import StandardPage

LEGAL = [
    ("Impressum", "impressum"),
    ("Datenschutz", "datenschutz"),
    ("AGB", "agb"),
    ("Widerrufsbelehrung", "widerruf"),
    ("Versand & Zahlung", "versand"),
]


class Command(BaseCommand):
    help = "Legt die Pflichtseiten des Shops an."

    def handle(self, *args, **options):
        require_current_database()
        home = Site.objects.get(is_default_site=True).root_page
        existing = set(home.get_children().values_list("slug", flat=True))
        for title, slug in LEGAL:
            if slug in existing:
                continue
            page = home.add_child(instance=StandardPage(title=title, slug=slug, show_in_menus=False))
            page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS(f"Angelegt: /{slug}/"))
        self.stdout.write("Fertig.")
