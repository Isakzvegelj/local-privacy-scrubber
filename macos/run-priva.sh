#!/bin/zsh
# Launch the experimental Priva desktop MVP from a repository checkout.
set -eu

SCRIPT_DIR="${0:A:h}"
ROOT_DIR="${SCRIPT_DIR:h}"
CLI_PATH="${PRIVA_CLI_PATH:-$ROOT_DIR/.venv/bin/local-privacy-scrubber}"

if [[ ! -x "$CLI_PATH" ]]; then
  print -u2 "Priva CLI not found at $CLI_PATH"
  print -u2 "Install it first: python3 -m venv .venv && .venv/bin/python -m pip install ."
  exit 1
fi

export PRIVA_CLI_PATH="$CLI_PATH"
cd "$SCRIPT_DIR"
exec swift run