#!/bin/sh
# Behavior check: the candidate's output must equal the reference's, byte for byte.
# usage: check.sh CHUNK SKIP
set -eu
cd "$(dirname "$0")"
want="$(python3 toy.py)"
got="$(python3 toy.py --chunk "$1" --skip "$2")"
[ "$want" = "$got" ]
