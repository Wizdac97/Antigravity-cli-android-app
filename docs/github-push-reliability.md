# GitHub push reliability

The FreeLLMAPI APK is built from the pinned upstream Mobile Harness source plus two build-time patches:

1. `mobile-harness-freellmapi-spike.patch` adds the FreeLLMAPI app identity and API-key mode.
2. `scripts/apply-github-git-push-fix.py` adds GitHub CLI credential-helper setup and safe fetch/rebase/push behavior to the Files tab Commit & Push operation.

## What the push path guarantees

- GitHub device login and restored sessions both run `gh auth setup-git`.
- A GitHub HTTPS remote is checked for a valid app-local `gh` session before attempting a push.
- SSH GitHub remotes are normalized to HTTPS so GitHub CLI can provide credentials.
- The operation fetches `origin` before pushing and checks the matching remote branch.
- If the remote has commits missing locally, local commits are rebased onto the remote branch.
- A rebase conflict stops the operation and gives explicit continue/abort instructions. The operation never force-pushes.
- A detached HEAD, missing origin, failed fetch, missing CLI, or disconnected GitHub account produces a specific error rather than a generic push failure.

## App separation matters

Android applications with different application IDs have separate private files and Linux runtime homes. Signing into GitHub in the FreeLLMAPI APK does not sign in the separately installed upstream Mobile Harness APK. Each installation must complete GitHub device login once.

The build-time patch changes the FreeLLMAPI fork APK only. The upstream `techjarves/Mobile-Harness` repository is checked out at a pinned commit and is not modified by this workflow. To ship the same behavior in the standalone upstream app, the patch must be accepted upstream or applied in the build pipeline that produces that app.

## Credential storage note

The current upstream Android PRoot runtime does not provide a Linux Secret Service/keyring. The existing integration therefore uses GitHub CLI explicit insecure-storage mode inside the app-private Linux home. Android app sandboxing isolates that data from other apps, but this is not equivalent to Android Keystore encryption. Do not export or print the token, do not place it in project files, and disconnect GitHub from the app if the device is shared. A future Android Keystore-backed credential bridge is the stronger long-term design.

## Build-time regression guard

`scripts/verify-github-git-push-fix.py` checks the patched Kotlin source for authentication, fetch, divergence, rebase, conflict-recovery, and non-force-push safeguards. The release workflow runs this check immediately after applying the patch, before compiling the APK.
