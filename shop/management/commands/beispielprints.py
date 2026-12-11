"""Legt 6 Beispiel-Prints mit Jonas' Fotos an und setzt das Titelbild der Startseite.

    docker compose exec web python manage.py beispielprints

Titel, Papiere, Preise und Bestände sind Platzhalter: im Admin unter "Motive"
anpassen. Schon vorhandene Motive (gleiche Adresse) bleiben unverändert, ein
schon gesetztes Titelbild auch. Legt fehlende Seiten vorher an (seite_einrichten).
"""

from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management import call_command
from django.core.management.base import BaseCommand
from wagtail.images import get_image_model
from wagtail.models import Collection, Site

from home.models import HomePage
from shop.models import ProductImage, ProductPage, ProductVariant, ShopIndexPage

FOLDER = Path(__file__).resolve().parents[2] / "beispiel"

# (Datei/Adresse, Titel, Bestand A3, Bestand A4)
PRINTS = [
    ("bergsee", "Bergsee im Morgennebel", 2, 3),
    ("spiegelung", "Spiegelung im Schnee", 1, 2),
    ("fels-im-meer", "Fels im Meer", 2, 0),
    ("abendlicht", "Im Abendlicht", 1, 1),
    ("strand", "Strand im Gegenlicht", 0, 2),
    ("unter-segeln", "Unter Segeln", 1, 1),
]
VARIANTS = [
    ("Hahnemühle Photo Rag", "308 g/m², matt, Baumwolle", "A3", Decimal("89.00")),
    ("Hahnemühle Baryta", "315 g/m², seidenglänzend", "A4", Decimal("49.00")),
]


class Command(BaseCommand):
    help = "Legt 6 Beispiel-Prints an und setzt das Titelbild der Startseite."

    def handle(self, *args, **options):
        call_command("seite_einrichten", stdout=self.stdout)
        Image = get_image_model()
        root = Collection.get_first_root_node()
        collection = root.get_children().filter(name="Prints").first() or root.add_child(name="Prints")

        def image(name, title):
            existing = Image.objects.filter(title=title, collection=collection).first()
            if existing:
                return existing
            with open(FOLDER / f"{name}.jpg", "rb") as handle:
                return Image.objects.create(title=title, collection=collection, file=File(handle, name=f"{name}.jpg"))

        shop = ShopIndexPage.objects.get()
        for slug, title, stock_a3, stock_a4 in PRINTS:
            if ProductPage.objects.child_of(shop).filter(slug=slug).exists():
                self.stdout.write(f"Gibt es schon: {title}")
                continue
            product = shop.add_child(instance=ProductPage(title=title, slug=slug))
            ProductImage.objects.create(page=product, image=image(slug, title))
            for order, ((paper, details, size, price), stock) in enumerate(zip(VARIANTS, [stock_a3, stock_a4])):
                ProductVariant.objects.create(
                    page=product, paper=paper, paper_description=details, size=size, price=price, stock=stock,
                    sort_order=order,
                )
            product.save_revision().publish()
            self.stdout.write(self.style.SUCCESS(f"Angelegt: {title}"))

        home = HomePage.objects.get(pk=Site.objects.get(is_default_site=True).root_page.pk)
        if home.hero_image_id is None:
            home.hero_image = image("titelbild", "Startseite: Leuchtturm")
            home.save_revision().publish()
            self.stdout.write(self.style.SUCCESS("Titelbild der Startseite gesetzt."))
        self.stdout.write("Fertig. Titel, Preise und Bestände im Admin unter \"Motive\" anpassen.")
