"""Tests for removing ERA Mini Lite from a project: the install record and --uninstall of
install.cmd, install.ps1 and install.sh, and the double-click Go_ERA_Mini_Lite.cmd (standard library only).

Run from the package folder:  python -B -m unittest discover -s tests -v

Helper map:
- RECORD, GO_FILE         the install record (project path), the double-click remover
- LINK_COUNT, CHANGED     links the installer makes, a file it copies that a case edits
- PACKAGE, BASH, POWERSHELL, copy_package, is_link, make_link
                          shared with test_install.py
- tree(folder)            {relative path: bytes, folder/: b"", link/: "link"}; never goes into a link
- unlink_all(folder)      remove every link under folder (cmd /c rmdir on Windows, else unlink)
- run_cmd / run_ps1 / run_sh(pkg, target, *flags)
                          one installer of the package copy pkg; flags are "uninstall", "apply", "dry";
                          returns (returncode, output)
- ProjectFolder           setUp and helpers: the package copy, the project folder, ok(*flags), record()
- UninstallCases          shared cases; subclasses set runner(pkg, target, *flags). Every case works in a
                          folder "<temp>/dự án x" whose parent holds files the record must never reach
- CmdUninstallTest, PowerShellUninstallTest, BashUninstallTest
- CrossUninstallTest      a record written by install.cmd is read by install.ps1 and install.sh (Windows)
- DoubleClickTest         Go_ERA_Mini_Lite.cmd asks, removes only on Y, --yes for scripts; ASCII and CRLF
"""
import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest

from test_install import BASH, PACKAGE, POWERSHELL, copy_package, is_link, make_link

RECORD = "docs/era-mini-lite/installed.sha256"
GO_FILE = "Go_ERA_Mini_Lite.cmd"
LINK_COUNT = 4
CHANGED = "TASKS.md"


def tree(folder):
    out = {}
    for dp, dn, fn in os.walk(folder):
        for d in list(dn):
            rel = os.path.relpath(os.path.join(dp, d), folder).replace("\\", "/") + "/"
            if is_link(os.path.join(dp, d)):
                dn.remove(d)
                out[rel] = "link"
            else:
                out[rel] = b""
        for f in fn:
            with open(os.path.join(dp, f), "rb") as h:
                out[os.path.relpath(os.path.join(dp, f), folder).replace("\\", "/")] = h.read()
    return out


def unlink_all(folder):
    for dp, dn, _ in os.walk(folder):
        for d in list(dn):
            p = os.path.join(dp, d)
            if is_link(p):
                dn.remove(d)
                if os.name == "nt":
                    subprocess.run(["cmd", "/c", "rmdir", p], check=True)
                else:
                    os.unlink(p)


def flagged(flags, table):
    return [table[f] for f in flags]


def run_cmd(pkg, target, *flags):
    args = flagged(flags, {"uninstall": "--uninstall", "apply": "--apply", "dry": "--dry-run"})
    r = subprocess.run(["cmd", "/c", ".\\install.cmd"] + args + [target], cwd=pkg,
                       capture_output=True, timeout=300)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def run_ps1(pkg, target, *flags):
    args = flagged(flags, {"uninstall": "-Uninstall", "apply": "-Apply", "dry": "-WhatIf"})
    r = subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-File", os.path.join(pkg, "install.ps1"),
                        "-Target", target] + args, capture_output=True, timeout=300)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def run_sh(pkg, target, *flags):
    args = flagged(flags, {"uninstall": "--uninstall", "apply": "--apply", "dry": "--dry-run"})
    r = subprocess.run([BASH, os.path.join(pkg, "install.sh").replace("\\", "/")] + args
                       + [target.replace("\\", "/")], capture_output=True, timeout=600)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


class ProjectFolder:
    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp(prefix="lite uninstall ")
        cls.pkg = os.path.join(cls.root, "gói")
        copy_package(cls.pkg)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root)

    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="lite go ")
        self.addCleanup(shutil.rmtree, self.base)
        self.addCleanup(unlink_all, self.base)
        self.target = os.path.join(self.base, "dự án x")
        os.makedirs(self.target)
        self.write("AGENTS.md", "# my own rules\n")
        self.write("notes/mine.txt", "mine\n")
        self.before = tree(self.target)

    def write(self, rel, text):
        path = os.path.join(self.target, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def ok(self, *flags):
        code, out = self.runner(self.pkg, self.target, *flags)
        self.assertEqual(code, 0, out)
        return out

    def record(self):
        with open(os.path.join(self.target, RECORD), encoding="utf-8") as f:
            return [line.rstrip("\r\n").split(" ", 1) for line in f if line.strip()]


class UninstallCases(ProjectFolder):

    def test_record_lists_what_was_copied_and_uninstall_puts_the_folder_back(self):
        self.ok()
        rows = self.record()
        files = [rel for key, rel in rows if key != "link"]
        self.assertNotIn("AGENTS.md", files)
        self.assertIn("CLAUDE.md", files)
        self.assertEqual(len([1 for key, _ in rows if key == "link"]), LINK_COUNT)
        for key, rel in rows:
            if key != "link":
                with open(os.path.join(self.target, rel), "rb") as f:
                    self.assertEqual(hashlib.sha256(f.read()).hexdigest(), key.lower(), rel)
        installed = tree(self.target)
        out = self.ok("uninstall")
        self.assertIn("would    delete CLAUDE.md", out)
        self.assertIn("would    unlink .claude/skills/kiss-trimmer", out)
        self.assertEqual(tree(self.target), installed)
        out = self.ok("uninstall", "apply")
        self.assertIn("is removed from this project", out)
        self.assertEqual(tree(self.target), self.before)

    def test_changed_file_is_kept_and_a_second_run_finishes(self):
        self.ok()
        self.write(CHANGED, "my tasks\n")
        out = self.ok("uninstall", "apply")
        self.assertIn("kept     %s (changed since the install)" % CHANGED, out)
        self.assertEqual(tree(self.target)[CHANGED], b"my tasks\n")
        self.assertTrue(os.path.isfile(os.path.join(self.target, RECORD)))
        os.remove(os.path.join(self.target, CHANGED))
        self.ok("uninstall", "apply")
        self.assertEqual(tree(self.target), self.before)

    def test_never_goes_into_a_link(self):
        self.ok()
        outside = os.path.join(self.base, "ngoài")
        os.makedirs(os.path.join(outside, "skills"))
        shutil.copyfile(os.path.join(self.target, "_scratch", ".gitkeep"), os.path.join(outside, ".gitkeep"))
        os.remove(os.path.join(self.target, "_scratch", ".gitkeep"))
        os.rmdir(os.path.join(self.target, "_scratch"))
        make_link(self, os.path.join(self.target, "_scratch"), outside)
        moved = os.path.join(self.target, ".claude", "skills", "kiss-trimmer")
        unlink_all(os.path.join(self.target, ".claude"))
        make_link(self, moved, os.path.join(outside, "skills"))
        out = self.ok("uninstall", "apply")
        self.assertIn("kept     _scratch/.gitkeep (a link, or inside a link: not followed)", out)
        self.assertIn("kept     .claude/skills/kiss-trimmer (a link to somewhere else now)", out)
        self.assertTrue(os.path.isfile(os.path.join(outside, ".gitkeep")))
        self.assertTrue(is_link(moved))
        self.assertTrue(is_link(os.path.join(self.target, "_scratch")))

    def test_record_lines_outside_the_project_are_kept(self):
        self.ok()
        with open(os.path.join(self.base, "x.txt"), "wb") as f:
            f.write(b"x\n")
        digest = hashlib.sha256(b"x\n").hexdigest()
        with open(os.path.join(self.target, RECORD), "a", encoding="utf-8", newline="\n") as f:
            f.write("%s ../x.txt\nlink .claude/agents\n" % digest)
        out = self.ok("uninstall", "apply")
        self.assertIn("kept     ../x.txt (not a file this installer puts there)", out)
        self.assertIn("kept     .claude/agents (not a skill link)", out)
        self.assertTrue(os.path.isfile(os.path.join(self.base, "x.txt")))

    def append_record(self, text):
        with open(os.path.join(self.target, RECORD), "a", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def test_a_record_line_with_signs_stops_before_anything(self):
        empty = hashlib.sha256(b"").hexdigest()
        self.ok()
        self.write("notes/empty.txt", "")
        installed = tree(self.target)
        for line in ("- notes/*.txt", "%s notes/?*" % empty, '0 a"&echo PWNED>x.txt&"b', "0 a%PATH%b\\c:d.md",
                     "0 dự_án.md", "0 " + "a" * 9000 + '"&echo PWNED>x.txt&"b'):
            self.append_record(line + "\n")
            for flags in (("uninstall",), ("uninstall", "apply")):
                code, out = self.runner(self.pkg, self.target, *flags)
                self.assertNotEqual(code, 0, out)
                self.assertIn("nothing was deleted", out)
                self.assertNotIn("deleted  ", out)
                now = tree(self.target)
                self.assertEqual(now, dict(installed, **{RECORD: now[RECORD]}), line)
                for folder in (self.pkg, self.target):
                    self.assertFalse(os.path.exists(os.path.join(folder, "x.txt")), line)
            with open(os.path.join(self.target, RECORD), "rb") as f:
                rows = f.read().splitlines(True)[:-1]
            with open(os.path.join(self.target, RECORD), "wb") as f:
                f.writelines(rows)
        os.remove(os.path.join(self.target, "notes", "empty.txt"))
        self.ok("uninstall", "apply")
        self.assertEqual(tree(self.target), self.before)

    def test_a_record_line_cannot_name_a_file_the_installer_never_puts_there(self):
        self.ok()
        os.makedirs(os.path.join(self.target, ".git"))
        self.write(".git/HEAD", "ref: refs/heads/main\n")
        self.write("skills/mine/x.md", "x\n")
        lines = ["%s %s" % (hashlib.sha256(data.encode()).hexdigest(), rel) for rel, data in (
            (".git/HEAD", "ref: refs/heads/main\n"), ("notes/mine.txt", "mine\n"),
            ("skills/mine/x.md", "x\n"))]
        self.append_record("\n".join(lines) + "\nlink .claude/skills/mine\n")
        out = self.ok("uninstall", "apply")
        for rel in (".git/HEAD", "notes/mine.txt", "skills/mine/x.md"):
            self.assertIn("kept     %s (not a file this installer puts there)" % rel, out)
            self.assertTrue(os.path.isfile(os.path.join(self.target, rel)), rel)
        self.assertIn("kept     .claude/skills/mine (not a skill link)", out)

    def test_install_never_writes_through_a_link(self):
        outside = os.path.join(self.base, "ngoài")
        os.makedirs(outside)
        make_link(self, os.path.join(self.target, ".claude"), outside)
        out = self.ok()
        self.assertIn(".claude/agents/reviewer.md is inside a link (junction or symlink); left as it is", out)
        self.assertIn(".claude/skills is a link (junction or symlink); .claude/skills/kiss-trimmer left as it is", out)
        self.assertEqual(os.listdir(outside), [])
        self.assertNotIn(".claude/", "".join(rel for key, rel in self.record()))

    def test_no_record_deletes_nothing(self):
        out = self.ok("uninstall", "apply")
        self.assertIn("no install record " + RECORD, out)
        self.assertEqual(tree(self.target), self.before)

    def test_dry_run_and_second_install_add_nothing_to_the_record(self):
        self.ok("dry")
        self.assertEqual(tree(self.target), self.before)
        self.ok()
        rows = self.record()
        self.ok()
        self.assertEqual(self.record(), rows)

    def test_apply_needs_uninstall(self):
        code, out = self.runner(self.pkg, self.target, "apply")
        self.assertNotEqual(code, 0, out)
        self.assertIn("goes with", out)
        self.assertEqual(tree(self.target), self.before)


@unittest.skipUnless(os.name == "nt", "install.cmd is for Windows")
class CmdUninstallTest(UninstallCases, unittest.TestCase):
    runner = staticmethod(run_cmd)


@unittest.skipUnless(os.name == "nt" and POWERSHELL, "install.ps1 needs Windows PowerShell")
class PowerShellUninstallTest(UninstallCases, unittest.TestCase):
    runner = staticmethod(run_ps1)


@unittest.skipUnless(BASH, "install.sh needs bash")
class BashUninstallTest(UninstallCases, unittest.TestCase):
    runner = staticmethod(run_sh)


@unittest.skipUnless(os.name == "nt" and POWERSHELL and BASH, "needs Windows, PowerShell and bash")
class CrossUninstallTest(ProjectFolder, unittest.TestCase):
    runner = staticmethod(run_cmd)

    def test_record_of_install_cmd_is_read_by_the_others(self):
        for other in (run_ps1, run_sh):
            self.ok()
            self.write("CLAUDE.md", "changed\n")
            code, out = other(self.pkg, self.target, "uninstall", "apply")
            self.assertEqual(code, 0, out)
            self.assertIn("kept     CLAUDE.md (changed since the install)", out)
            self.assertIn("unlinked .agents/skills/surgeon-editor", out)
            os.remove(os.path.join(self.target, "CLAUDE.md"))
            code, out = other(self.pkg, self.target, "uninstall", "apply")
            self.assertEqual(code, 0, out)
            self.assertEqual(tree(self.target), self.before, other.__name__)


@unittest.skipUnless(os.name == "nt", "Go_ERA_Mini_Lite.cmd is for Windows")
class DoubleClickTest(ProjectFolder, unittest.TestCase):
    runner = staticmethod(run_cmd)

    def double_click(self, args, stdin):
        r = subprocess.run(["cmd", "/c", ".\\" + GO_FILE] + list(args), cwd=self.pkg,
                           input=stdin.encode("ascii"), capture_output=True, timeout=300)
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

    def test_asks_and_removes_only_on_y(self):
        self.ok()
        installed = tree(self.target)
        for answer in ("\r\n", "n\r\n", "yes\r\n", '"\r\n'):
            code, out = self.double_click([self.target], answer + "\r\n")
            self.assertEqual(code, 0, out)
            self.assertIn("would    delete CLAUDE.md", out)
            self.assertIn("Nothing was removed.", out)
            self.assertEqual(tree(self.target), installed, answer)
        code, out = self.double_click([self.target], "Y\r\n\r\n")
        self.assertEqual(code, 0, out)
        self.assertEqual(tree(self.target), self.before)

    def test_asks_for_the_folder_and_yes_flag(self):
        plain = tempfile.mkdtemp(prefix="lite go plain ")
        self.addCleanup(shutil.rmtree, plain)
        self.addCleanup(unlink_all, plain)
        self.assertEqual(run_cmd(self.pkg, plain)[0], 0)
        code, out = self.double_click([], "\r\n\r\n")
        self.assertIn("Nothing was removed.", out)
        # cmd's set /p takes the whole pipe at its first read, so a second answer (Y) cannot follow the folder here;
        # a person typing gives one line at a time. Y is covered by test_asks_and_removes_only_on_y.
        installed = tree(plain)
        code, out = self.double_click([], '"%s"\r\n' % plain)
        self.assertEqual(code, 0, out)
        self.assertIn("remove from %s" % plain, out)
        self.assertIn("would    delete CLAUDE.md", out)
        self.assertIn("Nothing was removed.", out)
        self.assertEqual(tree(plain), installed)
        self.ok()
        code, out = self.double_click(["--yes", self.target], "")
        self.assertEqual(code, 0, out)
        self.assertEqual(tree(self.target), self.before)

    def test_go_file_is_plain_batch_with_crlf(self):
        with open(os.path.join(PACKAGE, GO_FILE), "rb") as f:
            data = f.read()
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))
        self.assertTrue(all(b < 128 for b in data))
        for word in (b"powershell", b"del ", b"rmdir", b"rd "):
            self.assertNotIn(word, data.lower())
