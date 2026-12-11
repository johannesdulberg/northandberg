from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.images import get_image_model_string
from wagtail.models import Page


class HomePage(Page):
    """Startseite des Shops. Die Produkte kommen später dazu."""

    hero_image = models.ForeignKey(
        get_image_model_string(),
        verbose_name="Titelbild",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    hero_heading = models.CharField("Überschrift", max_length=120, default="Fine Art Prints aus den Bergen.")
    hero_text = models.CharField("Text darunter", max_length=250, blank=True)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [FieldPanel("hero_image"), FieldPanel("hero_heading"), FieldPanel("hero_text")],
            heading="Titelbild",
        ),
    ]

    # Es gibt genau eine Startseite.
    max_count = 1
    parent_page_types = ["wagtailcore.Page"]

    class Meta:
        verbose_name = "Startseite"

    def get_context(self, request, *args, **kwargs):
        from shop.models import ProductPage, ShopIndexPage  # shop hängt von home ab, nicht umgekehrt

        context = super().get_context(request, *args, **kwargs)
        context["products"] = ProductPage.objects.descendant_of(self).live().specific()[:6]
        context["shop_page"] = ShopIndexPage.objects.child_of(self).live().first()
        return context
