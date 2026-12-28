#!/bin/sh
# One search round: place, route and score for SECS seconds, starting from the given placements.
# Usage: ./search.sh OUTDIR WIDTH HEIGHT SECS placement.txt...
set -e
cd "$(dirname "$0")"
kicad-cli sch export netlist --format kicadxml -o netlist.xml ../../MSPM0.kicad_sch >/dev/null
python3 extract.py
[ place -nt place.cpp ] || g++ -O3 -march=native -o place place.cpp
[ route -nt route.cpp ] || g++ -O3 -march=native -o route route.cpp
EXC="${EXC:-20}" python3 evolve.py "$@"
