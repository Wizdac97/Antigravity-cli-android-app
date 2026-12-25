#!/usr/bin/env python3
"""Fail the Android build if the patched Mobile Harness loses GitHub push safeguards."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: verify-github-git-push-fix.py <MainViewModel.kt>")

source = Path(sys.argv[1]).read_text(encoding="utf-8")
required = {
    "credential helper is configured after device login": 'listOf("auth", "setup-git")',
    "remote refs are refreshed before pushing": "git fetch origin --prune",
    "divergence is detected without force pushing": "git merge-base --is-ancestor",
    "local commits are rebased onto the remote": "git -c rebase.autoStash=true rebase",
    "conflicts have a safe recovery path": "git rebase --continue (or git rebase --abort)",
    "push targets the current branch explicitly": "git push -u origin",
    "GitHub authentication is checked before pushing": "GitHub is not connected in this app.",
}
missing = [description for description, marker in required.items() if marker not in source]
if missing:
    for item in missing:
        print(f"Missing GitHub push safeguard: {item}", file=sys.stderr)
    raise SystemExit(1)

push_section_start = source.find("internal fun gitCommitAndPushScript(")
if push_section_start < 0:
    raise SystemExit("Missing Files tab commit-and-push script.")
push_section = source[push_section_start:]
if "git push --force" in push_section or "git push -f " in push_section:
    raise SystemExit("Unsafe force-push command found in commit-and-push script.")

print("GitHub push regression checks passed: auth, fetch, divergence, rebase, conflict recovery, and non-force push.")
