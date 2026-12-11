#!/bin/sh
# Auf dem Zielserver ausführen. Ersetzt Datenbank und Fotos durch den Stand
# aus backup/ (erzeugt mit export-data.sh). Vorhandene Inhalte gehen verloren!
#   ./scripts/import-data.sh            -> aus backup/
#   ./scripts/import-data.sh mein-ordner
set -e
cd "$(dirname "$0")/.."
DIR="${1:-backup}"
[ -f "$DIR/db.dump" ] || { echo "$DIR/db.dump fehlt"; exit 1; }

docker compose up -d db
echo "Warte auf die Datenbank ..."
until docker compose exec -T db sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"' >/dev/null 2>&1; do
  sleep 1
done

# Die Anwendung darf während des Einspielens nicht in die Datenbank schreiben.
docker compose stop web 2>/dev/null || true
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner' < "$DIR/db.dump"

docker compose up -d --build
docker compose cp "$DIR/media/." web:/app/media/
# docker cp legt Dateien als root an; Wagtail muss aber neue Bildgrößen schreiben können.
docker compose exec -u root web chown -R wagtail:wagtail /app/media

echo "Fertig. Inhalte aus $DIR eingespielt."
