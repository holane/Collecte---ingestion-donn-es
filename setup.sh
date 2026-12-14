#!/usr/bin/env bash
# Prépare l'environnement Python du projet (Python 3.9+ ; le livret conseille 3.11-3.14).
set -euo pipefail
cd "$(dirname "$0")"
PYBIN=""
for c in python3.14 python3.13 python3.12 python3.11 /opt/homebrew/bin/python3 "$HOME/.homebrew/bin/python3" python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(not ((3,9) <= sys.version_info[:2] <= (3,14)))'; then
    PYBIN="$(command -v "$c")"; break
  fi
done
if [ -z "$PYBIN" ]; then
  echo "Aucun Python 3.9-3.14 trouvé. Installez-en un : brew install python@3.13" >&2; exit 1
fi
echo "Python retenu : $PYBIN ($("$PYBIN" --version))"
if [ -x .venv/bin/python ] && ! .venv/bin/python -c 'import sys; sys.exit(sys.version_info[:2] < (3,9))'; then
  OLD=".venv-old-$(date +%Y%m%d%H%M%S)"
  echo "Ancien .venv trop vieux ($(.venv/bin/python --version)) : déplacé vers $OLD"
  mv .venv "$OLD"
fi
[ -d .venv ] || "$PYBIN" -m venv .venv
.venv/bin/python -m pip install -q --upgrade pip
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python -c "import confluent_kafka; print('confluent-kafka', confluent_kafka.version())"
mkdir -p .secrets
[ -f .env ] && [ -s .env ] || { cp .env.example .env; echo ".env créé depuis .env.example : complétez-le."; }
echo "OK. Ensuite : source infra/env.sh && \"\$PY\" -m examples.admin status"
