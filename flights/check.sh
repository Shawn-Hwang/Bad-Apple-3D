#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p review
export BLENDER_USER_CONFIG="$PWD/.cache/blender"
exec nice -n 15 .tools/blender -b -t 2 project/0532_overture_03_Night_flight.blend --python-exit-code 1 -P src/flight_contacts.py
