"""Utilidades para que la salida por consola funcione en cualquier sistema."""

import sys


def configurar_salida_utf8():
    """Reconfigura stdout y stderr a UTF-8 si usan otra codificación.

    En Windows, con la salida redirigida, Python usa la página de códigos
    del sistema (por ejemplo cp1252), que no tiene emojis; con LANG=C o
    PYTHONIOENCODING=ascii tampoco hay tildes. Sin esto, print() lanza
    UnicodeEncodeError.
    """
    for stream in (sys.stdout, sys.stderr):
        encoding = (getattr(stream, "encoding", None) or "").lower()
        if encoding.replace("-", "") == "utf8":
            continue
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
