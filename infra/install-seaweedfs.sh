#!/usr/bin/env bash
# Installe le binaire SeaweedFS (weed) dans .runtime/seaweedfs/bin, empreinte SHA-256 vérifiée.
# Adaptation macOS du kit S8 (le kit d'origine vise Linux/WSL amd64).
set -euo pipefail
cd "$(dirname "$0")/.."
source infra/s78.env

case "$(uname -s)-$(uname -m)" in
  Darwin-arm64)  ARCHIVE=darwin_arm64.tar.gz
                 SHA256=c44964831d3d962f863df74554afa3c9708cf46a71863e834f0cbfd102efb46c ;;
  Darwin-x86_64) ARCHIVE=darwin_amd64.tar.gz
                 SHA256=26a095630f61bf16ea7585cb4ff4eef737a60a10d641a98345e21d4094ff203f ;;
  *) echo "Plateforme non prévue : $(uname -s)-$(uname -m)" >&2; exit 1 ;;
esac
[ "$NOVA_SEAWEED_VERSION" = 4.58 ] || { echo "Empreintes connues pour 4.58 seulement" >&2; exit 1; }

BIN="$NOVA_SEAWEED_DIR/bin/weed"
if [ -x "$BIN" ] && "$BIN" version 2>/dev/null | grep -q "$NOVA_SEAWEED_VERSION"; then
  echo "Déjà installé : $("$BIN" version | head -1)"; exit 0
fi

URL="https://github.com/seaweedfs/seaweedfs/releases/download/$NOVA_SEAWEED_VERSION/$ARCHIVE"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
echo "Téléchargement $URL"
curl -fSL --retry 2 -o "$TMP/$ARCHIVE" "$URL"
echo "$SHA256  $TMP/$ARCHIVE" | shasum -a 256 -c -
mkdir -p "$TMP/x" "$NOVA_SEAWEED_DIR/bin"
tar -xzf "$TMP/$ARCHIVE" -C "$TMP/x" weed
install -m 755 "$TMP/x/weed" "$BIN"
xattr -d com.apple.quarantine "$BIN" 2>/dev/null || true
"$BIN" version
