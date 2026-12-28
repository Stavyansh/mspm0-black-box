#!/bin/bash
# Makes the 3D pictures in images/ with KiCad's own raytracer: tools/render.sh [output folder] [width]
# Uses the colours and lights in render-config/, so your own 3D viewer settings are not touched. The board file is only read.
set -e
here=$(cd "$(dirname "$0")" && pwd); out=${1:-$here/../images}; w=${2:-1800}
mkdir -p "$out"; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; cp -r "$here/render-config" "$t/cfg"
shot(){ n=$1 h=$2; shift 2; KICAD_CONFIG_HOME="$t/cfg" kicad-cli pcb render --background opaque --quality user "$@" \
  -w $w -h $h -o "$out/$n.png" "$here/../MSPM0.kicad_pcb" >"$t/$n.log" 2>&1 || { cat "$t/$n.log"; exit 1; }; }
tilted="--perspective --light-side 0.7 --light-side-elevation 22 --light-top 0.12 --light-bottom 0.12 --light-camera 0.12"
flat="--light-side 0.45 --light-side-elevation 62 --light-top 0 --light-bottom 0 --light-camera 0"
shot board $((w*2/3)) --side top --rotate -36,0,18 --zoom 0.86 $tilted & a=$!
shot top $((w*7/10)) --side top --zoom 0.9 $flat & b=$!
shot bottom $((w*7/10)) --side bottom --zoom 0.9 $flat & c=$!
wait $a; wait $b; wait $c
