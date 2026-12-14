#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
unset LD_PRELOAD LD_LIBRARY_PATH
python3 verify_integrity.py
python3 - <<'PY'
import platform,struct,sys
if platform.machine()!='armv7l' or struct.calcsize('P')!=4 or sys.version_info[:2]!=(3,13):
    raise SystemExit('Requires armv7l, 32-bit CPython 3.13; do not install into another ABI')
import numpy,flatbuffers,packaging
print('Native ABI and apt dependencies: OK')
PY
target_venv="${1:-$HOME/.venvs/onnxruntime-rpi2-cp313}"
if [ -e "$target_venv" ]; then
    echo "Choose a fresh venv path; destination already exists: $target_venv" >&2
    exit 2
fi
python3 -m venv --system-site-packages "$target_venv"
"$target_venv/bin/python" -m pip install --no-index --find-links=dist --only-binary=:all: --no-deps --require-hashes -r requirements.lock
"$target_venv/bin/python" -m pip check
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$target_venv/bin/python" -I -X faulthandler smoke_test.py --output native-smoke-result.json
echo "Installed and smoke-tested: $target_venv"
