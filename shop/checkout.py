"""Kasse: Bestellung anlegen, (Test-)Zahlung, Statusseite.

Solange Stripe fehlt, gibt es eine Testzahlung (nur wenn SHOP_TEST_PAYMENT an
ist, in der Entwicklung standardmäßig). Sie ruft dieselben Funktionen auf, die
später der Stripe-Webhook aufruft: Order.mark_paid() bzw. Order.cancel().
"""

from django.conf import settings
from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm
from .models import ProductVariant
from .orders import Order, OrderItem, reserved_quantity


def shipping_cost(subtotal):
    from decimal import Decimal

    # Platzhalter, bis die Versandkosten feststehen (TODO.md, Punkt Versand).
    return Decimal("0.00")


def checkout(request):
    cart = Cart(request)
    lines, notes = cart.lines()
    for note in notes:
        messages.warning(request, note)
    if not lines:
        return redirect("shop_cart")

    subtotal = Cart.subtotal(lines)
    shipping = shipping_cost(subtotal)
    form = CheckoutForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        order = _create_order(form, lines, subtotal, shipping)
        if order is None:
            messages.warning(request, "Ein Print ist gerade nicht mehr verfügbar. Bitte prüfe deinen Warenkorb.")
            return redirect("shop_cart")
        request.session["letzte_bestellung"] = str(order.token)
        return redirect("shop_pay", token=order.token)

    return render(
        request,
        "shop/checkout.html",
        {"form": form, "lines": lines, "subtotal": subtotal, "shipping": shipping, "total": subtotal + shipping},
    )


@transaction.atomic
def _create_order(form, lines, subtotal, shipping):
    """Legt die Bestellung an, wenn alles noch da ist. Sperrt die Varianten, damit zwei Käufe sich nicht überholen."""
    ids = [line.variant.pk for line in lines]
    variants = {v.pk: v for v in ProductVariant.objects.select_for_update().filter(pk__in=ids)}
    for line in lines:
        variant = variants.get(line.variant.pk)
        if variant is None or variant.stock - reserved_quantity(variant.pk) < line.quantity:
            return None

    order = form.save(commit=False)
    order.number = Order.next_number()
    order.subtotal, order.shipping, order.total = subtotal, shipping, subtotal + shipping
    order.save()
    for line in lines:
        OrderItem.objects.create(
            order=order,
            variant=line.variant,
            title=line.product.title,
            paper=line.variant.paper,
            size=line.variant.size,
            price=line.variant.price,
            quantity=line.quantity,
        )
    return order


def pay(request, token):
    """Zahlungsseite. Später: Weiterleitung zu Stripe. Jetzt: Testzahlung."""
    order = get_object_or_404(Order, token=token)
    if order.status != Order.Status.OPEN:
        return redirect("shop_order", token=order.token)
    if not settings.SHOP_TEST_PAYMENT:
        raise Http404("Zahlung ist noch nicht eingerichtet.")
    return render(request, "shop/pay_test.html", {"order": order})


@require_POST
def pay_test(request, token):
    if not settings.SHOP_TEST_PAYMENT:
        raise Http404
    order = get_object_or_404(Order, token=token)
    if request.POST.get("result") == "ok":
        order.mark_paid(payment_id="test")
        Cart(request).clear()
    else:
        order.cancel()
        messages.info(request, "Die Zahlung wurde abgebrochen. Dein Warenkorb ist noch da.")
        return redirect("shop_cart")
    return redirect("shop_order", token=order.token)


def order_status(request, token):
    """Bestellübersicht ohne Login. Der Link steht später in der Bestätigungsmail."""
    order = get_object_or_404(Order, token=token)
    return render(request, "shop/order.html", {"order": order, "items": order.items.all()})
