#!/usr/bin/env bash
# Egyszeri telepítés Macen/Linuxon:  bash setup.sh
set -e
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "Kész. Legközelebb elég ennyi:  source .venv/bin/activate"
