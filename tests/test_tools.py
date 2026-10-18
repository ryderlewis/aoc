"""Tests only for infrastructure. No puzzle solutions or expected answers."""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from tools import aoc


class InfrastructureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / "solutions.json").write_text('{"version":1,"projects":[]}')
        shutil.copytree(aoc.ROOT / "templates", self.root / "templates")

    def call(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return aoc.main(list(args), root=self.root)

    def project(self, command=None):
        project = {"lang": "go", "year": 2017, "path": "go/2017", "fixed": True,
                   "command": command or [sys.executable, "-c", "print('fixture')"],
                   "days": {"18": ["native"]}, "skipped": {"19": {"1": "Unimplemented placeholder"}}}
        (self.root / project["path"]).mkdir(parents=True)
        aoc.write_manifest({"version": 1, "projects": [project]}, self.root)
        return project

    def logs(self):
        path = self.root / "reports/test"
        path.mkdir(parents=True)
        return path

    def test_isolated_working_directory_and_exit_status(self):
        project = self.project([sys.executable, "-c", "import os; print(os.getcwd()); raise SystemExit(7)"])
        result = aoc.run_entry(project, 18, "native", None, self.logs(), root=self.root)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["exit_code"], 7)
        self.assertEqual((self.root / result["stdout"]).read_text().strip(), str(self.root / project["path"]))

    def test_relative_and_absolute_input_resolution(self):
        project = self.project()
        self.assertEqual(aoc.select_input(project, 7, None, self.root), self.root / "go/2017/data/day07")
        self.assertEqual(aoc.select_input(project, 7, "data/example", self.root), self.root / "go/2017/data/example")
        self.assertEqual(aoc.select_input(project, 7, "/tmp/custom-input", self.root), Path("/tmp/custom-input").resolve())

    def test_timeout_kills_descendants(self):
        marker = self.root / "child-survived"
        child = f"import time; from pathlib import Path; time.sleep(0.6); Path({str(marker)!r}).touch()"
        parent = "import subprocess,sys,time; subprocess.Popen([sys.executable,'-c'," + repr(child) + "]); time.sleep(10)"
        project = self.project([sys.executable, "-c", parent])
        result = aoc.run_entry(project, 18, "native", None, self.logs(), timeout=0.2, root=self.root)
        self.assertEqual(result["status"], "timeout")
        time.sleep(0.7)
        self.assertFalse(marker.exists())

    def test_skips_do_not_start_a_process(self):
        project = self.project(["no-such-command"])
        result = aoc.run_entry(project, 19, "1", "Unimplemented placeholder", self.logs(), root=self.root)
        self.assertEqual(result["status"], "skipped")
        self.assertNotIn("command", result)

    def test_fixed_native_overrides_are_rejected(self):
        self.project()
        self.assertEqual(self.call("run", "2017", "18", "--lang", "go", "--part", "1"), 1)
        self.assertEqual(self.call("run", "2017", "18", "--lang", "go", "--input", "other"), 1)

    def test_missing_tool_is_reported_and_batch_continues(self):
        project = self.project(["no-such-aoc-tool"])
        project["days"]["20"] = ["native"]
        aoc.write_manifest({"version": 1, "projects": [project]}, self.root)
        self.assertEqual(self.call("all", "--lang", "go", "--year", "2017"), 1)
        report = json.loads(next((self.root / "reports").glob("*/report.json")).read_text())
        self.assertEqual([r["status"] for r in report["results"]], ["failed", "skipped", "failed"])

    def test_future_year_and_day_scaffolds_all_languages(self):
        for lang in aoc.LANGUAGES:
            with self.subTest(lang=lang):
                self.assertEqual(self.call("new-year", "2026", "--lang", lang), 0)
                self.assertEqual(self.call("new-day", "2026", "1", "--lang", lang), 0)
                project = next(p for p in aoc.read_manifest(self.root)["projects"] if p["lang"] == lang)
                self.assertEqual(list(aoc.entries(project)), [(1, "1", "Unimplemented placeholder"), (1, "2", "Unimplemented placeholder")])
                self.assertEqual(self.call("enable", "2026", "1", "--lang", lang, "--part", "1"), 0)
                updated = next(p for p in aoc.read_manifest(self.root)["projects"] if p["lang"] == lang)
                self.assertEqual(updated["days"]["01"], [1])
                self.assertEqual(updated["skipped"]["01"], {"2": "Unimplemented placeholder"})
        workspace = json.loads((self.root / "workspaces/2026.code-workspace").read_text())
        self.assertEqual(len(workspace["folders"]), 4)
        self.assertEqual(len(json.loads((self.root / "workspaces/all.code-workspace").read_text())["folders"]), 4)

    def test_scaffolding_never_overwrites(self):
        self.assertEqual(self.call("new-year", "2026", "--lang", "python"), 0)
        self.assertEqual(self.call("new-day", "2026", "1", "--lang", "python"), 0)
        original = {str(p): p.read_bytes() for p in (self.root / "python/2026").rglob("*") if p.is_file()}
        self.assertEqual(self.call("new-year", "2026", "--lang", "python"), 1)
        self.assertEqual(self.call("new-day", "2026", "1", "--lang", "python"), 1)
        self.assertEqual(original, {str(p): p.read_bytes() for p in (self.root / "python/2026").rglob("*") if p.is_file()})

    def test_imported_years_are_not_rewritten_by_scaffolder(self):
        self.project()
        self.assertEqual(self.call("new-day", "2017", "1", "--lang", "go"), 1)

    def test_missing_input_and_environment_fail_clearly(self):
        project = self.project()
        with self.assertRaisesRegex(ValueError, "Input file"):
            aoc.command_context(project, 1, "1", root=self.root)
        project["lang"] = "python"
        path = self.root / project["path"] / "data/day01"
        path.parent.mkdir()
        path.touch()
        with self.assertRaisesRegex(ValueError, "setup"):
            aoc.command_context(project, 1, "1", root=self.root)

    def test_python_adapter_uses_venv_and_original_launcher_arguments(self):
        project = self.project()
        project.update(lang="python", python="3.14", command=["{python}", "-B", "main.py", "{day}", "{part}", "{input}"])
        directory = self.root / project["path"]
        (directory / ".venv/bin").mkdir(parents=True)
        (directory / ".venv/bin/python").symlink_to(sys.executable)
        (directory / "data").mkdir()
        (directory / "data/day03").write_text("fixture input")
        (directory / "main.py").write_text("import sys; from pathlib import Path; print(sys.argv[1],sys.argv[2],Path(sys.argv[3]).read_text())")
        result = aoc.run_entry(project, 3, "2", None, self.logs(), root=self.root)
        self.assertEqual(result["status"], "ok")
        self.assertEqual((self.root / result["stdout"]).read_text(), "3 2 fixture input\n")

    def test_c_build_failure_does_not_execute_stale_binary(self):
        marker = self.root / "ran"
        project = self.project([sys.executable, "-c", f"from pathlib import Path; Path({str(marker)!r}).touch()"])
        project.update(lang="c", build=[sys.executable, "-c", "raise SystemExit(4)"])
        result = aoc.run_entry(project, 18, "native", None, self.logs(), root=self.root)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["exit_code"], 4)
        self.assertFalse(marker.exists())

    def test_validation_detects_changed_or_missing_imports(self):
        folder = self.root / "docs/migration"
        folder.mkdir(parents=True)
        source = self.root / "imported.py"
        source.write_text("original")
        (folder / "files.json").write_text(json.dumps({"preserved": [{"destination": "imported.py", "sha256": hashlib.sha256(source.read_bytes()).hexdigest()}]}))
        (folder / "sources.json").write_text("[]")
        self.assertEqual(self.call("verify"), 0)
        source.write_text("changed")
        self.assertEqual(self.call("verify"), 1)
        source.unlink()
        self.assertEqual(self.call("verify"), 1)

    def test_blank_templates_build_and_report_unimplemented(self):
        for lang, tool in (("python", sys.executable), ("go", "go"), ("rust", "cargo"), ("c", "cc")):
            if not shutil.which(tool):
                continue
            with self.subTest(lang=lang):
                self.assertEqual(self.call("new-year", "2027", "--lang", lang), 0)
                self.assertEqual(self.call("new-day", "2027", "1", "--lang", lang), 0)
                project = next(p for p in aoc.read_manifest(self.root)["projects"] if p["lang"] == lang)
                if lang == "python":
                    env = self.root / project["path"] / ".venv/bin"
                    env.mkdir(parents=True)
                    (env / "python").symlink_to(sys.executable)
                logs = self.root / "reports" / lang
                logs.mkdir(parents=True)
                result = aoc.run_entry(project, 1, "1", None, logs, timeout=30, root=self.root)
                self.assertEqual(result["status"], "failed", result)
                stderr = (self.root / result["stderr"]).read_text()
                self.assertIn("Write", stderr)
                self.assertIn("by hand", stderr)


if __name__ == "__main__":
    unittest.main()
