#!/bin/sh
# Rebuild the final board from final/placement.txt and final/routes.txt into build/, then check it.
# Needs KiCad 10 (kicad-cli and its Python module), numpy and shapely.
set -e
cd "$(dirname "$0")"
mkdir -p build
python3 build_board.py final/placement.txt final/routes.txt build
python3 ../drc.py build
python3 ../verify_routes.py build/MSPM0.kicad_pcb
