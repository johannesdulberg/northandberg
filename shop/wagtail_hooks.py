"""Eigene Menüpunkte im Admin, damit man Motive nicht im Seitenbaum suchen muss."""

from django.shortcuts import redirect
from django.urls import path, reverse
from wagtail import hooks
from wagtail.admin.menu import MenuItem
from wagtail.admin.panels import FieldPanel, FieldRowPanel, HelpPanel, MultiFieldPanel
from wagtail.admin.ui.tables import Column
from wagtail.permission_policies import ModelPermissionPolicy
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from .models import Order, ShopIndexPage


def _shop_page():
    return ShopIndexPage.objects.first()


def motive_list(request):
    """Liste aller Motive (die Unterseiten von Prints)."""
    shop = _shop_page()
    if shop is None:
        return redirect("wagtailadmin_explore_root")
    return redirect("wagtailadmin_explore", shop.pk)


def motive_add(request):
    """Direkt das Formular für ein neues Motiv."""
    shop = _shop_page()
    if shop is None:
        return redirect("wagtailadmin_explore_root")
    return redirect("wagtailadmin_pages:add", "shop", "productpage", shop.pk)


@hooks.register("register_admin_urls")
def register_urls():
    return [
        path("motive/", motive_list, name="shop_motive_list"),
        path("motive/neu/", motive_add, name="shop_motive_add"),
    ]


@hooks.register("register_admin_menu_item")
def register_motive_menu():
    return MenuItem("Motive", reverse("shop_motive_list"), icon_name="image", order=90)


@hooks.register("register_admin_menu_item")
def register_motive_add_menu():
    return MenuItem("Neues Motiv", reverse("shop_motive_add"), icon_name="plus", order=91)


@hooks.register("construct_page_action_menu")
def publish_first(menu_items, request, context):
    """Großer Knopf unten = "Veröffentlichen" statt "Entwurf speichern".

    Sonst speichert man leicht nur einen Entwurf und wundert sich, dass nichts auf der Seite erscheint.
    """
    for index, item in enumerate(menu_items):
        if item.name == "action-publish":
            menu_items.insert(0, menu_items.pop(index))
            break


class OrderPermissionPolicy(ModelPermissionPolicy):
    """Bestellungen entstehen nur über die Kasse: kein "Hinzufügen" im Admin."""

    def user_has_permission(self, user, action):
        if action == "add":
            return False
        return super().user_has_permission(user, action)

    def user_has_any_permission(self, user, actions):
        return any(self.user_has_permission(user, action) for action in actions)


class OrderViewSet(SnippetViewSet):
    """Bestellungen im Admin: Liste mit Filter nach Status, Detailansicht.

    Ändern lassen sich nur Status, Sendungsnummer und Notiz. Kunde, Adresse und
    Positionen bleiben so, wie bestellt wurde.
    """

    model = Order
    icon = "list-ul"
    menu_label = "Bestellungen"
    menu_order = 92
    add_to_admin_menu = True
    list_display = ["number", Column("name", label="Name"), Column("total_display", label="Gesamt"), "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["number", "first_name", "last_name", "email"]
    inspect_view_enabled = True
    copy_view_enabled = False

    @property
    def permission_policy(self):
        return OrderPermissionPolicy(self.model)

    panels = [
        MultiFieldPanel(
            [FieldPanel("status"), FieldPanel("tracking_number"), FieldPanel("note")],
            heading="Bearbeiten",
        ),
        HelpPanel(template="shop/admin/order_details.html", heading="Bestellung"),
        MultiFieldPanel(
            [
                FieldPanel("number", read_only=True),
                FieldRowPanel([FieldPanel("first_name", read_only=True), FieldPanel("last_name", read_only=True)]),
                FieldPanel("email", read_only=True),
                FieldPanel("street", read_only=True),
                FieldPanel("address_extra", read_only=True),
                FieldRowPanel([FieldPanel("postal_code", read_only=True), FieldPanel("city", read_only=True)]),
                FieldPanel("country", read_only=True),
            ],
            heading="Kunde und Lieferadresse",
        ),
        MultiFieldPanel(
            [FieldPanel("payment_id", read_only=True), FieldPanel("paid_at", read_only=True), FieldPanel("shipped_at", read_only=True)],
            heading="Zahlung und Versand",
        ),
    ]


register_snippet(OrderViewSet)
