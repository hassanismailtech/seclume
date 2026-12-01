#!/bin/sh
set -eu
verify_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
exec uv run --project "$verify_root/backend" python "$verify_root/scripts/local_verify.py" "$@"
