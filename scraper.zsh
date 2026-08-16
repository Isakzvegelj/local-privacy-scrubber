#!/bin/zsh
# Interactive local privacy scrubber: accept a dragged file or pasted text.
set -eu

SCRIPT_DIR="${0:A:h}"

printf 'Drag a PDF/text file here and press Enter, or paste text and press Enter:\n> '
IFS= read -r first_line || true
# Terminal may insert quotes or backslash-escape spaces when a file is dragged in.
candidate="${(Q)first_line}"
[[ "$candidate" == file://* ]] && candidate="${candidate#file://}"
[[ "$candidate" == ~/* ]] && candidate="$HOME/${candidate#~/}"

cleanup_input() {
  [[ -n "${temporary_input:-}" ]] && rm -f -- "$temporary_input"
}
trap cleanup_input EXIT

if [[ -n "$candidate" && -f "$candidate" ]]; then
  input="$candidate"
  filename="${input:t}"
  stem="${filename%.*}"
  input_mode='file'
else
  if [[ -z "$first_line" ]]; then
    print -u2 'No file or text was provided.'
    exit 1
  fi
  text="$first_line"$'\n'
  # Collect additional lines already supplied by a multiline paste. A short
  # timeout lets a single-line paste continue without requiring Ctrl-D.
  while IFS= read -r -t 0.2 line; do
    text+="$line"$'\n'
  done
  temporary_input="$(mktemp "${TMPDIR:-/tmp}/scraper-pasted.XXXXXX.txt")"
  print -rn -- "$text" > "$temporary_input"
  input="$temporary_input"
  stem='pasted-text'
  input_mode='text'
fi

stamp="$(date +%Y%m%d-%H%M%S)"
default_output="$HOME/Downloads/${stem}.scrubbed-${stamp}.txt"
mkdir -p "$HOME/Downloads"
if [[ "$input_mode" == 'file' ]]; then
  printf 'Save cleaned text as [%s]:\n> ' "$default_output"
  read -r output || true
  output="${(Q)output}"
  [[ "$output" == ~/* ]] && output="$HOME/${output#~/}"
  [[ -z "$output" ]] && output="$default_output"
else
  output="$default_output"
  printf 'Pasted text received. Saving to %s\n' "$output"
fi

if [[ -e "$output" ]]; then
  print -u2 "Refusing to overwrite existing file: $output"
  exit 1
fi

printf '\nScrubbing locally and offline...\n'
"$SCRIPT_DIR/scrub-local-offline.sh" "$input" -o "$output"
printf '\nDone. Review this before sending it to cloud AI:\n%s\n%s\n' "$output" "$output.json"
if [[ "$input_mode" == 'text' ]]; then
  printf '\n----- SCRUBBED TEXT (copy this reply) -----\n'
  cat "$output"
  printf '\n----- END SCRUBBED TEXT -----\n'
fi
if command -v open >/dev/null 2>&1; then
  open -a TextEdit "$output" >/dev/null 2>&1 || open -R "$output" >/dev/null 2>&1 || true
fi
