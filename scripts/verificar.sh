#!/usr/bin/env bash
set -euo pipefail
puerto=$1
version=$2
limite=$3
for ruta in salud pedidos/limite; do
  archivo=$(mktemp)
  codigo=$(curl --silent --show-error --retry 8 --retry-connrefused --retry-delay 1 \
    --max-time 4 -o "$archivo" -w '%{http_code}' "http://127.0.0.1:$puerto/$ruta")
  echo "GET :$puerto/$ruta HTTP $codigo $(cat "$archivo")"
  test "$codigo" = 200
  jq -e --arg v "$version" --arg ruta "$ruta" --argjson n "$limite" \
    '.version == $v and .estado == "activo" and ($ruta == "salud" or .limite == $n)' "$archivo" >/dev/null
  rm "$archivo"
done
