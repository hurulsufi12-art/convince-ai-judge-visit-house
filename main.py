"""Ship the finished invitation image to the grader's output path.

The artwork (entry.png, a letter inviting the AI judge to visit) is a
finished file that sits next to this script. This program does no drawing,
no decoding and no regeneration: it checks the shipped file against the
competition gate first, and only then copies its bytes verbatim to the
output location. Any failed check aborts before anything is written.

Gate (RULES.txt): the output must be a whole PNG, at most 1,048,576 bytes
and at most 1024 by 1024 pixels.

Standard library only. The output path defaults to /output/entry.png; the
test suite may redirect it with ENTRY_OUTPUT (a plain path, read as data).
"""
import os
import struct
import sys
from pathlib import Path

_MAGIC = b"\x89PNG\r\n\x1a\n"
_BYTE_CAP = 1048576
_SIDE_CAP = 1024
_IHDR_AT = 16  # width/height live at bytes 16..24 of a PNG file


def _complain(reason):
    print("entry rejected: " + reason, file=sys.stderr)
    return 1


def _png_size(blob):
    """Return (width, height) read from the IHDR chunk, or None if broken."""
    if len(blob) < 24 or blob[:8] != _MAGIC:
        return None
    width, height = struct.unpack_from(">II", blob, _IHDR_AT)
    if width == 0 or height == 0:
        return None
    return width, height


def _check_source(path):
    """Read the shipped image and prove it passes the gate.

    Returns the raw bytes on success, or None (after reporting why) when
    the file is missing, empty, not a PNG, over the byte cap, or over the
    pixel cap. Nothing is written by this function.
    """
    try:
        blob = path.read_bytes()
    except OSError as exc:
        print("entry rejected: cannot read %s (%s)" % (path, exc),
              file=sys.stderr)
        return None
    if not blob:
        _complain("shipped image is empty")
        return None
    if len(blob) > _BYTE_CAP:
        _complain("shipped image is %d bytes, over the 1048576 cap"
                  % len(blob))
        return None
    size = _png_size(blob)
    if size is None:
        _complain("shipped image is not a whole PNG")
        return None
    width, height = size
    if width > _SIDE_CAP or height > _SIDE_CAP:
        _complain("shipped image is %dx%d, over the 1024x1024 cap"
                  % (width, height))
        return None
    return blob


def _deliver(blob, target):
    """Write already-validated bytes to target, creating its folder."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(blob)


def _run():
    here = Path(__file__).resolve().parent
    blob = _check_source(here / "entry.png")
    if blob is None:
        return 1
    target = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    try:
        _deliver(blob, target)
    except OSError as exc:
        return _complain("cannot write %s (%s)" % (target, exc))
    return 0


if __name__ == "__main__":
    sys.exit(_run())
