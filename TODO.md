# TODO

## Shop

- [ ] **Produkte:** Motiv, Formate/Größen, Papier, Preise, Bilder. Varianten als eigene Zeilen (Format × Papier).
- [x] **Warenkorb** (Session, ohne Login; nie mehr als der Bestand).
- [ ] **Stripe Checkout** statt Testzahlung (Karte, PayPal, Klarna über Stripe). Webhook ruft Order.mark_paid() auf, Abbruch Order.cancel().
- [x] **Bestellungen** speichern (Gastbestellung, Positionen als Kopie), Admin "Bestellungen", Statusseite ohne Login.
- [x] **Reservierung** 30 Minuten ab Kasse, Bestand wird erst bei Zahlung abgezogen.
- [ ] **Mails** an Kunde und Jonas (Bestätigung, Versand).
- [ ] **Storno nach Zahlung:** Status im Admin auf "abgebrochen" setzen legt den Bestand bisher nicht zurück, Bestand dann von Hand korrigieren.
- [ ] **Rechnungen** über die Lexware-Office-API erzeugen und verschicken.
- [ ] **Versand:** DHL-Labels (erst von Hand, später API).
- [ ] **Testmodus:** alles erst mit Stripe-Testschlüsseln, bevor echtes Geld fließt.

## Rechtliches (vor dem Livegang)

- [ ] Texte für Impressum, Datenschutz, AGB, Widerruf, Versand von einem Rechtstext-Anbieter (z. B. Händlerbund, IT-Recht Kanzlei), nicht selbst schreiben.
- [ ] Preise mit MwSt. und Versandkosten-Hinweis, Bestell-Knopf "Zahlungspflichtig bestellen".

## Server

- [x] **Gemeinsamer Server mit jonaswebsite:** ein Caddy (in jonaswebsite) für beide, der Shop hängt am Netz "web". Vorschau: https://shop.167-172-186-75.sslip.io
- [ ] Echte Domain: in jonaswebsite `.env` SHOP_ADDRESS setzen, hier ALLOWED_HOSTS/CSRF/WAGTAILADMIN_BASE_URL anpassen, noindex in jonaswebsite/caddy/Caddyfile entfernen.
