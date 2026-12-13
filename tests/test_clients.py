import json
import os
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install



class ClientTests(unittest.TestCase):
    def test_profiles(self):
        exe = "测试 folder\\boomflow-cadence-mcp.exe"
        self.assertEqual(len(install.PROFILES), 9)
        for agent in install.PROFILES:
            with self.subTest(agent=agent):
                text = install.config(agent, exe)
                if agent in ("codex", "grok"):
                    item = tomllib.loads(text)["mcp_servers"]["boomflow-cadence"]
                elif agent == "hermes":
                    lines = text.splitlines()
                    self.assertEqual(lines[:2], ["mcp_servers:", "  boomflow-cadence:"])
                    item = {k.strip(): json.loads(v) for k, v in
                            (line.split(":", 1) for line in lines[2:])}
                elif agent == "opencode":
                    item = json.loads(text)["mcp"]["boomflow-cadence"]
                    self.assertEqual(item["type"], "local")
                    self.assertEqual(item["command"], [exe, "serve", "--readonly"])
                    continue
                else:
                    item = json.loads(text)["mcpServers"]["boomflow-cadence"]
                self.assertEqual(item, {"command": exe, "args": ["serve", "--readonly"]})

    def test_install_paths(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, {"HERMES_HOME": ""}):
            home = Path(td)
            with patch.object(Path, "home", return_value=home):
                for agent, (parent, _) in install.PROFILES.items():
                    with self.subTest(agent=agent), patch.object(sys, "argv", ["install.py", agent]):
                        folder = home / parent / install.NAME
                        with patch("builtins.print"):
                            install.main()
                        self.assertTrue((folder / "SKILL.md").is_file())
                        self.assertEqual(install.install(folder.parent), "Already installed")
                        self.assertEqual(len([f for f in folder.rglob("*") if f.is_file()]),
                                         len(install.FILES))

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "skills"
            install.install(base, dry=True)
            self.assertFalse(base.exists())
            install.install(base)
            target = base / install.NAME / "SKILL.md"
            target.write_text("custom", encoding="utf8")
            with self.assertRaises(ValueError):
                install.install(base)
            self.assertEqual(target.read_text(encoding="utf8"), "custom")

    def test_generic(self):
        template = json.loads((ROOT / "config/mcp.example.json").read_text(encoding="utf8"))
        self.assertEqual(template, json.loads(install.config("cursor", "boomflow-cadence-mcp")))


if __name__ == "__main__":
    unittest.main()
