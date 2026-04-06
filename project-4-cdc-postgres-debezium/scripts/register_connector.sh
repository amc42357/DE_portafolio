#!/bin/sh
set -eu
CONNECT_URL="${CONNECT_URL:-http://connect:8083}"
i=0
while [ "$i" -lt 90 ]; do
  if curl -sf "${CONNECT_URL}/" >/dev/null 2>&1; then
    break
  fi
  i=$((i + 1))
  sleep 2
done
if ! curl -sf "${CONNECT_URL}/" >/dev/null 2>&1; then
  echo "Connect REST not reachable at ${CONNECT_URL}" >&2
  exit 1
fi
curl -sf -X DELETE "${CONNECT_URL}/connectors/cdc-demo-connector" >/dev/null 2>&1 || true
curl -sf -X POST "${CONNECT_URL}/connectors" \
  -H "Content-Type: application/json" \
  -d @/scripts/connector.json
echo ""
echo "Connector registration request finished."
