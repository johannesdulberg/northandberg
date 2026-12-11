from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .models import ProductVariant, ShopIndexPage


@require_POST
def cart_add(request):
    variant = get_object_or_404(ProductVariant.objects.select_related("page"), pk=request.POST.get("variant"), page__live=True)
    cart = Cart(request)
    before = cart.items.get(variant.pk, 0)
    after = cart.add(variant)
    if after > before:
        messages.success(request, f"„{variant.page.title}“ liegt im Warenkorb.")
    else:
        messages.info(request, f"Mehr als {variant.available} von „{variant.page.title}“ ({variant.size}) gibt es nicht.")
    return redirect("shop_cart")


def cart_view(request):
    cart = Cart(request)
    lines, notes = cart.lines()
    for note in notes:
        messages.warning(request, note)
    return render(
        request,
        "shop/cart.html",
        {
            "lines": lines,
            "subtotal": Cart.subtotal(lines),
            "quantity_choices": range(1, 11),
            "shop_url": shop.get_url(request) if (shop := ShopIndexPage.objects.live().first()) else "/",
        },
    )


@require_POST
def cart_update(request):
    cart = Cart(request)
    variant_id = int(request.POST.get("variant", 0))
    if "remove" in request.POST:
        cart.remove(variant_id)
    else:
        variant = get_object_or_404(ProductVariant, pk=variant_id)
        quantity = max(0, min(int(request.POST.get("quantity", 1)), variant.available))
        cart.set(variant_id, quantity)
    return redirect("shop_cart")
