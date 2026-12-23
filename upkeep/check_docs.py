"""Fail when Markdown links to a missing file or documents a make target that does not exist."""

import re
import subprocess
import sys
from pathlib import Path

LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s#]+)[^)]*\)")
CODE = re.compile(r"```.*?```|`[^`\n]+`", re.S)
MAKE = re.compile(r"(?:^|[`;&|]|\$ )\s*make((?:[ \t][^\s`;&|#]+)+)", re.M)
TARGET = re.compile(r"^([A-Za-z0-9_.-]+(?:[ \t]+[A-Za-z0-9_.-]+)*)[ \t]*::?(?!=)", re.M)
NAME = re.compile(r"[a-z][a-z0-9_-]*")


def tracked(root: Path) -> list[Path]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True, text=True)
    return [root / name for name in out.stdout.split("\0") if name]


def targets(root: Path, files: list[Path]) -> dict[Path, set[str]]:
    found: dict[Path, set[str]] = {}
    for path in files:
        if path.name == "Makefile" or path.suffix == ".mk":
            names = {n for m in TARGET.finditer(path.read_text()) for n in m.group(1).split()}
            found.setdefault(root if path.suffix == ".mk" else path.parent, set()).update(names)
    return found


def documented(text: str) -> set[str]:
    names = set()
    for code in CODE.finditer(text):
        for call in MAKE.finditer(code.group()):
            words = call.group(1).split()
            if "-C" in words:
                continue
            for word in words:
                if "=" in word or word.startswith("-"):
                    continue
                if not NAME.fullmatch(word):
                    break
                names.add(word)
    return names


def known(doc: Path, root: Path, by_dir: dict[Path, set[str]]) -> set[str]:
    """Targets from the doc's project; a hub's root docs may name any folder's targets."""
    project = doc.parent
    while project != root and not (project / "Makefile").exists():
        project = project.parent
    return {n for folder, names in by_dir.items() if folder.is_relative_to(project) for n in names} | by_dir.get(
        root, set()
    )


def check(root: Path) -> list[str]:
    files = tracked(root)
    by_dir = targets(root, files)
    problems = []
    for doc in (f for f in files if f.suffix == ".md" and f.exists()):
        text = doc.read_text()
        name = doc.relative_to(root)
        for link in LINK.findall(CODE.sub("", text)):
            if re.match(r"[a-z]+:|<", link):
                continue
            target = root / link.lstrip("/") if link.startswith("/") else doc.parent / link
            if not target.exists():
                problems.append(f"{name}: link to missing file {link}")
        if doc.name == "ROADMAP.md" or "plans" in doc.parts:
            continue
        for target in sorted(documented(text) - known(doc, root, by_dir)):
            problems.append(f"{name}: `make {target}` does not exist")
    return problems


if __name__ == "__main__":
    found = check(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve())
    print("\n".join(found) or "docs match the repository")
    sys.exit(bool(found))
