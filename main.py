"""Write and verify the one-sentence umbrella excuse for make.fun."""

import hashlib, os, sys
from pathlib import Path

EXCUSE_LINE = (
    "That bus-stop gust was doing 40 kph and you held me like a cocktail umbrella; "
    "I flipped inside out to spare us both the embarrassment."
)
EXACT_BYTES = 134
EXACT_SHA256 = "8d3872423d0e8eabda8653c8a357250e4964848800f559526a3bf830d9439daa"


def target_path() -> Path:
    """Resolve $MAKEFUN_OUTPUT_DIR/entry.txt or /output/entry.txt."""
    d = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return (Path(d) if d else Path("/output")) / "entry.txt"


def check_gate(s: str) -> None:
    if not s or s.strip() != s or "\n" in s or "\r" in s or len(s.splitlines()) != 1 or not (1 <= len(s) <= 200):
        raise ValueError("gate failed")


def check_bytes(b: bytes) -> None:
    if b.endswith((b"\n", b"\r")) or len(b) != EXACT_BYTES or hashlib.sha256(b).hexdigest() != EXACT_SHA256:
        raise ValueError("hash mismatch")


def encode_entry(text: str) -> bytes:
    """Validate gate bounds and encode strictly to UTF-8 bytes."""
    check_gate(text)
    raw = text.encode("utf-8")
    check_bytes(raw)
    return raw


def verify_disk(dest: Path, expected: bytes) -> None:
    """Re-read target and verify bytes, no newline, and gate."""
    got = dest.read_bytes()
    if got != expected:
        raise ValueError("disk mismatch")
    check_bytes(got)
    check_gate(got.decode("utf-8"))


def main() -> int:
    try:
        dest = target_path()
        raw = encode_entry(EXCUSE_LINE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        verify_disk(dest, raw)
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"ok: {dest} ({len(raw)}B, sha256={EXACT_SHA256})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
