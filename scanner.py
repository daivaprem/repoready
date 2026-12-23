"""Rule-based checks. Reads files only; never changes them."""
import re
from pathlib import Path

import pathspec

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache"}
RISKY = (".env", ".db", ".sqlite", ".pem", ".key")
SECRETS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "AWS access key": r"\bAKIA[0-9A-Z]{16}\b",
    "GitHub token": r"\bghp_[A-Za-z0-9]{36}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}",
    "secret key": r"\bsk-[A-Za-z0-9_-]{20,}",
    "hard-coded password or token": r"(?i)(password|passwd|secret|api_?key|token)\w*[\"']?\s*[:=]\s*[\"'][^\"'\s]{6,}[\"']",
}


def files_to_push(root):
    """Files not excluded by the top-level .gitignore."""
    ignore_file = root / ".gitignore"
    lines = ignore_file.read_text(encoding="utf-8-sig", errors="ignore").splitlines() if ignore_file.is_file() else []
    ignored = pathspec.PathSpec.from_lines("gitignore", lines)
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_file() and not SKIP & set(relative.parts) and not ignored.match_file(relative.as_posix()):
            yield path, relative.as_posix()


def scan(folder):
    """Return a list of (level, file, problem)."""
    root = Path(folder)
    if not root.is_dir():
        raise ValueError("That folder does not exist")
    found, names, readme = [], [], None
    for path, name in files_to_push(root):
        names.append(name)
        if path.name == ".env" or path.suffix in RISKY:
            found.append(("HIGH", name, "Risky file. Add it to .gitignore"))
        size = path.stat().st_size
        if size == 0 and path.name != "__init__.py":
            found.append(("LOW", name, "Empty file"))
        if size > 1_000_000:
            found.append(("MEDIUM", name, "Large file, not scanned for secrets"))
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if name.lower() == "readme.md":
            readme = text
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in SECRETS.items():
                if re.search(pattern, line):
                    # The secret itself is never shown
                    found.append(("HIGH", f"{name}:{number}", f"Possible {label}"))

    if not (root / ".gitignore").is_file():
        found.append(("MEDIUM", ".gitignore", "Missing"))
    if readme is None:
        found.append(("MEDIUM", "README.md", "Missing"))
    else:
        if len(readme.split()) < 40:
            found.append(("LOW", "README.md", "Too short to explain the project"))
        if not re.search(r"(?im)^#+.*(run|install|setup|usage|getting started)", readme):
            found.append(("LOW", "README.md", "No heading for how to run it"))
    if any(n.endswith(".py") for n in names) and not {"requirements.txt", "pyproject.toml"} & set(names):
        found.append(("MEDIUM", "requirements.txt", "Missing: others cannot install your packages"))
    return found