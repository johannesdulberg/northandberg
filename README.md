# North & Berg

Print-Shop von Jonas Dülberg: Wagtail (Django), Postgres, gunicorn und nginx in Docker.
Das Grundgerüst stammt aus [jonaswebsite](https://github.com/johannesdulberg/jonaswebsite)
(einmal kopiert, danach eigenständig, kein gemeinsamer Code).

## Erster Start

```
cp .env.example .env
docker compose up --build
```

In einem zweiten Terminal:

```
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py seite_einrichten
```

`seite_einrichten` legt Impressum, Datenschutz, AGB, Widerrufsbelehrung und
Versand & Zahlung an (leer, stehen in der Fußzeile). Überschreibt nichts.

- Seite: http://localhost:8001
- Wagtail-Admin: http://localhost:8001/admin/

Die Ports sind andere als bei jonaswebsite (8000/8080), damit beide gleichzeitig laufen können.

Das CSS kommt von Tailwind. Der Container `tailwind` beobachtet die Templates und
schreibt `config/static/css/tailwind.css` neu. Eigene Regeln gehören in
`config/static_src/tailwind.css`.

## Inhalte pflegen

- **Navigation:** aus dem Seitenbaum. Eine Seite erscheint im Menü, wenn sie direkt unter der Startseite liegt, veröffentlicht ist und unter "Werbung" "In Menüs anzeigen" gesetzt ist.
- **Fußzeile:** Textseiten direkt unter der Startseite, die nicht im Menü stehen, erscheinen dort automatisch (Impressum, AGB …).
- **Prints:** links im Admin "Neues Motiv". Alles in einem Formular: Titel, Text, Aufnahmeort, Bilder und Varianten (Papier, Größe, Preis, Bestand). Der große Knopf unten veröffentlicht direkt.
- **Kopf- und Fußzeile:** Einstellungen → Kopf- und Fußzeile (Name, Untertitel, Kontakt, Social Media).

Offene Aufgaben: [TODO.md](TODO.md).

## Tests

```
docker compose exec web python manage.py test
```

## Wie auf dem Server

```
docker compose down
docker compose -f compose.yaml up --build
```

Seite: http://localhost:8081

## Häufige Befehle

| Zweck | Befehl |
| --- | --- |
| Stoppen | `docker compose down` |
| Logs ansehen | `docker compose logs -f web` |
| Migrationen erzeugen | `docker compose exec web python manage.py makemigrations` |
| Migrationen anwenden | `docker compose exec web python manage.py migrate` |
| Alles löschen, auch Datenbank und Bilder | `docker compose down -v` |

## Aufbau

| Pfad | Inhalt |
| --- | --- |
| `config/settings/` | `base.py` gilt immer, `dev.py` für die Entwicklung, `production.py` für den Server |
| `core/` | Bildmodell, Einstellungen für Kopf- und Fußzeile, Navigation, Pflichtseiten |
| `home/` | Startseite |
| `pages/` | Textseiten (Rechtliches) |
| `compose.yaml` | Die Container wie auf dem Server; `compose.override.yaml` für die Entwicklung |
| `.env` | Geheimnisse pro Umgebung, nicht im Repo (Vorlage: `.env.example`) |

## Vorschau mit Passwort (Server)

Solange der Shop nicht live ist, fragt der Browser nach Benutzer und Passwort.
Auf dem Server im Ordner des Shops:

```
mkdir -p nginx/auth
printf 'auth_basic "Vorschau";\nauth_basic_user_file /etc/nginx/auth/htpasswd;\n' > nginx/auth/vorschau.conf
printf "jonas:%s\n" "$(openssl passwd -apr1)" > nginx/auth/htpasswd
docker compose up -d nginx
```

`openssl` fragt zweimal nach dem Passwort. Zum Livegang `rm -r nginx/auth` und
`docker compose up -d nginx`. Achtung: Mit Passwort erreicht auch Stripe den Shop
nicht, Webhooks erst testen, wenn das Passwort weg ist (oder den Webhook-Pfad ausnehmen).
