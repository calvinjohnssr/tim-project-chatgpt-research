#!/usr/bin/env bash
# TIM-Research post-create. Idempotent. Writes only inside this workspace/venv.
set -euo pipefail
python3 -m venv .venv 2>/dev/null || true
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install numpy scipy sympy pandas matplotlib astropy pytest pyyaml requests
# Optional heavy stage (run only when a task needs it; builds can be long):
# pip install camb cobaya  # CLASS via classy where a wheel exists for the platform
mkdir -p checkpoints logs
python3 -c "import numpy,scipy,sympy; print('tim stack',numpy.__version__,scipy.__version__,sympy.__version__)"
echo "TIM-Research post-create OK $(date -u +%FT%TZ)" | tee -a logs/post-create.log
