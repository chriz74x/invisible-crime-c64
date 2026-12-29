#!/bin/sh
# Versione REU (16 MB).
# Requisiti: acme, python3 con py65, c1541 (VICE).
set -e
cd "$(dirname "$0")"
python3 strumenti/costruisci.py reu
python3 verifica/confronta.py
