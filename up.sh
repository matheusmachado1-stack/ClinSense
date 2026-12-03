#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -f .env ]; then
  cp .env.example .env
  PASS="$(openssl rand -base64 32 | tr -d '/+=' | cut -c1-28)"
  MINIO_PASS="$(openssl rand -base64 36 | tr -d '/+=' | cut -c1-32)"
  sed -i.bak "s/CHANGE_ME/$PASS/; s/CHANGE_THIS_LONG_RANDOM_PASSWORD/$MINIO_PASS/" .env
  rm -f .env.bak
  echo "Arquivo .env criado com senhas aleatórias. Guarde-as localmente."
fi
docker compose up -d --build
