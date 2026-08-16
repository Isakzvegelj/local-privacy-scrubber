#!/bin/sh
# Run the privacy scrubber strictly offline after the model is cached.
set -eu
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
exec .venv/bin/python scrub.py "$@"
