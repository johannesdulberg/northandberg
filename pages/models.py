from wagtail.fields import RichTextField
from wagtail.models import Page
from wagtail.admin.panels import FieldPanel

LONG_FEATURES = ["h2", "h3", "bold", "italic", "link", "ol", "ul", "hr"]


class StandardPage(Page):
    """Einfache Textseite: Impressum, Datenschutz, AGB, Widerruf, Versand."""

    body = RichTextField("Text", blank=True, features=LONG_FEATURES)

    content_panels = Page.content_panels + [FieldPanel("body")]

    parent_page_types = ["home.HomePage"]
    subpage_types = []

    class Meta:
        verbose_name = "Textseite"
        verbose_name_plural = "Textseiten"
