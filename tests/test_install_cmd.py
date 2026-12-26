"""Tests for install.cmd, the plain cmd.exe installer for Windows (standard library only).

Run from the package folder:  python -B -m unittest discover -s tests -v

Helper map:
- PACKAGE               package folder (parent of tests/)
- LINKS                 the four links install.cmd must make
- POWERSHELL            Windows PowerShell, only for the "accepts links made by install.ps1" case
- is_junction(path)     True for a directory junction or symlink
- remove_tree(path)     remove links first (cmd /c rmdir), then the folder
- copy_package(dest)    copy the package (no links, caches or tests) into dest
- subst_drive(case, folder)
                        a free drive letter mapped to folder with subst, unmapped when the case ends
- run_cmd(pkg, args, stdin)
                        run install.cmd from the package folder pkg through cmd /c; returns
                        (returncode, output) with output decoded as UTF-8
- InstallCmdTest.junction(name, real)
                        junction in the test root folder, removed with cmd /c rmdir when the case ends
- InstallCmdTest        the cases; the package copy and every target live in folders whose
                        names have a space and Vietnamese letters; one case also uses a
                        project folder named "dự án (a&b)"
"""
import os
import shutil
import subprocess
import tempfile
import unittest

PACKAGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = ("kiss-trimmer", "surgeon-editor")
LINKS = [os.path.join(tool, "skills", name) for tool in (".claude", ".agents") for name in SKILLS]
POWERSHELL = shutil.which("powershell")


def is_junction(path):
    check = getattr(os.path, "isjunction", None)
    if check is not None and check(path):
        return True
    return os.path.islink(path)


def remove_tree(path):
    for rel in LINKS:
        link = os.path.join(path, rel)
        if is_junction(link):
            subprocess.run(["cmd", "/c", "rmdir", link], check=True)
    shutil.rmtree(path)


def copy_package(dest):
    def skip(folder, names):
        drop = {"__pycache__", ".pytest_cache", "tests"}
        if os.path.basename(folder) in (".claude", ".agents"):
            drop.add("skills")
        return [n for n in names if n in drop]
    shutil.copytree(PACKAGE, dest, ignore=skip)


def subst_drive(case, folder):
    if not shutil.which("subst"):
        case.skipTest("needs subst")
    for letter in "QRTUVWYPONMLKJ":
        drive = letter + ":"
        if not os.path.exists(drive + "\\") and subprocess.run(["subst", drive, folder]).returncode == 0:
            case.addCleanup(subprocess.run, ["subst", drive, "/d"])
            return drive
    case.skipTest("no free drive letter")


def run_cmd(pkg, args, stdin=""):
    # ".\install.cmd": cmd may be set not to search the current folder for commands.
    result = subprocess.run(["cmd", "/c", ".\\install.cmd"] + list(args), cwd=pkg,
                            input=stdin.encode("utf-8"), capture_output=True, timeout=180)
    out = (result.stdout + result.stderr).decode("utf-8", "replace")
    return result.returncode, out


@unittest.skipUnless(os.name == "nt", "install.cmd is for Windows")
class InstallCmdTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp(prefix="lite cmd ")
        cls.pkg = os.path.join(cls.root, "gói cài thử")
        copy_package(cls.pkg)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root)

    def setUp(self):
        self.target = tempfile.mkdtemp(prefix="dự án ", dir=self.root)
        self.addCleanup(remove_tree, self.target)

    def install(self, *extra, stdin=""):
        code, out = run_cmd(self.pkg, list(extra) + [self.target], stdin)
        self.assertEqual(code, 0, out)
        return out

    def path(self, rel):
        return os.path.join(self.target, rel)

    def write(self, rel, text, newline=None):
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "w", encoding="utf-8", newline=newline) as f:
            f.write(text)

    def read(self, rel):
        with open(self.path(rel), encoding="utf-8") as f:
            return f.read()

    def test_fresh_install_copies_files_and_links_skills(self):
        out = self.install()
        for rel in ("AGENTS.md", "CLAUDE.md", "TASKS.md", "IDEA_INBOX.md", ".gitignore", ".gitattributes",
                    ".claude/agents/reviewer.md", "docs/CODEX_REVIEW.md", "docs/vi/AGENTS.vi.md",
                    "templates/BLUEPRINT_TQ.md", "_playground/.gitkeep", "_scratch/.gitkeep",
                    "docs/era-mini-lite/LICENSE", "docs/era-mini-lite/NOTICE.md",
                    "skills/surgeon-editor/SKILL.md", "skills/surgeon-editor/scripts/SK005_overwrite_detector.py"):
            self.assertTrue(os.path.isfile(self.path(rel)), rel)
        for rel in ("README.md", "INSTALL_FOR_AI.md", "install.cmd", "install.ps1", "install.sh", "CHANGELOG.md",
                    "BLUEPRINT_TQ_ERAMini_Lite.md", "tests", "LICENSE", "NOTICE.md"):
            self.assertFalse(os.path.exists(self.path(rel)), rel)
        with open(os.path.join(self.pkg, "AGENTS.md"), "rb") as a, open(self.path("AGENTS.md"), "rb") as b:
            self.assertEqual(b.read(), a.read())
        for rel in LINKS:
            link = self.path(rel)
            self.assertTrue(is_junction(link), rel)
            real = self.path(os.path.join("skills", os.path.basename(rel)))
            self.assertEqual(os.path.realpath(link).lower(), os.path.realpath(real).lower())
            self.assertTrue(os.path.isfile(os.path.join(link, "SKILL.md")), rel)
        self.assertIn("ERA Mini Lite -> " + self.target, out)
        self.assertIn("_scratch/", out)

    def test_second_run_changes_nothing(self):
        self.install()
        out = self.install()
        self.assertNotIn("copied", out)
        self.assertNotIn("linked ", out)
        self.assertNotIn("warning", out)
        self.assertEqual(out.count("already linked"), len(LINKS))
        self.assertIn(".gitignore (has every line it needs)", out)
        self.assertIn(".gitattributes (has every line it needs)", out)

    def test_existing_files_are_not_overwritten(self):
        self.write("AGENTS.md", "mine\n")
        self.write(".gitignore", "node_modules/\n.env\n")
        out = self.install()
        self.assertEqual(self.read("AGENTS.md"), "mine\n")
        self.assertEqual(self.read(".gitignore"), "node_modules/\n.env\n")
        self.assertIn("skipped  AGENTS.md (already exists)", out)
        self.assertIn(".gitignore already exists and was not changed", out)
        self.assertIn("           _scratch/*", out)
        self.assertIn("           !_scratch/.gitkeep", out)
        self.assertNotIn("           .env\n", out.replace("\r\n", "\n"))

    def test_crlf_gitignore_lines_are_recognised(self):
        with open(os.path.join(self.pkg, ".gitignore"), encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.write(".gitignore", "\n".join(lines) + "\n", newline="\r\n")
        out = self.install()
        self.assertIn(".gitignore (has every line it needs)", out)

    def test_real_skill_folder_is_left_alone(self):
        self.write(".claude/skills/surgeon-editor/own.txt", "keep\n")
        out = self.install()
        self.assertFalse(is_junction(self.path(".claude/skills/surgeon-editor")))
        self.assertEqual(self.read(".claude/skills/surgeon-editor/own.txt"), "keep\n")
        self.assertIn("warning  .claude/skills/surgeon-editor is a real folder", out)
        self.assertEqual(out.count("linked   "), len(LINKS) - 1)

    def test_dry_run_writes_nothing(self):
        out = self.install("--dry-run")
        self.assertEqual(os.listdir(self.target), [])
        self.assertIn("would    copy AGENTS.md", out)
        self.assertIn("would    link .claude/skills/surgeon-editor -> skills/surgeon-editor", out)
        self.assertIn("Dry run finished: nothing was written.", out)

    @unittest.skipUnless(POWERSHELL, "needs Windows PowerShell")
    def test_accepts_links_made_by_install_ps1(self):
        ps1 = subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-File",
                              os.path.join(self.pkg, "install.ps1"), "-Target", self.target],
                             capture_output=True, timeout=180)
        if ps1.returncode != 0:
            self.skipTest("install.ps1 cannot run here (execution policy)")
        out = self.install()
        self.assertEqual(out.count("already linked"), len(LINKS), out)

    def test_no_argument_asks_and_empty_answer_installs_nothing(self):
        code, out = run_cmd(self.pkg, [], stdin="\n")
        self.assertEqual(code, 0, out)
        self.assertIn("Project folder:", out)
        self.assertIn("Usage:", out)
        self.assertEqual(os.listdir(self.target), [])

    def test_no_argument_installs_into_the_folder_typed(self):
        code, out = run_cmd(self.pkg, [], stdin='"%s"\n' % self.target)
        self.assertEqual(code, 0, out)
        self.assertTrue(os.path.isfile(self.path("AGENTS.md")))
        self.assertEqual(out.count("linked   "), len(LINKS))

    def test_never_installs_into_the_package_folder(self):
        before = sorted(os.listdir(self.pkg))
        code, out = run_cmd(self.pkg, [self.pkg])
        self.assertEqual(code, 1, out)
        self.assertIn("the target is the package folder itself", out)
        self.assertEqual(sorted(os.listdir(self.pkg)), before)

    def test_never_installs_into_a_folder_inside_the_package(self):
        inside = os.path.join(self.pkg, "templates")
        before = sorted(os.listdir(inside))
        code, out = run_cmd(self.pkg, [inside])
        self.assertEqual(code, 1, out)
        self.assertIn("the target is inside the package folder", out)
        self.assertEqual(sorted(os.listdir(inside)), before)

    def junction(self, name, real):
        link = os.path.join(self.root, name)
        subprocess.run(["cmd", "/c", "mklink", "/J", link, real], check=True, capture_output=True)
        self.addCleanup(subprocess.run, ["cmd", "/c", "rmdir", link], check=True)
        return link

    def test_never_installs_through_a_junction_into_the_package(self):
        inside = os.path.join(self.pkg, "templates")
        before, top = sorted(os.listdir(inside)), sorted(os.listdir(self.pkg))
        for target, words in ((self.junction("nối mẫu", inside), "inside the package folder"),
                              (os.path.join(self.junction("nối gói", self.pkg), "skills"), "inside the package folder"),
                              (os.path.join(self.root, "NỐI GÓI", "templates"), "inside the package folder"),
                              (self.junction("gói (a&b)", self.pkg), "the package folder itself")):
            code, out = run_cmd(self.pkg, [target])
            self.assertEqual(code, 1, out)
            self.assertIn("the target is " + words, out)
        self.assertEqual(sorted(os.listdir(inside)), before)
        self.assertEqual(sorted(os.listdir(self.pkg)), top)

    def test_package_at_a_drive_root(self):
        drive = subst_drive(self, self.pkg) + "\\"
        code, out = run_cmd(drive, [drive + "templates"])
        self.assertEqual(code, 1, out)
        self.assertIn("the target is inside the package folder", out)
        code, out = run_cmd(drive, [self.target])
        self.assertEqual(code, 0, out)
        for rel in ("AGENTS.md", "skills/surgeon-editor/SKILL.md", "skills/surgeon-editor/scripts/SK005_overwrite_detector.py"):
            self.assertTrue(os.path.isfile(self.path(rel)), rel)
        self.assertEqual(out.count("linked   "), len(LINKS), out)

    def test_project_path_with_brackets_and_ampersand(self):
        special = os.path.join(self.target, "dự án (a&b)")
        os.makedirs(special)
        self.addCleanup(remove_tree, special)
        code, out = run_cmd(self.pkg, [special])
        self.assertEqual(code, 0, out)
        self.assertIn("Done.", out)
        for rel in ("AGENTS.md", "CLAUDE.md", "skills/surgeon-editor/SKILL.md", "docs/era-mini-lite/LICENSE"):
            self.assertTrue(os.path.isfile(os.path.join(special, rel)), rel)
        for rel in LINKS:
            self.assertTrue(os.path.isfile(os.path.join(special, rel, "SKILL.md")), rel)
        code, out = run_cmd(self.pkg, [special])
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("already linked"), len(LINKS), out)

    def test_gitignore_lines_with_quotes_and_symbols(self):
        with open(os.path.join(self.pkg, ".gitignore"), encoding="utf-8") as f:
            needed = f.read()
        odd = 'say "hi" & echo LEAKED\n"odd\n.env"\n) & echo LEAKED\n%PATH%\n!x!\n^&\n" == "\n'
        self.write(".gitignore", odd + needed)
        self.write(".gitattributes", "*.md text\n")
        out = self.install()
        self.assertIn(".gitignore (has every line it needs)", out)
        self.assertIn(".gitattributes already exists and was not changed", out)
        self.assertNotIn("LEAKED", out)
        self.assertEqual(self.read(".gitignore"), odd + needed)

    def test_missing_target_and_unknown_option_fail(self):
        code, out = run_cmd(self.pkg, [os.path.join(self.target, "không có")])
        self.assertEqual(code, 1, out)
        self.assertIn("target folder not found", out)
        code, out = run_cmd(self.pkg, ["--force", self.target])
        self.assertEqual(code, 2, out)
        self.assertEqual(os.listdir(self.target), [])

    def test_script_is_plain_batch_with_crlf(self):
        with open(os.path.join(PACKAGE, "install.cmd"), "rb") as f:
            data = f.read()
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))
        commands = [line.strip().lower() for line in data.split(b"\r\n")]
        commands = b"\n".join(line for line in commands if not line.startswith(b"rem"))
        for word in (b"powershell", b"pwsh", b"executionpolicy", b"unblock-file", b"reg add", b"reg.exe"):
            self.assertNotIn(word, commands, word)


if __name__ == "__main__":
    unittest.main()
