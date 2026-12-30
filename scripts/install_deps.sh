#!/usr/bin/env bash
# install_deps.sh - Installa i prerequisiti di sistema (Linux/Ubuntu) per
# eseguire RNS Manager / RNS Messenger da sorgente e/o ricompilare i .run.
set -euo pipefail

if ! command -v apt-get >/dev/null 2>&1; then
    echo "Questo script supporta solo distribuzioni basate su apt (Ubuntu/Debian)." >&2
    exit 1
fi

APT_PACKAGES=(
    python3-dev
    python3-venv
    python3-pip
    pkg-config
    build-essential
    libgirepository1.0-dev
    libgtk-3-dev
    libcairo2-dev
    gobject-introspection
    gir1.2-webkit2-4.1
    ffmpeg
)

sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y "${APT_PACKAGES[@]}"

echo
echo "Prerequisiti di sistema installati."
echo "Ora puoi creare la venv e installare i requirements:"
echo "  python3 -m venv .venv"
echo "  .venv/bin/pip install -r messenger/requirements.txt"
