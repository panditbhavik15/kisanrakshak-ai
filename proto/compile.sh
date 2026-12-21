#!/usr/bin/env bash
set -euo pipefail
for d in "/c/Users/Bhavik/AppData/Local/Microsoft/WinGet/Packages/Google.Protobuf_Microsoft.Winget.Source_8wekyb3d8bbwe/bin" "/usr/local/bin" "/usr/bin"; do
  if [ -x "$d/protoc" ] || [ -x "$d/protoc.exe" ]; then export PATH="$d:$PATH"; fi
done
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/build/generated"
mkdir -p "$OUT"
protoc --proto_path="$ROOT/proto" \
  --python_out="$OUT" \
  "$ROOT/proto/kisanrakshak/federated/v1/federation.proto"
echo "compiled"