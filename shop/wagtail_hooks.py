"""Eigene Menüpunkte im Admin, damit man Motive nicht im Seitenbaum suchen muss."""

from django.shortcuts import redirect
from django.urls import path, reverse
from wagtail import hooks
from wagtail.admin.menu import MenuItem

from .models import ShopIndexPage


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
