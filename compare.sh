#!/bin/bash
# Same master, reference and orbit for both languages. An optional ZH or EN selects one.
set -eu
cd "$(dirname "$0")"
exec nice -n 14 python3 -u showcase/screen.py "$@"
