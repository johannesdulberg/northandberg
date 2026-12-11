"""Produkte: ein Motiv ist eine Seite, darunter die Varianten (Papier, Größe, Preis, Bestand).

Im Admin:
- Snippets -> Papiere: einmal anlegen, in allen Motiven wiederverwenden.
- Seiten -> Prints -> Motiv hinzufügen: Bilder, Text, Varianten.
"""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from modelcluster.fields import ParentalKey
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.fields import RichTextField
from wagtail.images import get_image_model_string
from wagtail.models import Orderable, Page
from wagtail.snippets.models import register_snippet

SIMPLE_FEATURES = ["bold", "italic", "link"]


@register_snippet
class Paper(models.Model):
    """Ein Papier, auf dem gedruckt wurde, z. B. Hahnemühle Photo Rag."""

    name = models.CharField("Name", max_length=80, unique=True)
    description = models.CharField(
        "Beschreibung", max_length=250, blank=True, help_text="Zum Beispiel: 308 g/m², matt, Baumwolle, museumstauglich."
    )

    panels = [FieldPanel("name"), FieldPanel("description")]

    class Meta:
        ordering = ["name"]
        verbose_name = "Papier"
        verbose_name_plural = "Papiere"

    def __str__(self):
        return self.name


class ShopIndexPage(Page):
    """Übersicht aller Motive."""

    intro = RichTextField("Einleitung", blank=True, features=SIMPLE_FEATURES)

    content_panels = Page.content_panels + [FieldPanel("intro")]

    parent_page_types = ["home.HomePage"]
    subpage_types = ["shop.ProductPage"]
    max_count = 1

    class Meta:
        verbose_name = "Shop-Übersicht"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["products"] = ProductPage.objects.child_of(self).live().specific()
        return context


class ProductPage(Page):
    """Ein Motiv mit Bildern, Text und Varianten."""

    description = RichTextField("Beschreibung", blank=True, features=SIMPLE_FEATURES + ["ul"])
    location = models.CharField("Aufnahmeort", max_length=120, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("description"),
        FieldPanel("location"),
        InlinePanel("images", heading="Bilder", label="Bild", min_num=1),
        InlinePanel("variants", heading="Varianten", label="Variante", min_num=1),
    ]

    parent_page_types = ["shop.ShopIndexPage"]
    subpage_types = []

    class Meta:
        verbose_name = "Motiv"
        verbose_name_plural = "Motive"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        available = self.available_variants
        context["default_variant"] = available[0] if available else None
        return context

    @property
    def main_image(self):
        first = self.images.first()
        return first.image if first else None

    @property
    def available_variants(self):
        return [v for v in self.variants.all() if v.in_stock]

    def _shown_prices(self):
        # Preise der lieferbaren Varianten; ist alles ausverkauft, die aller Varianten.
        return [v.price for v in self.available_variants] or [v.price for v in self.variants.all()]

    @property
    def min_price(self):
        prices = self._shown_prices()
        return min(prices) if prices else None

    @property
    def has_price_range(self):
        """Steht "ab" vor dem Preis? Nur wenn es verschiedene Preise gibt."""
        return len(set(self._shown_prices())) > 1

    @property
    def sold_out(self):
        return not self.available_variants


class ProductImage(Orderable):
    page = ParentalKey(ProductPage, on_delete=models.CASCADE, related_name="images")
    image = models.ForeignKey(get_image_model_string(), verbose_name="Bild", on_delete=models.CASCADE, related_name="+")
    caption = models.CharField(
        "Bildunterschrift", max_length=150, blank=True, help_text="Zum Beispiel: So wirkt der Print im Rahmen."
    )

    panels = [FieldPanel("image"), FieldPanel("caption")]


class ProductVariant(Orderable):
    """Eine kaufbare Ausführung eines Motivs. Bestand = Anzahl fertiger Drucke, die da sind."""

    page = ParentalKey(ProductPage, on_delete=models.CASCADE, related_name="variants")
    paper = models.ForeignKey(Paper, verbose_name="Papier", on_delete=models.PROTECT, related_name="variants")
    size = models.CharField("Größe", max_length=60, help_text="Zum Beispiel: A3 oder 30 × 40 cm")
    price = models.DecimalField(
        "Preis (€)", max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0.50"))]
    )
    stock = models.PositiveIntegerField("Bestand", default=1, help_text="Wie viele Drucke davon da sind.")
    sku = models.CharField("Artikelnummer", max_length=40, blank=True)

    panels = [
        MultiFieldPanel(
            [FieldPanel("paper"), FieldPanel("size"), FieldPanel("price"), FieldPanel("stock"), FieldPanel("sku")],
            heading="Variante",
        )
    ]

    class Meta(Orderable.Meta):
        verbose_name = "Variante"
        verbose_name_plural = "Varianten"

    def __str__(self):
        return f"{self.page.title}: {self.paper}, {self.size}"

    @property
    def in_stock(self):
        return self.stock > 0
