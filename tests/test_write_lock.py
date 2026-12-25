import os
import subprocess
import sys
import unittest

from test_game_terms import SKILLS, SCRIPT, TermCommands


CASES = [
    (SCRIPT, "game-terms", ["save", "土狼时间"], ["save", "景深"], ["mine"]),
    (SKILLS / "modeling-terms/scripts/terms.py", "modeling-terms",
     ["save", "倒角"], ["save", "减面"], ["mine"]),
    (SKILLS / "dev/scripts/preferences.py", "preferences",
     ["set", "length", "short"], ["set", "tone", "plain"], ["show"]),
]


class WriteLocks(TermCommands):
    def test_killed_writer(self):
        pause = """
import runpy, sys
def watch(event, args):
    if event == "tempfile.mkstemp":
        print("locked", flush=True)
        sys.stdin.readline()
sys.addaudithook(watch)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
        for script, name, first, second, show in CASES:
            with self.subTest(name=name):
                self.cli(*first, script=script)
                path = self.folder / (name + ".json")
                original = path.read_bytes()
                lock = path.with_suffix(".lock")
                with subprocess.Popen([sys.executable, "-B", "-X", "utf8", "-c", pause, str(script), *second],
                                      cwd=self.root, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      env=dict(os.environ, USERPROFILE=str(self.home), HOME=str(self.home))) as proc:
                    try:
                        self.assertEqual(proc.stdout.readline().strip(), b"locked")
                        self.assertTrue(lock.exists())
                        self.cli(*second, script=script, fail=True)
                        self.cli("recover-lock", "--legacy-stopped", script=script, fail=True)
                        self.assertEqual(len(self.cli(*show, script=script)), 1)
                        self.assertEqual(path.read_bytes(), original)
                    finally:
                        proc.kill()
                        proc.wait(timeout=10)
                self.assertTrue(lock.exists())
                self.cli(*second, script=script)
                self.assertEqual(len(self.cli(*show, script=script)), 2)
                self.assertFalse(lock.exists())

    def test_legacy_lock(self):
        for script, name, first, second, show in CASES:
            with self.subTest(name=name):
                self.cli(*first, script=script)
                path = self.folder / (name + ".json")
                original = path.read_bytes()
                lock = path.with_suffix(".lock")
                lock.write_bytes(b"unknown")
                self.cli("recover-lock", "--legacy-stopped", script=script, fail=True)
                self.assertEqual(lock.read_bytes(), b"unknown")
                lock.write_bytes(b"")
                self.cli(*second, script=script, fail=True)
                self.cli("recover-lock", script=script, fail=True)
                self.assertTrue(lock.exists())
                self.assertEqual(self.cli("recover-lock", "--legacy-stopped", script=script), {"recovered": True})
                self.assertEqual(path.read_bytes(), original)
                self.assertFalse(lock.exists())
                self.cli(*second, script=script)
                self.assertEqual(len(self.cli(*show, script=script)), 2)

    def test_preference_changes(self):
        script = CASES[-1][0]
        self.assertEqual(self.cli("show", script=script), {})
        self.assertFalse(self.folder.exists())
        self.assertEqual(self.cli("set", "length", "short", script=script), {"length": "short"})
        self.cli("set", "tone", "casual", script=script)
        self.assertEqual(self.cli("forget", "length", script=script), {"tone": "casual"})
        self.assertEqual(self.cli("clear", script=script), {})
        self.assertEqual(self.cli("show", script=script), {})


if __name__ == "__main__":
    unittest.main()
