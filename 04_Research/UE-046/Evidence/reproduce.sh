set -eu
export OPENBLAS_NUM_THREADS=1
for name in simulate extended assess report pairs plot; do python "$name.py"; done
