# Priva Desktop MVP

This directory contains an experimental native macOS SwiftUI shell around the
Priva CLI. The CLI remains the privacy engine and remains usable independently.

## Run locally

Install the CLI first from the project root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install '.[model]'
```

Make the CLI available to GUI-launched processes, or provide an explicit path:

```bash
export PATH="$PWD/.venv/bin:$PATH"
# Optional when launching from Finder/Xcode:
export PRIVA_CLI_PATH="$PWD/.venv/bin/local-privacy-scrubber"
```

Then run the SwiftUI app:

```bash
cd macos
swift run
```

Or use the project launcher from the repository root:

```bash
./macos/run-priva.sh
```

The MVP supports:

- Pasting text and scrubbing it locally.
- Opening a PDF or text file.
- Deterministic mode through `--no-model`.
- Copying the displayed scrubbed output from the text editor.

The app shows a reminder to review the result before sharing. Priva can create
false redactions and can miss sensitive information; it is a risk-reduction
tool, not a guarantee of anonymization.

This is a development shell, not yet a signed/distributed commercial app. The
next product work is a real review interface, OCR, batch processing, installer,
signing/notarization, and a clear model download status. Do not market this
MVP as a compliance product.
