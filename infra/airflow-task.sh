#!/usr/bin/env bash
# S9 — lance une étape NovaMarket avec le Python MÉTIER (.venv, 3.9), pas celui d'Airflow.
set -euo pipefail
cd "$NOVA_S9_ROOT"
source infra/env.sh
source infra/s78.env
export PGPASSWORD="$(<.runtime/pg-password)"
exec "$PY" -m orchestration.novamarket "$1"
