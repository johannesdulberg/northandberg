from django.urls import path

from . import views

urlpatterns = [
    path("", views.cart_view, name="shop_cart"),
    path("hinzufuegen/", views.cart_add, name="shop_cart_add"),
    path("aendern/", views.cart_update, name="shop_cart_update"),
]
