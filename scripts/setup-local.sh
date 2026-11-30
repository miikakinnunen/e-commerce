#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
umask 077

if ! command -v openssl >/dev/null 2>&1; then
  echo "Install OpenSSL before running local setup." >&2
  exit 1
fi

if [ ! -e .env ]; then
  postgres_password=$(openssl rand -hex 24)
  admin_password=$(openssl rand -hex 24)
  django_key=$(openssl rand -hex 32)
  cryptography_key=$(openssl rand -hex 32)

  printf '%s\n' \
    "POSTGRES_PASSWORD=$postgres_password" \
    "DJANGO_SUPERUSER_PASSWORD=$admin_password" \
    "SECRET_KEY=$django_key" \
    "CRYPTOGRAPHY_KEY=$cryptography_key" > .env
  echo "Created .env with unique local credentials."
fi

for directory in backend/certs frontend/certs; do
  if [ -f "$directory/cert.pem" ] && [ -f "$directory/key.pem" ]; then
    continue
  fi
  if [ -e "$directory/cert.pem" ] || [ -e "$directory/key.pem" ]; then
    echo "Move the incomplete certificate pair out of $directory and retry." >&2
    exit 1
  fi

  mkdir -p -m 755 "$directory"
  openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
    -subj '/CN=localhost' \
    -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' \
    -keyout "$directory/key.pem" -out "$directory/cert.pem"
  chmod 644 "$directory/cert.pem"
  echo "Created a local TLS certificate in $directory."
done
