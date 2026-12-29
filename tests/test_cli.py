import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class HsilCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.hsil = self.home / ".hermes" / "hsil"
        self.proposals = self.hsil / "proposals.yaml"

    def cli(self, script, *args, expected=0):
        result = subprocess.run(
            [sys.executable, SCRIPTS / f"{script}.py", *args],
            env={**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home)},
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return result.stdout

    def capture(self, data):
        session = self.home / "session.json"
        session.write_text(json.dumps(data), encoding="utf-8")
        self.cli("capture", "--input", session)

    def test_local_loop(self):
        self.capture({"wins": ["Revisé índices"], "timestamp": "2020-01-01T12:00:00"})
        self.capture({"wins": ["Entrega"]})
        entries = (self.hsil / "log.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(entries), 2)
        self.assertTrue(json.loads(entries[1])["timestamp"])
        notes = (self.home / "obsidian" / "hsil").glob("*.md")
        self.assertTrue(any("índices" in n.read_text(encoding="utf-8") for n in notes))

        self.cli("analyze", "--limit", "1")
        data = yaml.safe_load(self.proposals.read_text(encoding="utf-8"))
        self.assertEqual(data["source_entries"], [json.loads(entries[1])])
        self.assertIn("Ejemplo", self.cli("generate", "--auto"))
        context = self.cli("recall", "--query", "ÍNDICES", "--top", "1")
        self.assertIn("Revisé índices", context)
        self.assertNotIn("Entrega", context)

    def test_preview_and_explicit_application(self):
        self.hsil.mkdir(parents=True)
        self.proposals.write_text(
            "proposals:\n  - type: config_change\n    suggested_config: {demo: true}\n",
            encoding="utf-8",
        )
        config = self.hsil.parent / "config.yaml"
        config.write_text("hsil: {auto_apply_skills: false}\n", encoding="utf-8")
        config.chmod(0o640)
        original = config.stat()
        self.assertIn("Vista previa", self.cli("generate"))
        self.assertNotIn("demo", config.read_text(encoding="utf-8"))
        self.cli("generate", "--auto")
        updated = config.stat()
        self.assertEqual(updated.st_mode, original.st_mode)
        self.assertEqual(updated.st_uid, original.st_uid)
        self.assertEqual(updated.st_gid, original.st_gid)
        self.assertEqual(
            yaml.safe_load(config.read_text(encoding="utf-8")),
            {"hsil": {"auto_apply_skills": False}, "demo": True},
        )

    def test_empty_history(self):
        self.cli("analyze")
        self.assertFalse(self.proposals.exists())
        self.assertIn("No hay aprendizajes", self.cli("recall"))
        self.cli("generate", expected=1)

    def test_invalid_session_is_not_logged(self):
        session = self.home / "session.json"
        session.write_text('{"wins": "texto"}', encoding="utf-8")
        self.cli("capture", "--input", session, expected=2)
        self.assertFalse((self.hsil / "log.jsonl").exists())
