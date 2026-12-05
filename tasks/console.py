"""Helpers that make console output work on any system."""

import sys


def force_utf8_output():
    """Reconfigure stdout and stderr to UTF-8 when they use another encoding.

    On Windows, with redirected output, Python uses the system code page
    (for example cp1252), which has no emojis; with LANG=C or
    PYTHONIOENCODING=ascii there are no accented letters either. Without
    this, print() raises UnicodeEncodeError.
    """
    for stream in (sys.stdout, sys.stderr):
        encoding = (getattr(stream, "encoding", None) or "").lower()
        if encoding.replace("-", "") == "utf8":
            continue
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
