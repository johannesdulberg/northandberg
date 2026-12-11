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

- [ ] **Gemeinsamer Server mit jonaswebsite:** Zwei Caddy-Container gehen nicht (beide wollen Port 80/443). Lösung: ein Caddy für beide Domains, der Shop hängt ohne eigenes Caddy am selben Docker-Netz. Beim Umzug auf netcup einrichten.
- [ ] Domain northandberg.de (oder was es wird) in `.env.example` und `caddy/Caddyfile` anpassen.
