"""Tests for the double-click installer Cai_ERA_Mini_Lite.cmd (standard library only, Windows).

Run from the package folder:  python -B -m unittest discover -s tests -v

Helper map:
- CAI_FILE                the double-click installer
- setUp                   a package copy, an empty project "my project" (with a space) and a fake
                          HOME/USERPROFILE, all inside one temporary folder
- double_click(args, stdin)  run Cai_ERA_Mini_Lite.cmd of the package copy; returns (returncode, output)
- run_button(button, args, stdin)  the same for either button (CAI_FILE or GO_FILE)
- assert_installed()      the project has AGENTS.md and the install record
- tree, unlink_all        shared with test_uninstall.py

cmd's "set /p" takes the whole pipe at its first read, so a case cannot type the folder and then an
answer: the folder is passed as an argument when the case answers Y or N.
"""
import os
import shutil
import subprocess
import tempfile
import unittest

from test_install import PACKAGE, copy_package
from test_uninstall import RECORD, tree, unlink_all

CAI_FILE = "Cai_ERA_Mini_Lite.cmd"
GO_FILE = "Go_ERA_Mini_Lite.cmd"


@unittest.skipUnless(os.name == "nt", "Cai_ERA_Mini_Lite.cmd is for Windows")
class CaiButtonTest(unittest.TestCase):
    def setUp(self):
        root = tempfile.mkdtemp(prefix="lite cai ")
        self.addCleanup(shutil.rmtree, root)
        self.addCleanup(unlink_all, root)  # runs first: rmtree must never go into a link
        self.pkg = os.path.join(root, "pkg")
        copy_package(self.pkg)
        self.target = os.path.join(root, "my project")
        os.mkdir(self.target)
        self.home = os.path.join(root, "home")
        os.mkdir(self.home)
        self.env = dict(os.environ, HOME=self.home, USERPROFILE=self.home)

    def double_click(self, args, stdin):
        r = subprocess.run(["cmd", "/c", ".\\" + CAI_FILE] + list(args), cwd=self.pkg, env=self.env,
                           input=stdin.encode("ascii"), capture_output=True, timeout=300)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

    def assert_installed(self):
        self.assertTrue(os.path.isfile(os.path.join(self.target, "AGENTS.md")))
        self.assertTrue(os.path.isfile(os.path.join(self.target, RECORD)))

    def test_yes_flag_installs(self):
        code, out = self.double_click(["--yes", self.target], "")
        self.assertEqual(code, 0, out)
        self.assertIn("Dry run finished: nothing was written.", out)
        self.assert_installed()
        for name in (".claude", ".codex", ".gemini"):
            self.assertFalse(os.path.exists(os.path.join(self.home, name)), name)

    def test_any_answer_but_y_writes_nothing(self):
        for answer in ("N\r\n", "n\r\n", "\r\n", "yes\r\n", '"\r\n'):
            code, out = self.double_click([self.target], answer + "\r\n")
            self.assertEqual(code, 0, out)
            self.assertIn("Dry run finished: nothing was written.", out)
            self.assertIn("Nothing was installed.", out)
            self.assertEqual(tree(self.target), {}, answer)

    def test_y_installs(self):
        code, out = self.double_click([self.target], "Y\r\n\r\n")
        self.assertEqual(code, 0, out)
        self.assert_installed()

    def test_typed_folder_with_quotes_shows_the_plan(self):
        code, out = self.double_click([], '"%s"\r\n' % self.target)
        self.assertEqual(code, 0, out)
        self.assertIn("ERA Mini Lite -> %s" % self.target, out)
        self.assertIn("Nothing was installed.", out)
        self.assertEqual(tree(self.target), {})

    def test_empty_folder_line_writes_nothing(self):
        before = tree(self.pkg)
        for line in ("\r\n", '"\r\n'):
            code, out = self.double_click([], line + "\r\n")
            self.assertEqual(code, 0, out)
            self.assertIn("Nothing was installed.", out)
        self.assertEqual(tree(self.target), {})
        self.assertEqual(tree(self.pkg), before)

    def test_failed_plan_installs_nothing(self):
        inside = os.path.join(self.pkg, "templates")
        missing = os.path.join(self.target, "no such folder")
        before = tree(self.pkg)
        for folder in (inside, missing):
            code, out = self.double_click(["--yes", folder], "")
            self.assertEqual(code, 1, out)
            self.assertIn("Nothing was installed.", out)
        self.assertEqual(tree(self.pkg), before)
        self.assertEqual(tree(self.target), {})

    def test_yes_flag_works_from_another_folder(self):
        # "shift" without /1 also shifts %0, so %~dp0 would point to the current folder
        for button in (CAI_FILE, GO_FILE):
            r = subprocess.run(["cmd", "/c", "call", os.path.join(self.pkg, button), "--yes", self.target],
                               cwd=self.home, env=self.env, input=b"", capture_output=True, timeout=300)
            self.assertEqual(r.returncode, 0, (r.stdout + r.stderr).decode("utf-8", "replace"))
            if button == CAI_FILE:
                self.assert_installed()
        self.assertEqual(tree(self.target), {})

    def run_button(self, button, args, stdin=""):
        r = subprocess.run(["cmd", "/c", ".\\" + button] + list(args), cwd=self.pkg, env=self.env,
                           input=stdin.encode("ascii"), capture_output=True, timeout=300)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

    def test_an_option_is_never_taken_as_the_folder(self):
        # Go "--apply" once became "install.cmd --uninstall --apply", which deletes without the Y
        code, out = self.double_click(["--yes", self.target], "")
        self.assertEqual(code, 0, out)
        before = tree(self.target)
        for button in (CAI_FILE, GO_FILE):
            for args in (["--apply", self.target], ["--uninstall", self.target], ["--yes", "--apply"]):
                code, out = self.run_button(button, args, self.target + "\r\n")
                self.assertEqual(code, 2, (button, args, out))
                self.assertEqual(tree(self.target), before, (button, args))

    def test_yes_without_a_folder_stops(self):
        for button in (CAI_FILE, GO_FILE):
            code, out = self.run_button(button, ["--yes"], self.target + "\r\n")
            self.assertEqual(code, 2, (button, out))
        self.assertEqual(tree(self.target), {})

    def test_button_alone_says_to_unpack(self):
        os.remove(os.path.join(self.pkg, "install.cmd"))
        for button in (CAI_FILE, GO_FILE):
            code, out = self.run_button(button, ["--yes", self.target])
            self.assertEqual(code, 2, (button, out))
            self.assertIn("Unpack the whole zip first", out)

    def test_unusual_folder_names(self):
        for name in ("a & b", "du an (moi)", "D\u1ef1 \u00e1n", "end\\"):
            folder = os.path.join(os.path.dirname(self.target), name)
            os.mkdir(folder)
            code, out = self.double_click([folder], "N\r\n\r\n")
            self.assertEqual((code, tree(folder)), (0, {}), (name, out))
            code, out = self.double_click(["--yes", folder], "")
            self.assertEqual(code, 0, (name, out))
            self.assertTrue(os.path.isfile(os.path.join(folder, "AGENTS.md")), name)

    def test_cai_file_is_plain_batch_with_crlf(self):
        with open(os.path.join(PACKAGE, CAI_FILE), "rb") as f:
            data = f.read()
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))
        self.assertTrue(all(b < 128 for b in data))
        for word in (b"powershell", b"del ", b"rmdir", b"rd ", b"mkdir", b"mklink", b"copy "):
            self.assertNotIn(word, data.lower())


if __name__ == "__main__":
    unittest.main()
