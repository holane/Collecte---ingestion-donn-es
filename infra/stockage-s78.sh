#!/usr/bin/env bash
# Démarre SeaweedFS au premier plan (master + volume + filer + passerelle S3), lié à 127.0.0.1.
# Données persistantes dans .runtime/seaweedfs/data. Arrêt : Ctrl+C.
set -euo pipefail
cd "$(dirname "$0")/.."
source infra/s78.env

BIN="$NOVA_SEAWEED_DIR/bin/weed"
[ -x "$BIN" ] || { echo "weed absent : lancer d'abord bash infra/install-seaweedfs.sh" >&2; exit 1; }

occupe=0
for port in "$NOVA_S3_PORT" "$NOVA_SEAWEED_MASTER_PORT" "$NOVA_SEAWEED_VOLUME_PORT" \
            "$NOVA_SEAWEED_FILER_PORT" $((NOVA_SEAWEED_MASTER_PORT + 10000)) \
            $((NOVA_SEAWEED_VOLUME_PORT + 10000)) $((NOVA_SEAWEED_FILER_PORT + 10000)); do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Port $port déjà utilisé :" >&2
    lsof -nP -iTCP:"$port" -sTCP:LISTEN >&2
    occupe=1
  fi
done
[ "$occupe" = 0 ] || { echo "Libérer ces ports ou modifier infra/s78.env" >&2; exit 1; }

mkdir -p "$NOVA_SEAWEED_DIR/data"
CONFIG="$NOVA_SEAWEED_DIR/s3.json"
umask 077
cat > "$CONFIG" <<JSON
{"identities": [{"name": "novamarket",
  "credentials": [{"accessKey": "$NOVA_S3_KEY", "secretKey": "$NOVA_S3_SECRET"}],
  "actions": ["Admin", "Read", "Write", "List", "Tagging"]}]}
JSON

echo "SeaweedFS $NOVA_SEAWEED_VERSION — S3 sur $NOVA_S3_ENDPOINT — données $NOVA_SEAWEED_DIR/data"
exec "$BIN" server \
  -ip="$NOVA_S3_HOST" -ip.bind="$NOVA_S3_HOST" \
  -dir="$NOVA_SEAWEED_DIR/data" \
  -master.port="$NOVA_SEAWEED_MASTER_PORT" \
  -volume.port="$NOVA_SEAWEED_VOLUME_PORT" \
  -filer -filer.port="$NOVA_SEAWEED_FILER_PORT" \
  -s3 -s3.port="$NOVA_S3_PORT" -s3.config="$CONFIG"
