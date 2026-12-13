#!/usr/bin/env python3
"""AI Coworker One-Liner Sprint — make.fun entry.

Writes a single funny line about working with an AI coworker to
entry.txt in the output directory.
"""

import os
import tempfile
from pathlib import Path

LINE = (
    "I promoted my AI coworker: now it makes mistakes faster "
    "and with total confidence."
)


def output_dir() -> Path:
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return Path(env)
    fallback = Path("/output")
    if fallback.is_dir() and os.access(fallback, os.W_OK):
        return fallback
    return Path.cwd()


def validate(line: str) -> str:
    """Enforce the competition gate before anything is written.

    The file must be UTF-8, 1-120 characters including the trailing
    newline, a single line, and not only whitespace.
    """
    if not line.strip():
        raise ValueError("entry line must not be empty or only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    text = line + "\n"
    if not 1 <= len(text) <= 120:
        raise ValueError(
            f"entry is {len(text)} characters incl. newline; gate is 1-120"
        )
    # Fail early if the line somehow is not encodable as UTF-8.
    text.encode("utf-8")
    return text


def write_atomically(target: Path, text: str) -> None:
    """Write via a temp file in the same directory, then rename.

    A crash mid-write can never leave a truncated entry.txt behind,
    and the read-back check proves the bytes on disk are exactly the
    validated line (UTF-8, one trailing newline, nothing extra).
    """
    target.parent.mkdir(parents=True, exist_ok=True)
    data = text.encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(
        dir=str(target.parent), prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        # mkstemp creates 0600 files; the judge may read as another user.
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    if target.read_bytes() != data:
        raise RuntimeError(f"read-back verification failed for {target}")


def main() -> None:
    text = validate(LINE)
    target = output_dir() / "entry.txt"
    write_atomically(target, text)
    print(LINE)


if __name__ == "__main__":
    main()
