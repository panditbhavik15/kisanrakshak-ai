#!/usr/bin/env bash
set -euo pipefail
if ! command -v protoc >/dev/null 2>&1; then
  echo "protoc is required to compile proto/." >&2
  exit 1
fi
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/build/generated"
mkdir -p "$OUT"
protoc --proto_path="$ROOT/proto" \
  --python_out="$OUT" \
  "$ROOT/proto/kisanrakshak/federated/v1/federation.proto"
echo "compiled"
