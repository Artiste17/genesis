#!/bin/sh
set -eu
cd -- "$(dirname -- "$0")"
exec python3 test_pdf_names.py
