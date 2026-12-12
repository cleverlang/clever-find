#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p out
compiler=${CLEVER:-clever}
case "${1:-portable}" in
  portable) "$compiler" c src/main.clvr --exe -o out/cleverfind ;;
  direct)
    temp=$(mktemp -d)
    trap 'rm -rf "$temp"' EXIT
    cp -R clever.toml src "$temp/"
    cp adapters/direct.clvr.in "$temp/src/io.clvr"
    "$compiler" c "$temp/src/main.clvr" --exe -o out/cleverfind-direct
    ;;
  *) echo 'usage: sh build.sh [portable|direct]' >&2; exit 2 ;;
esac
