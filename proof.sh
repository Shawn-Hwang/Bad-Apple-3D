#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p output .cache/log review notes
nice -n 15 python3 -u showcase/batch.py "$@"
nice -n 15 python3 -u src/proof.py
