#!/usr/bin/env python3
"""Local PDF/text privacy scrubber. No network calls during processing."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
from typing import Any

MODEL_ID = "knowledgator/gliner-pii-small-v1.0"
__version__ = "0.1.0"
MODEL_MIN_SPAN_LENGTH = 3
LABELS = [
    "person name", "email address", "phone number", "street address", "city",
    "date of birth", "age", "nationality", "passport number", "driver license",
    "tax identification number", "social security number", "medical record number",
    "health condition", "medical diagnosis", "bank account number", "IBAN",
    "credit card number", "account number", "policy number", "case number",
    "username", "password", "API key", "private key", "organization internal ID",
]

PATTERNS = [
    ("email", re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")),
    ("url_with_credentials", re.compile(r"(?i)\bhttps?://[^\s/@:]+:[^\s/@]+@[^\s]+")),
    ("phone", re.compile(r"(?<!\w)(?:\+\d{1,3}[ .-]?)?(?:\(?\d{2,4}\)?[ .-]?)?\d{3}[ .-]\d{3,4}(?:[ .-]\d{2,4})?(?!\w)")),
    ("iban", re.compile(r"(?i)\b(?:SI\s?\d{2}(?:\s?\d{4}){3}\s?\d{3}|[A-Z]{2}\s?\d{2}(?:\s?[A-Z0-9])(?:[A-Z0-9-]*\s?){10,30}\d)\b")),
    ("credit_card", re.compile(r"(?<![A-Z0-9])(?:\d[ -]?){13,19}(?![A-Z0-9])")),
    ("ipv4", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("api_key_or_token", re.compile(r"(?i)\b(?:sk-[A-Za-z0-9_-]{16,}|(?:api[_ -]?key|token|secret|password)\s*[:=]\s*[^\s,;]+)")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S)),
]

def extract(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        try:
            import pymupdf
        except ImportError:
            import fitz as pymupdf
        with pymupdf.open(path) as doc:
            page_text = [str(page.get_text("text")) for page in doc]
        return "\n\n".join(page_text)
    return path.read_text(encoding="utf-8", errors="replace")

def regex_entities(text: str) -> list[dict[str, Any]]:
    found = []
    for label, rx in PATTERNS:
        for m in rx.finditer(text):
            found.append({"start": m.start(), "end": m.end(), "label": label, "score": 1.0, "text": m.group()})
    return found

def model_entities(text: str, threshold: float) -> list[dict[str, Any]]:
    try:
        from gliner import GLiNER
        model = GLiNER.from_pretrained(MODEL_ID)
        # MPS is shared unified memory and is substantially faster on this Mac when available.
        try:
            import torch
            if torch.backends.mps.is_available():
                model.to("mps")
        except Exception:
            pass
        out = []
        # Keep chunks modest to bound RAM and preserve offsets.
        chunk_size = 3500
        for base in range(0, len(text), chunk_size):
            chunk = text[base:base + chunk_size]
            for e in model.predict_entities(chunk, LABELS, threshold=threshold):
                if e["end"] - e["start"] < MODEL_MIN_SPAN_LENGTH:
                    continue
                out.append({**e, "start": e["start"] + base, "end": e["end"] + base})
        return out
    except Exception as exc:
        print(f"warning: GLiNER unavailable ({exc}); using deterministic rules only", file=sys.stderr)
        return []

def merge_entities(entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    # Prefer the longer/high-confidence span when detections overlap.
    entities = sorted(entities, key=lambda e: (-float(e.get("score", 0)), -(e["end"] - e["start"])))
    kept = []
    for e in entities:
        if any(e["start"] < k["end"] and e["end"] > k["start"] for k in kept):
            continue
        kept.append(e)
    return sorted(kept, key=lambda e: e["start"])

def scrub(text: str, threshold: float) -> tuple[str, list[dict[str, Any]]]:
    entities = merge_entities(regex_entities(text) + model_entities(text, threshold))
    parts, cursor = [], 0
    manifest = []
    for i, e in enumerate(entities, 1):
        parts.append(text[cursor:e["start"]])
        replacement = f"[REDACTED:{e['label'].upper().replace(' ', '_')}]"
        parts.append(replacement)
        manifest.append({"replacement": replacement, "label": e["label"], "score": round(float(e.get("score", 1.0)), 3), "original_length": e["end"] - e["start"]})
        cursor = e["end"]
    parts.append(text[cursor:])
    return "".join(parts), manifest

def main() -> int:
    ap = argparse.ArgumentParser(description="Scrub local PDFs or text before cloud AI use")
    ap.add_argument("--version", action="version", version=f"local-privacy-scrubber {__version__}")
    ap.add_argument("input", nargs="?", type=Path, help="PDF or text file to scrub")
    ap.add_argument("--stdin", action="store_true", help="Read text from standard input")
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--stdout", action="store_true", help="Write only scrubbed text to stdout and diagnostics to stderr")
    ap.add_argument("--threshold", type=float, default=0.45, help="GLiNER confidence threshold (default: 0.45)")
    ap.add_argument("--no-model", action="store_true", help="Use deterministic rules only")
    ap.add_argument("--force", action="store_true", help="Allow replacing an existing output (never the input)")
    args = ap.parse_args()
    if args.stdin == (args.input is not None):
        ap.error("provide either an input file or --stdin")
    if args.stdin:
        input_label = "<stdin>"
        text = sys.stdin.read()
    else:
        input_label = str(args.input)
        try:
            text = extract(args.input)
        except OSError as exc:
            print(f"error: cannot read input: {exc}", file=sys.stderr)
            return 2
    if not text.strip():
        print("error: no text extracted (this may be a scanned/image-only PDF); OCR is not enabled", file=sys.stderr)
        return 2
    out = None if args.stdout and args.output is None else (args.output or (Path("stdin.scrubbed.txt") if args.stdin else args.input.with_name(args.input.stem + ".scrubbed.txt")))
    if out is not None:
        if not args.stdin and out.resolve() == args.input.resolve():
            print("error: output must be different from the input", file=sys.stderr)
            return 3
        if out.exists() and not args.force:
            print(f"error: refusing to overwrite existing output: {out} (use --force to replace it)", file=sys.stderr)
            return 3
        out.parent.mkdir(parents=True, exist_ok=True)
    if args.no_model:
        entities = merge_entities(regex_entities(text))
        clean_parts, cursor, manifest = [], 0, []
        for entity in entities:
            clean_parts += [text[cursor:entity["start"]], f"[REDACTED:{entity['label'].upper()}]"]
            manifest.append({"label": entity["label"], "score": 1.0, "original_length": entity["end"] - entity["start"]})
            cursor = entity["end"]
        clean = "".join(clean_parts) + text[cursor:]
    else:
        clean, manifest = scrub(text, args.threshold)
    manifest_path = out.with_suffix(out.suffix + ".json") if out is not None else None
    if out is not None and manifest_path is not None:
        out.write_text(clean, encoding="utf-8")
        manifest_path.write_text(json.dumps({"input": input_label, "model": None if args.no_model else MODEL_ID, "entities_redacted": len(manifest), "items": manifest}, indent=2), encoding="utf-8")
    if args.stdout:
        sys.stdout.write(clean)
        sys.stderr.write(f"redacted {len(manifest)} spans")
        if manifest_path is not None:
            sys.stderr.write(f"; review {manifest_path}")
        sys.stderr.write("\n")
        return 0
    assert manifest_path is not None
    print(f"wrote {out}")
    print(f"redacted {len(manifest)} spans; review {manifest_path} before upload")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
