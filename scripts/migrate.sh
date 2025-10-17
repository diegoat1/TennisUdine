#!/usr/bin/env bash
set -euo pipefail

if [ -z "${DATABASE_URL:-}" ]; then
  echo "DATABASE_URL no está definido. Configúralo antes de ejecutar las migraciones." >&2
  exit 1
fi

alembic upgrade head
