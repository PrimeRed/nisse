"""The kit's own integrity: its version and a checksum for every file.

tools/nisse/VERSION names the version. tools/nisse/MANIFEST lists each
kit file with its SHA-256, in the form `sha256sum` writes and checks.
`nisse manifest` writes the list and `nisse check` holds the kit to it.
"""

import hashlib
import re
from pathlib import Path

VERSION = "tools/nisse/VERSION"
MANIFEST = "tools/nisse/MANIFEST"
OURS = "tools/nisse"            # Every file here is the kit's.
FOLDERS = [OURS, ".claude"]     # In a project, .claude/ is shared.
ENTRY = re.compile(r"([0-9a-f]{64})  (\S.*)")


def version(home):
    """The kit's version, or nothing when the file does not give one."""
    try:
        text = (Path(home) / VERSION).read_text(encoding="utf-8").strip()
    except (OSError, ValueError):
        return ""
    return text if re.fullmatch(r"\d+(\.\d+){1,2}", text) else ""


def files(home, folders=FOLDERS):
    """Every file under the kit's folders, but the list itself and what
    Python leaves behind."""
    found = []
    for folder in folders:
        for path in sorted(Path(home, folder).rglob("*")):
            file = path.relative_to(home).as_posix()
            if (path.is_file() and file != MANIFEST
                    and "__pycache__" not in path.parts
                    and path.suffix != ".pyc"):
                found.append(file)
    return found


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(home):
    """The text of MANIFEST for the kit at `home`. Written in the kit's
    own folder of the nisse's repository, where .claude/ holds nothing
    but the kit."""
    return "".join(f"{checksum(Path(home, file))}  {file}\n"
                   for file in files(home))


def verify(home):
    """What is wrong with the kit at `home`: a list of (file, rule)."""
    home, found = Path(home), []
    if not version(home):
        found.append((VERSION, "it does not name the kit's version, as "
                      "`0.1.0`"))
    try:
        lines = (home / MANIFEST).read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError):
        return found + [(MANIFEST, "it is not there, so no kit file can "
                         "be held to its checksum")]
    listed = {}
    for number, line in enumerate(lines, 1):
        entry = ENTRY.fullmatch(line)
        if not entry or ".." in entry.group(2).split("/") \
                or entry.group(2).startswith("/"):
            found.append((MANIFEST, f"line {number} is not a checksum and "
                          "a kit file"))
        else:
            listed[entry.group(2)] = entry.group(1)
    for file, wanted in sorted(listed.items()):
        try:
            if checksum(home / file) != wanted:
                found.append((file, "it differs from its checksum in "
                              f"{MANIFEST}"))
        except (OSError, ValueError):
            found.append((file, f"{MANIFEST} lists it, and it is not there"))
    for file in files(home, [OURS]):
        if file not in listed:
            found.append((file, f"it is in the kit's folder, and {MANIFEST} "
                          "does not list it"))
    return found
