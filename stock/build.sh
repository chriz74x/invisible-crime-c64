#!/bin/sh
# Versione C64 + 1541. Requisiti: acme, python3 con py65, c1541 (VICE).
set -eu
cd "$(dirname "$0")"
python3 strumenti/costruisci.py stock
python3 verifica/controlla.py
python3 verifica/confronta.py
