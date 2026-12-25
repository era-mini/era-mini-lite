"""Tests for install.ps1 and install.sh (standard library only).

Run from the package folder:  python -B -m unittest discover -s tests -v

Helper map:
- PACKAGE                 package folder (parent of tests/)
- LINKS                   the four links each installer must make
- is_link(path)           True for a symlink or a Windows junction
- remove_tree(path)       remove links first (cmd /c rmdir on Windows), then the folder
- find_bash()             bash of Git for Windows first (not the WSL one in System32), else bash on PATH
- InstallerCases          shared cases (target folder name has a space); subclasses set runner(target, dry)
- PowerShellInstallTest   runs install.ps1 (Windows only)
- BashInstallTest         runs install.sh (needs bash)
- CrossInstallerTest      links made by one installer are accepted by the other (Windows)
"""
import os
import shutil
import subprocess
import tempfile
import unittest

PACKAGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = ("kiss-trimmer", "surgeon-editor")
LINKS = [os.path.join(tool, "skills", name) for tool in (".claude", ".agents") for name in SKILLS]
POWERSHELL = shutil.which("powershell") or shutil.which("pwsh")


def find_bash():
    git = shutil.which("git")
    if os.name == "nt" and git:
        root = os.path.dirname(os.path.dirname(os.path.realpath(git)))
        for rel in (("usr", "bin", "bash.exe"), ("bin", "bash.exe")):
            for base in (root, os.path.dirname(root)):
                if os.path.isfile(os.path.join(base, *rel)):
                    return os.path.join(base, *rel)
    found = shutil.which("bash")
    if found and "system32" in found.lower():
        return None
    return found


BASH = find_bash()


def is_link(path):
    if os.path.islink(path):
        return True
    check = getattr(os.path, "isjunction", None)
    if check is not None:
        return check(path)
    try:
        os.readlink(path)
        return True
    except (OSError, ValueError):
        return False


def remove_tree(path):
    for rel in LINKS:
        link = os.path.join(path, rel)
        if is_link(link):
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "rmdir", link], check=True)
            else:
                os.unlink(link)
    shutil.rmtree(path)


def run_ps1(target, dry=False):
    cmd = [POWERSHELL, "-NoProfile", "-NonInteractive", "-File",
           os.path.join(PACKAGE, "install.ps1"), "-Target", target]
    if dry:
        cmd.append("-WhatIf")
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120)


def run_sh(target, dry=False):
    cmd = [BASH, os.path.join(PACKAGE, "install.sh").replace("\\", "/")]
    if dry:
        cmd.append("--dry-run")
    cmd.append(target.replace("\\", "/"))
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120)


class InstallerCases:
    runner = None

    def setUp(self):
        self.target = tempfile.mkdtemp(prefix="lite install ")
        self.addCleanup(remove_tree, self.target)

    def install(self, dry=False):
        result = type(self).runner(self.target, dry)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def path(self, rel):
        return os.path.join(self.target, rel)

    def test_fresh_install_copies_files_and_links_skills(self):
        out = self.install()
        for rel in ("AGENTS.md", "CLAUDE.md", "TASKS.md", "IDEA_INBOX.md", ".gitignore",
                    ".claude/agents/reviewer.md", "templates/BLUEPRINT_TQ.md",
                    "docs/era-mini-lite/LICENSE", "docs/era-mini-lite/NOTICE.md",
                    "skills/surgeon-editor/SKILL.md", "skills/surgeon-editor/scripts/SK005_overwrite_detector.py"):
            self.assertTrue(os.path.isfile(self.path(rel)), rel)
        for rel in ("README.md", "install.ps1", "install.sh", "BLUEPRINT_TQ_ERAMini_Lite.md", "tests"):
            self.assertFalse(os.path.exists(self.path(rel)), rel)
        for rel in LINKS:
            link = self.path(rel)
            self.assertTrue(is_link(link), rel)
            real = self.path(os.path.join("skills", os.path.basename(rel)))
            self.assertEqual(os.path.realpath(link).lower(), os.path.realpath(real).lower())
            self.assertTrue(os.path.isfile(os.path.join(link, "SKILL.md")), rel)
        self.assertIn("_scratch/", out)

    def test_second_run_changes_nothing(self):
        self.install()
        out = self.install()
        self.assertNotIn("copied", out)
        self.assertNotIn("linked ", out)
        self.assertEqual(out.count("already linked"), len(LINKS))

    def test_existing_files_are_not_overwritten(self):
        with open(self.path("AGENTS.md"), "w", encoding="utf-8") as f:
            f.write("mine\n")
        with open(self.path(".gitignore"), "w", encoding="utf-8") as f:
            f.write("node_modules/\n")
        out = self.install()
        with open(self.path("AGENTS.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "mine\n")
        with open(self.path(".gitignore"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "node_modules/\n")
        self.assertIn("AGENTS.md (already exists)", out)
        self.assertIn("_scratch/*", out)

    def test_crlf_gitignore_lines_are_recognised(self):
        with open(os.path.join(PACKAGE, ".gitignore"), encoding="utf-8") as f:
            lines = f.read().splitlines()
        with open(self.path(".gitignore"), "w", encoding="utf-8", newline="\r\n") as f:
            f.write("\n".join(lines) + "\n")
        out = self.install()
        self.assertIn(".gitignore (has every line it needs)", out)

    def test_real_skill_folder_is_left_alone(self):
        own = self.path(os.path.join(".claude", "skills", "surgeon-editor", "own.txt"))
        os.makedirs(os.path.dirname(own))
        with open(own, "w", encoding="utf-8") as f:
            f.write("keep\n")
        out = self.install()
        self.assertFalse(is_link(os.path.dirname(own)))
        with open(own, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep\n")
        self.assertIn("warning", out)

    def test_dry_run_writes_nothing(self):
        out = self.install(dry=True)
        self.assertEqual(os.listdir(self.target), [])
        self.assertIn("would", out)

    def test_never_installs_into_a_folder_inside_the_package(self):
        inside = os.path.join(PACKAGE, "templates")
        before = sorted(os.listdir(inside))
        result = type(self).runner(inside, False)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("inside the package folder", result.stdout + result.stderr)
        self.assertEqual(sorted(os.listdir(inside)), before)


@unittest.skipUnless(os.name == "nt" and POWERSHELL, "install.ps1 needs Windows PowerShell")
class PowerShellInstallTest(InstallerCases, unittest.TestCase):
    runner = staticmethod(run_ps1)


@unittest.skipUnless(BASH, "install.sh needs bash")
class BashInstallTest(InstallerCases, unittest.TestCase):
    runner = staticmethod(run_sh)


@unittest.skipUnless(os.name == "nt" and POWERSHELL and BASH, "needs Windows PowerShell and bash")
class CrossInstallerTest(unittest.TestCase):
    def test_ps1_accepts_links_made_by_sh(self):
        target = tempfile.mkdtemp(prefix="lite_install_")
        self.addCleanup(remove_tree, target)
        self.assertEqual(run_sh(target).returncode, 0)
        result = run_ps1(target)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("already linked"), len(LINKS))

    def test_sh_accepts_links_made_by_ps1(self):
        target = tempfile.mkdtemp(prefix="lite install ")
        self.addCleanup(remove_tree, target)
        self.assertEqual(run_ps1(target).returncode, 0)
        result = run_sh(target)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("already linked"), len(LINKS))


if __name__ == "__main__":
    unittest.main()
