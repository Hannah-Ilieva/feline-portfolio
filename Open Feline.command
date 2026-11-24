#!/bin/bash
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
  printf '%s\n' 'Python 3 is required to open Feline. Install Python 3, then open this file again.'
  read -r -p 'Press Return to close.'
  exit 1
fi
python3 preview.py
