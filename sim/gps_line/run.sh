#!/bin/sh
# Field-solver check of the GPS antenna line. Needs Docker and the gerber2ems image:
#   git clone https://github.com/antmicro/gerber2ems && cd gerber2ems && git checkout 61136c9 && docker build -t gerber2ems .
# Usage: ./run.sh            runs all five cases into runs/, then writes results.md and results.png
set -e
cd "$(dirname "$0")"
IMAGE="${IMAGE:-gerber2ems}"
one() { # name er thickness mesh
    mkdir -p "runs/$1"
    python3 slice.py "runs/$1" "$2" "$3"
    python3 settings.py "runs/$1" "$4"
    docker run --rm -v "$PWD/runs/$1:/w" -w /w "$IMAGE" -a >"runs/$1.log" 2>&1
}
one er4.4_h1.6 4.4 1.6 normal
one er4.4_h1.6_fine 4.4 1.6 fine
one er4.2_h1.6 4.2 1.6 normal
one er4.6_h1.6 4.6 1.6 normal
one er4.4_h1.5 4.4 1.5 normal
python3 summary.py
