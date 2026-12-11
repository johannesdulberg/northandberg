from django.urls import path

from . import checkout, views

urlpatterns = [
    path("", views.cart_view, name="shop_cart"),
    path("hinzufuegen/", views.cart_add, name="shop_cart_add"),
    path("aendern/", views.cart_update, name="shop_cart_update"),
    path("kasse/", checkout.checkout, name="shop_checkout"),
    path("bezahlen/<uuid:token>/", checkout.pay, name="shop_pay"),
    path("bezahlen/<uuid:token>/test/", checkout.pay_test, name="shop_pay_test"),
    path("bestellung/<uuid:token>/", checkout.order_status, name="shop_order"),
]
