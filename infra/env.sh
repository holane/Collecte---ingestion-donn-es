# À sourcer depuis la racine du projet : source infra/env.sh
set -a
source .env
set +a
PY="$PWD/.venv/bin/python"

# --- S3 : PostgreSQL managé Aiven (rien d'installé en local) + API locale ---
set -a
source infra/ports.env
set +a
export PGHOST="$AIVEN_PG_HOST"
export PGPORT="$AIVEN_PG_PORT"
export PGDATABASE=novamarket
export PGUSER=nova_app
export PGSSLMODE=verify-full
export PGSSLROOTCERT="$PWD/${AIVEN_PG_CA:-.secrets/ca.pem}"
export PGCONNECT_TIMEOUT=10
export API_URL="http://127.0.0.1:$API_PORT"
