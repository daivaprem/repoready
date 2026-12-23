"""Drafts a README. Only file names and requirements are sent to the local model."""
from pathlib import Path

import requests

from scanner import files_to_push


def draft(folder, description):
    root = Path(folder)
    names = [name for _, name in files_to_push(root)][:100]
    needs = root / "requirements.txt"
    packages = needs.read_text(encoding="utf-8-sig", errors="ignore") if needs.is_file() else "unknown"
    prompt = f"""Write a short README.md in simple English with these headings:
title, What it does, Setup, How to run, Limitations.
Use only the facts below. Write TODO where you do not know something.
Description: {description}
Files: {names}
Packages: {packages}"""
    res = requests.post("http://localhost:11434/api/generate", timeout=300,
                        json={"model": "llama3.2", "prompt": prompt, "stream": False})
    res.raise_for_status()
    return res.json()["response"]