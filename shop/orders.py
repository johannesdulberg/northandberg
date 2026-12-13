"""Bestellungen: Kunde, Adresse, Positionen (als Kopie), Status, Reservierung.

Ablauf:
1. Kasse: Bestellung mit Status "offen" anlegen. Ihre Positionen reservieren die
   Prints für RESERVATION_MINUTES, damit niemand anderes sie gleichzeitig kauft.
2. Zahlung bestätigt (später per Stripe-Webhook): Status "bezahlt", Bestand abziehen.
3. Abgebrochen oder abgelaufen: Status "abgebrochen", Reservierung ist weg.
"""

import uuid
from datetime import timedelta
from decimal import Decimal

from django.db import models, transaction
from django.db.models import Sum
from django.utils import timezone

RESERVATION_MINUTES = 30


class Order(models.Model):
    class Status(models.TextChoices):
        OPEN = "offen", "Offen (wartet auf Zahlung)"
        PAID = "bezahlt", "Bezahlt"
        SHIPPED = "verschickt", "Verschickt"
        CANCELLED = "abgebrochen", "Abgebrochen"

    number = models.CharField("Bestellnummer", max_length=20, unique=True, editable=False)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPEN)

    email = models.EmailField("E-Mail")
    first_name = models.CharField("Vorname", max_length=60)
    last_name = models.CharField("Nachname", max_length=60)
    street = models.CharField("Straße und Hausnummer", max_length=150)
    address_extra = models.CharField("Adresszusatz", max_length=150, blank=True)
    postal_code = models.CharField("PLZ", max_length=10)
    city = models.CharField("Ort", max_length=100)
    country = models.CharField("Land", max_length=60, default="Deutschland")

    subtotal = models.DecimalField("Zwischensumme", max_digits=10, decimal_places=2, default=Decimal("0"))
    shipping = models.DecimalField("Versand", max_digits=10, decimal_places=2, default=Decimal("0"))
    total = models.DecimalField("Gesamt", max_digits=10, decimal_places=2, default=Decimal("0"))

    payment_id = models.CharField("Zahlungs-ID (Stripe)", max_length=120, blank=True)
    tracking_number = models.CharField("Sendungsnummer", max_length=60, blank=True)
    note = models.TextField("Interne Notiz", blank=True)

    created_at = models.DateTimeField("Bestellt am", auto_now_add=True)
    paid_at = models.DateTimeField("Bezahlt am", null=True, blank=True)
    shipped_at = models.DateTimeField("Verschickt am", null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Bestellung"
        verbose_name_plural = "Bestellungen"

    def __str__(self):
        return f"{self.number} – {self.name}"

    @property
    def name(self):
        """Voller Name für Anzeige, Versandlabel usw."""
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def total_display(self):
        from .templatetags.shop_tags import euro

        return euro(self.total)

    @property
    def reservation_expires_at(self):
        return self.created_at + timedelta(minutes=RESERVATION_MINUTES)

    @property
    def is_reserving(self):
        return self.status == self.Status.OPEN and timezone.now() < self.reservation_expires_at

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = Order.next_number()
        if self.status == self.Status.SHIPPED and self.shipped_at is None:
            self.shipped_at = timezone.now()
        super().save(*args, **kwargs)

    # ------------------------------------------------------------ Zahlung

    @transaction.atomic
    def mark_paid(self, payment_id=""):
        """Zahlung ist da: Bestand abziehen. Mehrfacher Aufruf (z. B. doppelter Webhook) ändert nichts."""
        from .models import ProductVariant

        order = Order.objects.select_for_update().get(pk=self.pk)
        if order.status != Order.Status.OPEN:
            return order
        for item in order.items.all():
            if item.variant_id:
                variant = ProductVariant.objects.select_for_update().get(pk=item.variant_id)
                variant.stock = max(0, variant.stock - item.quantity)
                variant.save(update_fields=["stock"])
        order.status = Order.Status.PAID
        order.paid_at = timezone.now()
        order.payment_id = payment_id or order.payment_id
        order.save(update_fields=["status", "paid_at", "payment_id"])
        return order

    def cancel(self):
        """Zahlung abgebrochen: Reservierung freigeben (nur bei offenen Bestellungen)."""
        Order.objects.filter(pk=self.pk, status=Order.Status.OPEN).update(status=Order.Status.CANCELLED)
        self.refresh_from_db()

    # ------------------------------------------------------------ Anlegen

    @classmethod
    def next_number(cls):
        year = timezone.now().year
        prefix = f"NB-{year}-"
        last = cls.objects.filter(number__startswith=prefix).order_by("-number").values_list("number", flat=True).first()
        count = int(last.rsplit("-", 1)[1]) + 1 if last else 1
        return f"{prefix}{count:04d}"


class OrderItem(models.Model):
    """Eine Position. Titel, Papier, Größe und Preis sind eine Kopie vom Zeitpunkt der Bestellung."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey(
        "shop.ProductVariant", null=True, on_delete=models.SET_NULL, related_name="order_items"
    )
    title = models.CharField("Motiv", max_length=255)
    paper = models.CharField("Papier", max_length=80)
    size = models.CharField("Größe", max_length=60)
    price = models.DecimalField("Einzelpreis", max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField("Anzahl")

    class Meta:
        verbose_name = "Position"
        verbose_name_plural = "Positionen"

    @property
    def total(self):
        return self.price * self.quantity


def reserved_quantity(variant_id, exclude_order=None):
    """Wie viele Stück einer Variante gerade in offenen, nicht abgelaufenen Bestellungen stecken."""
    since = timezone.now() - timedelta(minutes=RESERVATION_MINUTES)
    items = OrderItem.objects.filter(
        variant_id=variant_id, order__status=Order.Status.OPEN, order__created_at__gt=since
    )
    if exclude_order is not None:
        items = items.exclude(order=exclude_order)
    return items.aggregate(n=Sum("quantity"))["n"] or 0
