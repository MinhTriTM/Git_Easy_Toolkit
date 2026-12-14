"""Hoi quy SEC-2026-12-14-394: chuoi doc phai la mot doi so duy nhat, shell=False."""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import git_tool
import git_toolkit

PAYLOADS = ['x" ; echo PWNED ; echo "', '$(echo PWNED)', '& calc', 'a|calc', '`echo PWNED`']


class TestValidators(unittest.TestCase):
    def test_valid_urls(self):
        for url in ("https://github.com/MinhTriTM/Git_Easy_Toolkit.git",
                    "ssh://git@github.com/MinhTriTM/repo.git",
                    "git@github.com:MinhTriTM/repo.git"):
            self.assertTrue(git_tool.validate_repo_url(url), url)
            self.assertTrue(git_toolkit.validate_repo_url(url), url)

    def test_malicious_urls_rejected(self):
        for url in PAYLOADS + ["--upload-pack=touch pwned", "-oProxyCommand=calc",
                               "https://example.com/repo.git;echo PWNED",
                               "https://example.com/repo.git&calc",
                               "ext::sh -c calc", ""]:
            self.assertFalse(git_tool.validate_repo_url(url), url)
            self.assertFalse(git_toolkit.validate_repo_url(url), url)

    def test_valid_branches(self):
        for b in ("main", "feature/sec-394", "release-1.2.3"):
            self.assertTrue(git_tool.validate_branch(b), b)
            self.assertTrue(git_toolkit.validate_branch(b), b)

    def test_malicious_branches_rejected(self):
        for b in PAYLOADS + ["--force", "-D", "a..b", "a//b", "a b", "", "main.lock"]:
            self.assertFalse(git_tool.validate_branch(b), b)
            self.assertFalse(git_toolkit.validate_branch(b), b)


class TestListArgs(unittest.TestCase):
    def test_commit_payload_is_single_argument(self):
        for payload in PAYLOADS:
            with mock.patch.object(git_tool.subprocess, "run") as run:
                run.return_value = mock.Mock(returncode=0)
                ok = git_tool.run_git_command(["git", "commit", "-m", payload], "err")
            self.assertTrue(ok)
            args, kwargs = run.call_args
            self.assertEqual(args[0], ["git", "commit", "-m", payload])
            self.assertEqual(len(args[0]), 4)
            self.assertIs(kwargs.get("shell"), False)

    def test_clone_url_is_single_argument_after_dashdash(self):
        url = "https://github.com/MinhTriTM/Git_Easy_Toolkit.git"
        with mock.patch.object(git_tool.subprocess, "run") as run:
            git_tool.run_git_command(["git", "clone", "--", url, "."], "err")
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["git", "clone", "--", url, "."])
        self.assertIs(kwargs.get("shell"), False)

    def test_string_command_rejected_without_running(self):
        with mock.patch.object(git_tool.subprocess, "run") as run:
            ok = git_tool.run_git_command('git commit -m "x" ; echo PWNED', "err")
        self.assertFalse(ok)
        run.assert_not_called()

    def test_toolkit_string_command_rejected(self):
        ok, _ = git_toolkit.run_git_cmd('git pull origin "main" ; echo PWNED', ".")
        self.assertFalse(ok)

    def test_no_shell_true_or_os_system_in_python_sources(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        for name in ("git_tool.py", "git_toolkit.py"):
            src = (root / name).read_text(encoding="utf-8")
            self.assertNotIn("shell=True", src, name)
            self.assertNotIn("os.system", src, name)

    def test_bat_files_validate_and_use_delayed_expansion(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        for name in ("clone.bat", "pull.bat", "push.bat", "init_push.bat", "run.bat"):
            src = (root / name).read_text(encoding="utf-8")
            self.assertIn("EnableDelayedExpansion", src, name)
            self.assertIn("check_forbidden", src, name)


if __name__ == "__main__":
    unittest.main()
