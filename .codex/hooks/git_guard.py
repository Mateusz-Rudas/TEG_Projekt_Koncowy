"""Hook PreToolUse: blokuje agentowi operacje git zmieniające repozytorium.

Z gita przepuszczane są tylko status, diff, log i show; gh jest blokowane w całości.
Kod wyjścia 2 oznacza dla Claude Code odmowę, a stderr trafia do agenta.

Hook chroni przed pomyłką, nie przed celowym obejściem: nie wykryje np.
komendy ukrytej w zmiennej, w skrypcie albo w kodzie Pythona.
"""

import json
import os
import re
import shlex
import sys

ALLOWED_SUBCOMMANDS = {"status", "diff", "log", "show"}
SHELLS = {"bash", "sh", "zsh", "eval"}
MENTIONS_GIT = re.compile(r"\b(git|gh)\b", re.IGNORECASE)


def _tokenize(command):
    lexer = shlex.shlex(command.replace("`", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    return list(lexer)


def _program(token):
    # System plików macOS zwykle ignoruje wielkość liter, więc "GIT" też działa.
    return os.path.basename(token).lower()


def _check_git(args):
    """Sprawdza argumenty następujące po słowie "git"."""
    index = 0
    while index < len(args):
        if args[index] == "--no-pager":
            index += 1
        elif args[index] == "-C":
            index += 2
        else:
            break

    subcommand = args[index] if index < len(args) else ""
    if subcommand == "--version":
        return None
    if subcommand not in ALLOWED_SUBCOMMANDS:
        return f"git {subcommand}".strip()

    for arg in args[index + 1 :]:
        if arg in {";", "&", "&&", "|", "||", "(", ")"}:
            break
        if arg.startswith("--output"):
            return f"git {subcommand} --output"
    return None


def find_violation(command):
    """Zwraca opis zablokowanej operacji albo None, gdy komenda jest dozwolona."""
    # Powłoka skleja linie zakończone ukośnikiem.
    command = command.replace("\\\n", "")
    try:
        tokens = _tokenize(command)
    except ValueError:
        # Nie umiemy rozebrać komendy: blokujemy, jeśli w ogóle wspomina o git/gh.
        return "nieczytelna komenda z git/gh" if MENTIONS_GIT.search(command) else None

    runs_shell = any(_program(token) in SHELLS for token in tokens)

    for index, token in enumerate(tokens):
        # Komenda zagnieżdżona w cudzysłowie: bash -c "..." albo "$(...)".
        nested = "$(" in token or (runs_shell and any(c.isspace() for c in token))
        if nested and token != command:
            violation = find_violation(token.replace("$(", " ( "))
            if violation:
                return violation

        if _program(token) == "gh":
            return "gh"
        if _program(token) == "git":
            violation = _check_git(tokens[index + 1 :])
            if violation:
                return violation
    return None


def main():
    try:
        payload = json.load(sys.stdin)
        command = payload.get("tool_input", {}).get("command", "")
        violation = find_violation(command)
    except Exception as error:  # błąd hooka nie może przepuścić komendy
        print(f"git_guard: błąd hooka, komenda zablokowana: {error}", file=sys.stderr)
        return 2

    if violation:
        print(
            f"Zablokowane ({violation}). Operacje zmieniające repozytorium wykonuje "
            "tylko zespół. Podaj komendy do skopiowania zamiast je uruchamiać.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
