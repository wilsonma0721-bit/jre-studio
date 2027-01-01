#!/bin/zsh
set -eu
cd "$(dirname "$0")"
python3 "工具/crawler.py" "$@"
