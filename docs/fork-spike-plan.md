# Phase 0.5 — Mobile Harness fork spike (decided 2026-12-25)

Wizi's decision (voice, 2026-12-25 ~02:34 CAT): not the simple wrapper —
fork Mobile Harness, make it effective, and test whether Antigravity
inside it works on the FreeLLMAPI pool as proven in Termux (Phase 0).

## What "fork" means here

Mobile Harness (techjarves/Mobile-Harness) is MIT-licensed. A GitHub
fork of a public repo stays public, and this project is private and
personal, so instead: copy the code into this private repo (vendored,
e.g. `app-mobile-harness/`), keep the MIT LICENSE and attribution,
change applicationId from `com.jarves.mh` to our own, rebrand later.
Same result as a fork, but private.

Inspected commit: `60e1172` (2026-11-30). Kotlin 2.2.21, Compose,
compileSdk 36, minSdk 28, JVM 17. Build needs JDK 17 + Android SDK 36
(not yet installed on Muse's machine; install locally or use GitHub
Actions on the private repo).

## Why it should work (code inspection, 2026-12-25)

- `AntigravityRuntimeBridge.kt` launches official `agy` headless
  (stream-json in/out) inside its Ubuntu PRoot, passing an **empty
  environment map** (`emptyMap()`) in both `hello()` and
  `startSession()`. Patch point: pass
  `GEMINI_API_KEY=<FreeLLMAPI unified key>` and
  `GOOGLE_GEMINI_BASE_URL=http://localhost:3001`.
- Write `{"modelProvider":"gemini"}` to
  `<rootfs>/root/.gemini/antigravity-cli/settings.json` before launch —
  same config proven in Termux.
- UI auth gates: `MainViewModel.kt` checks
  `AntigravityAuthStatus.SIGNED_IN` in several places (task start,
  model refresh). Add an API-key mode state that bypasses Google
  sign-in; model list then comes from FreeLLMAPI catalog / fixed
  Gemini names that FreeLLMAPI maps.
- FreeLLMAPI location, spike v1: keep using the Termux FreeLLMAPI on
  localhost:3001 (proven). Android loopback is shared across apps and
  PRoot shares the host network, so the forked app can reach it.
  Embedding FreeLLMAPI inside the app (Node 22+ in its Ubuntu 20.04)
  is the standalone step after the spike passes.
- Keep `--dangerously-skip-permissions` for headless mode (code notes
  headless rejects permission control responses); rely on workspace
  checkpoints; personal use only. Revisit if `agy` gains a headless
  approval channel.

## Spike test (pass/fail)

1. Minimal patch only: env injection + settings.json + auth-gate
   bypass + applicationId change. No rebrand, no embedded FreeLLMAPI.
2. Build debug APK, sideload on POCO X7 Pro (inspect-then-decide:
   we built it, source is the inspected commit + our patch).
3. Install Antigravity runtime inside the app (its pinned online
   download of official `agy`), start Termux FreeLLMAPI.
4. In-app task: create hello.py printing "Phase 0 proof works", run
   it, show output — same task as Phase 0.
5. Verify in FreeLLMAPI dashboard which provider served it; confirm
   no Google sign-in was required and no plan quota used.

Pass → embed FreeLLMAPI + provider-key screens + model mapping UI,
then hardening. Fail → record exactly where (headless API-key mode,
event parsing, PRoot), fall back to simple wrapper plan.

## Known unknowns

- Headless stream-json `agy` in API-key mode (Phase 0 proved TUI mode).
- Event parser / friendly-error handling assuming OAuth account.
- PRoot performance on larger projects; HyperOS background behavior.
- Model IDs the app sends vs names FreeLLMAPI maps well for tool calls.
