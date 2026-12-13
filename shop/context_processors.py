from .cart import SESSION_KEY


def cart_count(request):
    """Anzahl im Warenkorb für das Symbol in der Kopfleiste (ohne Datenbankabfrage)."""
    session = getattr(request, "session", None)
    raw = session.get(SESSION_KEY, {}) if session is not None else {}
    return {"cart_count": sum(int(v) for v in raw.values())}


def test_mode(request):
    """Ist die Testzahlung an, zeigt jede Seite oben einen Hinweis "Vorschau"."""
    from django.conf import settings

    return {"shop_test_mode": settings.SHOP_TEST_PAYMENT}
