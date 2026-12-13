"""Install a single local skill. Never edits an agent's existing MCP settings."""
import argparse
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "cadence-mcp-ai-skill"
PROFILES = {
    "codex": (".agents/skills", "toml"),
    "claude": (".claude/skills", "json"),
    "cursor": (".cursor/skills", "json"),
    "gemini": (".gemini/skills", "json"),
    "kimi": (".kimi/skills", "json"),
    "opencode": (".config/opencode/skills", "opencode"),
    "cline": (".cline/skills", "json"),
    "hermes": (".hermes/skills", "yaml"),
    "grok": (".grok/skills", "toml"),
}
FILES = ("SKILL.md", "agents/openai.yaml", "references/setup.md",
         "references/workflow.md", "references/troubleshooting.md",
         "scripts/read_design.py", "scripts/viewer.html")


def config(agent, exe):
    style = PROFILES[agent][1]
    quoted = json.dumps(exe, ensure_ascii=False)
    if style == "toml":
        return f'[mcp_servers.boomflow-cadence]\ncommand = {quoted}\nargs = ["serve", "--readonly"]'
    if style == "yaml":
        return f'mcp_servers:\n  boomflow-cadence:\n    command: {quoted}\n    args: ["serve", "--readonly"]'
    if style == "opencode":
        data = {"mcp": {"boomflow-cadence": {"type": "local", "command": [exe, "serve", "--readonly"], "enabled": True}}}
    else:
        data = {"mcpServers": {"boomflow-cadence": {"command": exe, "args": ["serve", "--readonly"]}}}
    return json.dumps(data, indent=2, ensure_ascii=False)


def install(base, dry=False):
    source = ROOT / "skills" / NAME
    target = base / NAME
    if target.is_symlink():
        raise ValueError("Refusing linked target")
    for rel in FILES:
        item = source / rel
        if not item.is_file() or item.resolve() != item:
            raise ValueError("Missing or linked source")
    if target.exists():
        if all((target / f).is_file() and (target / f).resolve() == target.resolve() / f
               and (target / f).read_bytes() == (source / f).read_bytes() for f in FILES):
            return "Already installed"
        raise ValueError("Different skill exists. Back it up outside skills before installing.")
    if dry:
        return "Ready (dry run)"
    target.mkdir(parents=True, exist_ok=False)
    try:
        for rel in FILES:
            out = target / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / rel, out)
    except OSError:
        raise ValueError("Incomplete new installation. Inspect the new directory before retrying.") from None
    return "Installed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=PROFILES)
    parser.add_argument("--skills-dir", type=Path, help="override the parent skills directory")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--snippet", action="store_true", help="print private MCP config only")
    parser.add_argument("--server", type=Path, help="trusted local boomflow-cadence-mcp executable for --snippet")
    a = parser.parse_args()
    if a.snippet:
        if a.server and not a.server.is_file():
            parser.error("Executable not found")
        print(config(a.agent, str(a.server.resolve()) if a.server else "boomflow-cadence-mcp"))
        return
    if a.server:
        parser.error("--server requires --snippet")
    base = Path.home() / PROFILES[a.agent][0]
    if a.agent == "hermes" and os.environ.get("HERMES_HOME"):
        base = Path(os.environ["HERMES_HOME"]) / "skills"
    print(a.agent, install(a.skills_dir or base, a.dry_run))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error) if isinstance(error, ValueError) else type(error).__name__)
