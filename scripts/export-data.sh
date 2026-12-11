#!/bin/sh
# Auf dem Rechner mit den Inhalten ausführen (Laptop oder alter Server),
# während die Container laufen. Legt Datenbank und Fotos in backup/ ab.
#   ./scripts/export-data.sh            -> backup/
#   ./scripts/export-data.sh mein-ordner
set -e
cd "$(dirname "$0")/.."
DIR="${1:-backup}"
mkdir -p "$DIR"

docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > "$DIR/db.dump"
rm -rf "$DIR/media"
docker compose cp web:/app/media "$DIR/media"

echo "Fertig: $DIR/db.dump und $DIR/media/"
du -sh "$DIR/db.dump" "$DIR/media"
