#!/usr/bin/env python3
"""Keep the phone number out of the CV that the website publishes (used by scripts/cv.sh).

  scripts/cv_phone.py remove <folder>   take it out of the .tex files in a copy of the CV project
  scripts/cv_phone.py check <pdf>       fail if the finished PDF still shows one

The logs are public, so no number and no other text of the CV is printed.
"""
import re
import sys
import zlib
from pathlib import Path


def fail(message):
    print(f"::error::{message}")
    sys.exit(1)


def phone_number(gap):
    """Matches a number with a plus sign, or 3, 3 and 4 digits as in (906) 555-0100."""
    return rf"(?:\+(?:{gap}\d){{8,15}}|(?<!\d)\(?\d{{3}}{gap}\d{{3}}{gap}\d{{4}})(?!\d)"


def remove(folder):
    phone = r"(?:\\href{tel:[^{}]*}{[^{}]*}|" + phone_number(r"(?:[\s~().{}/-]|\\[,;:! ])*") + ")"
    for file in Path(folder).rglob("*.tex"):
        source = file.read_bytes().decode("latin-1")  # keeps every byte, whatever the encoding
        # \sep prints the dot between two contact details, so one of them goes too
        cleaned = re.sub(rf"\s*\\sep\s*{phone}|{phone}\s*\\sep\s*|{phone}", "", source)
        if cleaned != source:
            file.write_bytes(cleaned.encode("latin-1"))


def check(pdf):
    """Reads the text as pdfLaTeX stores it: compressed, with moves instead of spaces, and dashes as codes 21 and 22."""
    data = Path(pdf).read_bytes()
    text = []
    links = [data]  # where addresses such as (tel:...) can be
    for stream in re.findall(rb"stream\r?\n(.*?)endstream", data, re.DOTALL):
        try:
            stream = zlib.decompressobj().decompress(stream)
        except zlib.error:
            pass  # not compressed
        links.append(stream)
        if b"BT" in stream:
            # Strings, and the moves that stand for spaces: 0.1 em or more to the right, or to another line
            for part in re.findall(rb"\((?:[^()\\]|\\.)*\)|(?<=[\[)])-\d{3}|\bT[dDm]\b|T\*", stream, re.DOTALL):
                is_text = part.startswith(b"(")
                text.append(re.sub(rb"\\([()\\])", rb"\1", part[1:-1]) if is_text else b" ")
    text = re.sub(rb"\\(\d{3})", lambda code: bytes([int(code[1], 8) % 256]), b"".join(text)).decode("latin-1")

    if not re.search(r"(?:19|20)\d\d", text):
        fail("The text of the finished CV could not be read, so it could not be checked for a phone number.")
    if re.search(phone_number(r"[\s().\x01\x15\x16/-]*"), text) or any(b"(tel:" in part for part in links):
        fail("The finished CV shows a phone number that scripts/cv_phone.py did not recognize in the LaTeX source.")


if __name__ == "__main__":
    commands = {"remove": remove, "check": check}
    if len(sys.argv) != 3 or sys.argv[1] not in commands:
        fail("Usage: scripts/cv_phone.py remove <folder> | check <pdf>")
    commands[sys.argv[1]](sys.argv[2])
