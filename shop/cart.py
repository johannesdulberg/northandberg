"""Warenkorb in der Session (kein Login nötig).

Gespeichert wird nur {Varianten-ID: Anzahl}. Preise und Bestand kommen bei jedem
Aufruf frisch aus der Datenbank, damit nie ein alter Preis oder mehr als
vorhanden im Korb landet.
"""

from dataclasses import dataclass
from decimal import Decimal

from .models import ProductVariant

SESSION_KEY = "warenkorb"


@dataclass
class CartLine:
    variant: ProductVariant
    quantity: int

    @property
    def product(self):
        return self.variant.page.specific

    @property
    def total(self):
        return self.variant.price * self.quantity

    # Gleiche Namen wie bei OrderItem, damit dieselbe Übersicht beides anzeigen kann.
    @property
    def title(self):
        return self.product.title

    @property
    def paper(self):
        return self.variant.paper

    @property
    def size(self):
        return self.variant.size


class Cart:
    def __init__(self, request):
        self.session = request.session
        raw = self.session.get(SESSION_KEY, {})
        self.items = {int(k): int(v) for k, v in raw.items() if int(v) > 0}

    def _save(self):
        self.session[SESSION_KEY] = {str(k): v for k, v in self.items.items()}
        self.session.modified = True

    def add(self, variant, quantity=1):
        """Legt hinzu, höchstens so viele wie da sind. Gibt die neue Anzahl zurück."""
        new = min(self.items.get(variant.pk, 0) + quantity, variant.available)
        if new > 0:
            self.items[variant.pk] = new
        self._save()
        return new

    def set(self, variant_id, quantity):
        if quantity <= 0:
            self.items.pop(variant_id, None)
        else:
            self.items[variant_id] = quantity
        self._save()

    def remove(self, variant_id):
        self.set(variant_id, 0)

    def clear(self):
        self.items = {}
        self._save()

    def lines(self):
        """Zeilen des Korbs. Passt Mengen an den aktuellen Bestand an; gibt (Zeilen, Hinweise) zurück."""
        variants = ProductVariant.objects.filter(pk__in=self.items).select_related("page")
        found = {v.pk: v for v in variants if v.page.live}
        lines, notes = [], []
        for variant_id, quantity in list(self.items.items()):
            variant = found.get(variant_id)
            if variant is None or variant.available == 0:
                self.items.pop(variant_id)
                notes.append("Ein Print ist inzwischen ausverkauft und wurde aus dem Warenkorb entfernt.")
                continue
            if quantity > variant.available:
                self.items[variant_id] = quantity = variant.available
                notes.append(f"Von „{variant.page.title}“ sind nur noch {variant.available} da, die Menge wurde angepasst.")
            lines.append(CartLine(variant, quantity))
        if notes:
            self._save()
        return lines, notes

    @property
    def count(self):
        return sum(self.items.values())

    @staticmethod
    def subtotal(lines):
        return sum((line.total for line in lines), Decimal("0"))
