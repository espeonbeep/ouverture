#!/bin/sh
# Start without installing (needs PyQt6 with SVG, and Stockfish for the coach)
cd "$(dirname "$0")" && exec python3 -m ouverture "$@"
