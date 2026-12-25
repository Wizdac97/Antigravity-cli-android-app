#!/usr/bin/env python3
"""Apply the app-private GitHub credential and safe-push integration to Mobile Harness."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: apply-github-git-push-fix.py <MainViewModel.kt>")

path = Path(sys.argv[1])
source = path.read_text(encoding="utf-8")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return text.replace(old, new, 1)


# Finish device-code login only after Git's global credential helper is configured.
source = replace_once(
    source,
    '                    githubAccountLogin() ?: error(str(R.string.vm_github_account_unknown))',
    '''                    val login = githubAccountLogin() ?: error(str(R.string.vm_github_account_unknown))
                    val (setupExit, setupOutput) = runGitHubCli(listOf("auth", "setup-git"))
                    check(setupExit == 0) {
                        setupOutput.ifBlank { "GitHub authenticated, but Git credential helper setup failed." }
                    }
                    login''',
    "GitHub device-login completion",
)

# Repair older saved sessions too; do not show Connected if Git cannot use the token.
refresh_start = source.index("    private suspend fun refreshGitHubConnection()")
refresh_end = source.index("\n    private fun githubCliEnvironment()", refresh_start)
refresh = source[refresh_start:refresh_end]
refresh = replace_once(
    refresh,
    '''        } else {
            preferences.githubLogin = login''',
    '''        } else {
            val (setupExit, setupOutput) = runGitHubCli(listOf("auth", "setup-git"))
            if (setupExit != 0) {
                _state.update {
                    it.copy(
                        githubAuthStatus = GitHubAuthStatus.ERROR,
                        githubLogin = login,
                        githubMessage = setupOutput.ifBlank { "GitHub is connected, but Git credential helper setup failed." },
                    )
                }
                return@withContext
            }
            preferences.githubLogin = login''',
    "existing GitHub session refresh",
)
source = source[:refresh_start] + refresh + source[refresh_end:]

# Commit & Push must use the GitHub CLI credential helper and synchronize safely.
func_start = source.index("internal fun gitCommitAndPushScript(")
func_end = source.index("\n}", func_start) + 2
func = source[func_start:func_end]
func = replace_once(
    func,
    '''        login=""
        if [ -x "$gh" ] && "$gh" auth status >/dev/null 2>&1; then
          "$gh" auth setup-git >/dev/null 2>&1 || true
          login=$("$gh" api user --jq .login 2>/dev/null || true)
        fi''',
    '''        remote_url=$(git remote get-url origin 2>/dev/null) || {
          echo "No 'origin' remote is set. Add one with: git remote add origin <url>"; exit 1;
        }
        # Convert GitHub SSH/HTTP remotes to HTTPS so gh can provide credentials.
        case "$remote_url" in
          git@github.com:*)
            remote_url="https://github.com/${remote_url#git@github.com:}"
            git remote set-url origin "$remote_url" || { echo "Could not normalize GitHub remote URL."; exit 1; }
            ;;
          ssh://git@github.com/*)
            remote_url="https://github.com/${remote_url#ssh://git@github.com/}"
            git remote set-url origin "$remote_url" || { echo "Could not normalize GitHub remote URL."; exit 1; }
            ;;
          http://github.com/*)
            remote_url="https://${remote_url#http://}"
            git remote set-url origin "$remote_url" || { echo "Could not upgrade GitHub remote URL to HTTPS."; exit 1; }
            ;;
        esac
        login=""
        case "$remote_url" in
          https://github.com/*)
            if [ ! -x "$gh" ]; then
              echo "GitHub CLI is not installed. Connect GitHub in this app's Settings."; exit 1
            fi
            if ! "$gh" auth status --hostname github.com >/dev/null 2>&1; then
              echo "GitHub is not connected in this app. Connect GitHub in Settings, then retry."; exit 1
            fi
            "$gh" auth setup-git || { echo "GitHub is signed in, but Git credential helper setup failed."; exit 1; }
            login=$("$gh" api user --jq .login 2>/dev/null || true)
            ;;
        esac''',
    "GitHub remote authentication",
)
func = replace_once(
    func,
    '''        if ! git remote get-url origin >/dev/null 2>&1; then
          echo "No 'origin' remote is set. Add one with: git remote add origin <url>"; exit 1
        fi
        GIT_TERMINAL_PROMPT=0 git push -u origin HEAD''',
    '''        branch=$(git symbolic-ref --quiet --short HEAD) || {
          echo "This checkout is in detached-HEAD state. Switch to a branch before pushing."; exit 1;
        }
        git fetch origin --prune || {
          echo "Could not fetch origin. Check the remote URL, network connection, and GitHub authentication."; exit 1;
        }
        if git show-ref --verify --quiet "refs/remotes/origin/$branch"; then
          if ! git merge-base --is-ancestor "origin/$branch" HEAD; then
            echo "Remote branch has new commits; rebasing local commits onto origin/$branch..."
            if ! git -c rebase.autoStash=true rebase "origin/$branch"; then
              echo "Rebase stopped because of conflicts. Resolve them, then run git rebase --continue (or git rebase --abort). Nothing was force-pushed."; exit 1
            fi
          fi
        fi
        GIT_TERMINAL_PROMPT=0 git push -u origin "$branch"''',
    "safe fetch/rebase/push",
)
source = source[:func_start] + func + source[func_end:]
path.write_text(source, encoding="utf-8")
print("Applied GitHub credential setup and safe push integration.")
