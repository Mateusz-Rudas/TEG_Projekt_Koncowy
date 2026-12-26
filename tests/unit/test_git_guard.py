import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parents[2] / ".claude" / "hooks"
sys.path.insert(0, str(HOOKS_DIR))

from git_guard import find_violation  # noqa: E402

ALLOWED = [
    "git status",
    "git status --short",
    "git diff --stat",
    "git --no-pager log --oneline -5",
    "git -C /tmp/repo show HEAD",
    "git --version",
    "git status && git diff",
    "ls -la",
    'grep -r "git commit" docs',
    "cat .gitignore",
    "echo 'to nie jest komenda",
]

BLOCKED = [
    "git add .",
    "git commit -m x",
    "git push origin main",
    "git init",
    "git branch nowy",
    "git checkout -b feat/x",
    "git -C /tmp/repo commit",
    "git -c alias.x=commit x",
    "GIT commit",
    "/usr/bin/git commit",
    "env git commit",
    "git status; git commit -m x",
    "git status\ngit push",
    "git \\\ncommit",
    "ls && (git reset --hard)",
    "echo $(git push)",
    'echo "$(git push)"',
    "echo `git push`",
    'bash -c "git commit -m x"',
    'echo "git push" | sh',
    "git diff --output=plik.txt",
    "gh pr create",
    "git commit -m 'niedomkniety",
]


class FindViolationTest(unittest.TestCase):
    def test_allowed_commands_pass(self):
        for command in ALLOWED:
            with self.subTest(command=command):
                self.assertIsNone(find_violation(command))

    def test_state_changing_commands_are_blocked(self):
        for command in BLOCKED:
            with self.subTest(command=command):
                self.assertIsNotNone(find_violation(command))


class HookProcessTest(unittest.TestCase):
    def run_hook(self, stdin):
        return subprocess.run(
            [sys.executable, str(HOOKS_DIR / "git_guard.py")],
            input=stdin,
            capture_output=True,
            text=True,
        ).returncode

    def test_exit_codes(self):
        for command, expected in [("git status", 0), ("git commit -m x", 2)]:
            with self.subTest(command=command):
                payload = json.dumps({"tool_input": {"command": command}})
                self.assertEqual(self.run_hook(payload), expected)

    def test_invalid_input_is_blocked(self):
        self.assertEqual(self.run_hook("to nie jest JSON"), 2)


if __name__ == "__main__":
    unittest.main()
