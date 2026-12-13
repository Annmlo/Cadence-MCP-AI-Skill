"""Package explicitly reviewed text only. Does not invoke git or access the network."""
import os
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "Cadence-MCP-AI-Skill"
SKILL = "cadence-mcp-ai-skill"
FILES = [
    "install.py", "README.en.md", "config/mcp.example.json", "tests/test_clients.py",
    ".gitignore", "LICENSE", "README.md", "PUBLISHING.md",
    "tests/test_reader.py", "tools/release.py",
] + [f"skills/{SKILL}/{item}" for item in (
    "SKILL.md", "agents/openai.yaml", "references/setup.md",
    "references/workflow.md", "references/troubleshooting.md",
    "scripts/read_design.py", "scripts/viewer.html",
)]
PATTERNS = {
    "local path": r"(?i)(?<![a-z])(?:[a-z]:[\\/](?!/)|/(?:users|home|mnt)/|file:[/]{2}|\\\\[a-z0-9.-]+\\)",
    "email": r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
    "token": r"(?:gh[pousr]_|github_pat_|sk-|AKIA)[A-Za-z0-9_-]{16,}",
    "credential": r"(?i)(?:password|api_key|access_token|authorization)\s*[:=]\s*['\x22]?[^\s]{6,}",
    "key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "host": r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b|https?://[^/\s]+@",
}


def check(text):
    if "\0" in text:
        raise ValueError("non-text")
    # Derive identifiers at runtime. Never embed the publisher's actual values.
    for key in ("USERNAME", "COMPUTERNAME", "USERPROFILE"):
        value = os.environ.get(key, "").strip()
        if len(value) >= 4 and re.search(r"(?<![\w])" + re.escape(value) + r"(?![\w])", text, re.I):
            raise ValueError("local identifier")
    for reason, regex in PATTERNS.items():
        if re.search(regex, text):
            raise ValueError(reason)


def build(root, dest):
    payload = {}
    for name in FILES:
        path = root / name
        if path.resolve() != path.absolute() or not path.is_file():
            raise ValueError("missing or linked file: " + name)
        text = path.read_text(encoding="utf-8-sig")
        try:
            if name.endswith("/viewer.html") and text.count("/*DATA*/") != 1:
                raise ValueError("expected blank viewer template")
            check(text)
        except ValueError as exc:
            raise ValueError(f"Review {name} ({exc})") from None
        payload[f"{NAME}/{name}"] = text.encode("utf-8")
    with zipfile.ZipFile(dest, "x") as z:
        for name, data in payload.items():
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(dest) as z:
        if z.namelist() != list(payload) or any(z.read(k) != v for k, v in payload.items()):
            raise ValueError("archive verification failed")
    return len(payload)


if __name__ == "__main__":
    try:
        print(build(ROOT, ROOT.parent / (NAME + ".zip")), "reviewed entries packaged")
    except FileExistsError:
        raise SystemExit("Archive exists. Move the previous archive before rebuilding.")
    except ValueError as error:
        raise SystemExit(str(error))
