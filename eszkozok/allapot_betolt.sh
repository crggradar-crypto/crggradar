#!/usr/bin/env bash
# Állapotfájl betöltése az állapotágról: allapot_betolt.sh <ág> <fájl>
# Csak akkor indulhat üres állapottal, ha az ág tényleg nem létezik (különben valami kétszer is kimehetne).
set -eu
kod=0; git ls-remote --exit-code --heads origin "$1" >/dev/null || kod=$?
if [ "$kod" = 0 ]; then
  git fetch -q --depth=1 origin "$1"
  git show "FETCH_HEAD:$2" > "$RUNNER_TEMP/$2"
elif [ "$kod" = 2 ]; then
  echo "Még nincs állapot, ez lesz az első futás."
else
  exit "$kod"
fi
