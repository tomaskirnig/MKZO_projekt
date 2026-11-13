#!/usr/bin/env bash
set -e

echo "=== Inicializace databáze Kamailio ==="
docker compose up -d --build --wait mariadb

echo "=== Databáze byla úspěšně vytvořena! ==="
