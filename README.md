# Priva

Priva prepares PDFs and text for cloud AI by detecting and replacing common personal,
financial, medical, credential, and network-sensitive data locally.

Protect sensitive documents before they reach AI.

The tool writes a scrubbed text file and a JSON review manifest. It never
overwrites the input document, and the source document is not uploaded by this
code. Review every result manually: automated redaction is a risk-reduction
tool, not a guarantee of anonymization.

Overlapping detections share one placeholder that covers the full detected
range. The manifest records its length and the label of the highest-confidence
detection, using the longer detection when confidence is equal.

## Features

- PDF text extraction with PyMuPDF.
- Deterministic detection for common emails, phone numbers, IBANs, card
  numbers, credential-bearing URLs, API tokens, IP addresses, and private keys.
- Optional local GLiNER PII detection for names, addresses, health data,
  account identifiers, and related entities.
- Text-file and standard-input support.
- `--stdout` mode for piping scrubbed text into another local application.
- Interactive drag-and-drop or paste workflow with the `scraper.zsh` wrapper.
- Experimental native macOS SwiftUI desktop shell in `macos/`.
- JSON manifest showing what categories were redacted without retaining the
  original sensitive values.

This repository currently targets the Priva `0.1.0` public release: a local,
review-required preprocessing tool rather than a complete anonymization or
compliance product.

The public repository is the open-source Priva core. Future product editions
can build on the same engine:

- **Priva Core** — open-source local CLI.
- **Priva Pro** — polished desktop workflow with OCR, review, and batch tools.
- **Priva Teams** — managed policies, deployment, and support for organizations.

## Requirements and setup

- Python 3.10 or newer.
- macOS, Linux, or another POSIX environment for the optional interactive
  `scraper.zsh` wrapper. The Python CLI is the portable core.

Create an isolated environment and install the project:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
```

This installs the portable CLI and deterministic PDF/text support. To also
install the optional local GLiNER model runtime:

```bash
.venv/bin/python -m pip install '.[model]'
```

The first model-enabled run may download the configured GLiNER model from
Hugging Face. Later model-enabled processing can run locally if the model is
cached. `--no-model` uses only deterministic rules and does not need the model.
Check the current licenses of all dependencies and the model before commercial
use; this project does not grant rights to third-party models.

## Recommended hardware

The Python CLI is CPU-compatible and does not require a dedicated GPU.

| Use case | Practical recommendation |
| --- | --- |
| Deterministic-only mode (`--no-model`) | 2+ CPU cores and 4 GB RAM |
| Normal local model use | 4+ modern CPU cores and 8 GB RAM |
| Comfortable model use and long documents | 4–8 CPU cores and 16 GB RAM |
| GPU | Optional; Apple Silicon can use MPS when PyTorch supports it, but CPU fallback works |
| Storage | Keep several GB free for the virtual environment, model cache, and temporary outputs |

An ordinary recent laptop is sufficient. More RAM helps when processing long
documents or running the model alongside other applications. On an 8 GB
machine, close memory-heavy applications and prefer `--no-model` for the
lightest workflow. A dedicated NVIDIA GPU is not required.

## Command-line usage

```bash
# Scrub a PDF or text file; output defaults beside the input.
.venv/bin/python scrub.py document.pdf
.venv/bin/python scrub.py notes.txt -o /tmp/notes-for-cloud.txt

# Fully local deterministic mode without the GLiNER model.
.venv/bin/python scrub.py document.pdf --no-model

# Show the installed CLI version.
.venv/bin/python scrub.py --version

# Read pasted or piped text from standard input.
printf 'Contact alice@example.com\n' | \
  .venv/bin/python scrub.py --stdin --no-model -o /tmp/clean.txt

# Return only scrubbed text on stdout, with diagnostics on stderr.
printf 'Contact alice@example.com\n' | \
  .venv/bin/python scrub.py --stdin --no-model --stdout
```

For standard input, `--output` is recommended. Without it, the default output
is `stdin.scrubbed.txt` in the current directory. The JSON manifest is written
next to the text output with an additional `.json` suffix.

The scrubbed text and JSON manifest each require a new path by default.
`--force` allows replacing either output. Both paths must point to files
distinct from the input. The model threshold defaults to `0.45`; increase
it to reduce model false positives or lower it to favor recall, then review the
manifest:

```bash
.venv/bin/python scrub.py document.pdf --threshold 0.60
```

## Interactive workflow

From the project directory:

```zsh
./scraper.zsh
```

Then either:

1. Drag a PDF or text file into Terminal and press Enter; or
2. Paste text and press Enter. Multiline pastes are collected automatically;
   a single-line paste also works without any additional key combination.

For pasted text, the wrapper automatically saves a timestamped file in
`~/Downloads` and prints the scrubbed text between clear markers so it can be
copied directly into a reply. For dragged files, it asks for an output path.
The scrubbed text also opens in TextEdit when the `open` command is available.
It calls the local `scrub-local-offline.sh` wrapper and removes its temporary
pasted-text file when finished.

To use the short `scraper` command, add an alias pointing to the checkout:

```zsh
alias scraper="$HOME/path/to/local-privacy-scrubber/scraper.zsh"
```

Reload the shell with `source ~/.zshrc`.

## Scanned PDFs and OCR

Text-only PDFs work directly. Scanned or image-only PDFs need OCR first. One
option is OCRmyPDF, installed separately from this project:

```bash
ocrmypdf scanned.pdf searchable.pdf
.venv/bin/python scrub.py searchable.pdf
```

Do not assume OCR or redaction is perfect; inspect the output and manifest.

## Privacy and threat model

This project is designed to reduce accidental disclosure when preparing a
document for another system. It is not a DLP product, legal compliance tool,
cryptographic eraser, or guarantee that sensitive information was removed.

It can miss unusual names, implied identities, context-dependent secrets,
images, tables, OCR errors, and sensitive facts that do not match its labels.
The JSON manifest records categories and lengths, but users should still review
both the scrubbed text and the original before sharing anything. Keep both files
secure, and do not add real confidential documents, outputs, model caches, or
credentials to a public repository.

The model-enabled path may access the network during first-time model
installation. Document processing itself is intended to be local after the
model is available. Use `--no-model`, offline package/model provisioning, or a
network monitor when a stricter offline boundary is required.

## Development and tests

The test suite uses only synthetic data and Python's standard library:

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile scrub.py
zsh -n scraper.zsh
```

## Project layout

- `scrub.py` — portable command-line implementation.
- `pyproject.toml` — installable package and `local-privacy-scrubber` command.
- `scraper.zsh` — interactive file/paste wrapper.
- `macos/` — experimental native SwiftUI desktop MVP; see `macos/README.md`.
- `scrub-local-offline.sh` — runs the local virtualenv with Hugging Face offline
  mode enabled.
- `tests/` — synthetic regression tests.
- `SECURITY.md` — disclosure and privacy guidance.
- `CHANGELOG.md` — release history.

## License

MIT. See `LICENSE`. Third-party dependencies and model weights retain their
own licenses and terms.
