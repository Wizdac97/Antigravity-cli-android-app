You are a coding agent. Your one job: produce a working test APK (a
"spike") of a personal Android app, by forking the open-source
Mobile Harness app and patching its Antigravity integration to use a
local FreeLLMAPI pool instead of a Google account. Read everything
below before writing code. Do not re-derive what is already proven,
and do not expand scope beyond the spike.

## Repository links (start here)

- **The user's private project repo:**
  https://github.com/Wizdac97/Antigravity-cli-android-app
  (private, personal use only — Phase 0 evidence, spike plan, and
  this prompt at `docs/handoff-prompt-fork-spike.md`:
  https://github.com/Wizdac97/Antigravity-cli-android-app/blob/main/docs/handoff-prompt-fork-spike.md
  — you need the user to grant you access; never make it public)
- **Mobile Harness, the app to fork:**
  https://github.com/techjarves/Mobile-Harness
  (public, MIT licensed — clone this as the base; do not use
  GitHub's fork button into a public repo, copy the code into the
  private project instead)

## Who this is for / purpose of the app

- One user only ("wizi"), personal use, not for publishing or sale.
  Target device: POCO X7 Pro (ARM64, Android, HyperOS).
- Goal: run Google's Antigravity CLI (`agy`) on the phone with model
  quota coming from FreeLLMAPI — a local gateway that pools free
  tiers from many providers (Gemini API, Groq, Cerebras, OpenRouter,
  etc.) — instead of Google's small free Antigravity account quota.
- End state (later, NOT this task): an effective full app. This task
  is only the proof spike: does Antigravity inside Mobile Harness
  work in API-key mode against the local pool?

## Where we stand (already proven on the phone, 2026-12-25)

Phase 0 is DONE in Termux on the POCO X7 Pro:

- F-Droid Termux, `agy 1.5.18` installed, FreeLLMAPI running locally:
  dashboard `http://localhost:5173`, API `http://localhost:3001`.
- `agy` in Gemini API-key mode completed a real agent task through
  the pool (created `hello.py`, ran it with python3, printed
  "Phase 0 proof works") with NO Google sign-in and NO Antigravity
  plan quota. File-write and shell tool calls both worked.
- The exact config that worked:
  - File `~/.gemini/antigravity-cli/settings.json` containing
    `{"modelProvider":"gemini"}` (required — the API key alone does
    nothing without this).
  - Env `GEMINI_API_KEY=<FreeLLMAPI unified key>` (format
    `freellmapi-...`, 59 chars).
  - Env `GOOGLE_GEMINI_BASE_URL=http://localhost:3001` — root URL,
    NO `/v1beta` suffix; `agy` appends
    `/v1beta/models/<model>:streamGenerateContent` itself.
  - FreeLLMAPI natively speaks Gemini wire format
    (`generateContent`, `streamGenerateContent`, `countTokens`,
    model listing under `/v1beta`). No translation proxy needed.
- The pool needs real provider keys to be reliable (Google AI Studio
  + OpenRouter keys are already added and healthy in the user's
  FreeLLMAPI). No-key providers alone stall mid-task. That part is
  already handled on the phone; you do not touch provider keys.
- Private project repo: `Wizdac97/Antigravity-cli-android-app`
  (docs, Phase 0 evidence, spike plan). Use it only if the user
  grants you access; otherwise work in a fresh local folder and
  deliver the APK + a patch/diff. NEVER make anything public.

## The base app to fork

- Upstream: `https://github.com/techjarves/Mobile-Harness`
  (MIT licensed — keep the LICENSE file and attribution).
  Inspected commit: `60e1172` (2026-11-30). If you clone a newer
  commit, say so and re-verify the patch points below.
- Kotlin 2.2.21, Jetpack Compose, compileSdk 36, minSdk 28, JVM 17,
  Gradle wrapper included, app versionName 1.0.11,
  applicationId `com.jarves.mh`.
- It embeds its own Ubuntu 20.04 PRoot Linux subsystem (no Termux or
  root needed), with terminal, file editor, web preview, project
  sessions, checkpoints, foreground runtime service, and
  Keystore-backed API-key storage (`data/ApiKeyVault.kt`).
- It already integrates the official Antigravity CLI, but ONLY via
  Google OAuth sign-in. There is currently zero support for
  `GEMINI_API_KEY`, `GOOGLE_GEMINI_BASE_URL`, or `modelProvider`.
  That is exactly what you add.
- Note: a GitHub fork of a public repo stays public, and this
  project is private. So do NOT use GitHub's fork button into a
  public repo. Copy/clone the code into the private project (or a
  local folder), keep MIT attribution. Same result, private.

## Exact patch points (verified by code inspection)

1. `app/src/main/java/com/jarves/mh/runtime/AntigravityRuntimeBridge.kt`
   - `hello()` (~line 205) and `startSession()` (~line 313) launch
     `agy` headless (stream-json in/out) via
     `installer.process(..., emptyMap(), command)` — the environment
     map is EMPTY in both. Replace `emptyMap()` with a map containing
     `GEMINI_API_KEY` (the user's FreeLLMAPI unified key, from secure
     storage — see below) and
     `GOOGLE_GEMINI_BASE_URL` (default `http://127.0.0.1:3001`).
   - It already parses `agy` stream-json events, tool activity,
     results, errors, conversation IDs. Keep that. Check its
     friendly-error mapping: it assumes OAuth errors like
     "authentication required. run 'agy' to log in" — in API-key
     mode, surface the real error instead of telling the user to
     sign in.
   - Tasks launch with `--dangerously-skip-permissions` (headless
     mode cannot do permission prompts). Keep it for the spike;
     personal use, checkpoints exist. Note it in your report.
2. Settings file inside the guest rootfs:
   - Guest home is `/root`; on the Android side that is
     `context.filesDir/runtime/ubuntu/root/` (see
     `AntigravityAuthController.officialCredentialFile()`:
     `runtime/ubuntu/root/.gemini/antigravity-cli/antigravity-oauth-token`).
   - Before launching `agy` (hello, session, models), ensure
     `runtime/ubuntu/root/.gemini/antigravity-cli/settings.json`
     exists and contains `"modelProvider":"gemini"`. Merge with any
     existing JSON instead of blindly overwriting other keys.
3. Auth gates in `app/src/main/java/com/jarves/mh/ui/MainViewModel.kt`:
   - Several places require
     `antigravityAuth.status == AntigravityAuthStatus.SIGNED_IN`
     before starting a task or refreshing models (around lines 2505,
     2794, 2833, 2873, 3116, 4941 in the inspected commit — search
     for `SIGNED_IN` and `antigravitySignedIn`, line numbers may
     drift). `AntigravityAuthController` also resets signed-in state
     if the OAuth token file is missing.
   - Add an "API-key mode" state: when a FreeLLMAPI unified key is
     saved, Antigravity is considered ready without Google sign-in.
     Do not fake an OAuth token file. Keep the OAuth path working
     when no API key is set, if that is cheap; if it complicates the
     spike, API-key mode may replace it — say which you did.
4. Model list: `refreshAntigravityModels()` (~line 2792) runs
   `agy models` via `installer.process(..., emptyMap(), ...)` and is
   gated on SIGNED_IN. In API-key mode: pass the same env map, drop
   the sign-in gate, and handle the output — model IDs will come
   from FreeLLMAPI's catalog (e.g. `auto`, Gemini model names that
   FreeLLMAPI maps to pooled providers). If `agy models` output is
   unusable in API-key mode, fall back to a small fixed list
   (e.g. the Gemini names `agy` itself requests, like
   "Gemini 3.1 Pro (Low)") and report that clearly. Strong
   tool-calling models matter; weak free models fail agent tasks.
5. Key entry + storage (new, minimal UI):
   - Add a settings field where the user pastes the FreeLLMAPI
     unified key, plus an editable base-URL field defaulting to
     `http://127.0.0.1:3001`.
   - Store the key with the existing `ApiKeyVault`
     (Keystore AES-256-GCM), e.g. providerId `"freellmapi"`. Never
     hardcode a key, never log it, never put it in the repo.
   - The user pastes the key on the phone themselves. Never ask
     them to send it in chat.
6. Identity so it installs alongside the original:
   - Change `applicationId` from `com.jarves.mh` to something of the
     user's, e.g. `com.wizdac.antigravitypool`. The Kotlin package
     name can stay. Check `AndroidManifest.xml` for hardcoded
     provider authorities/permissions containing `com.jarves.mh`
     and rename those too, or installs will clash.
   - versionName like `0.1.0-spike`. Cleartext HTTP is already
     permitted by `res/xml/network_security_config.xml`, so
     `http://127.0.0.1:3001` needs no manifest change — verify.
7. FreeLLMAPI location for the spike: it stays in Termux on the
   phone at `127.0.0.1:3001` (already proven). Android loopback is
   shared across apps and PRoot shares the host network, so the
   forked app should reach it. Do NOT embed FreeLLMAPI or Node into
   the app in this task — that is the later standalone step.

## Build

- Needs JDK 17 and Android SDK 36 (platform + build-tools). Install
  command-line tools and accept licenses if missing.
- Build a debug APK: `./gradlew assembleDebug`
  (output under `app/build/outputs/apk/debug/`).
- Report: APK file, size, SHA-256, exact upstream commit used, and
  the list of files you changed with a short diff summary.
- First launch on the phone downloads the Ubuntu runtime and the
  pinned official `agy` (~2.5 GB free storage minimum). That is
  expected; warn the user before they start.

## Acceptance test (on the user's POCO X7 Pro)

The spike passes only if all of these hold:

1. APK installs alongside original Mobile Harness, app opens.
2. User starts FreeLLMAPI in Termux (already set up):
   `cd ~/freellmapi && termux-wake-lock && nohup npm run dev > ~/freellmapi.log 2>&1 &`
3. User pastes the unified key into your new settings field.
4. Antigravity runtime installs inside the app; NO Google sign-in
   is requested at any point.
5. In-app Antigravity task: "Create a file hello.py that prints
   \"Phase 0 proof works\", run it with python3, and show me the
   output." — file is created, command runs, output shown in app.
6. FreeLLMAPI dashboard (`http://localhost:5173`) activity shows the
   request was served by a pooled provider (not Google account
   quota — there is no account involved).

If it fails, report exactly where: headless stream-json in API-key
mode (Phase 0 proved the terminal UI; headless is the main unknown),
event parsing, model list, PRoot reaching 127.0.0.1:3001, or build.
Include sanitized logs — never the unified key or provider keys.

## Hard rules

- Personal/private only. No publishing, no public repo, no Play
  Store, no redistribution of Google's `agy` binary (the app's
  existing pinned download of the official binary is fine).
- Keep the MIT LICENSE and Mobile Harness attribution.
- No API keys in code, repo, logs, screenshots, or chat. The user
  enters keys on the phone only.
- Minimal diff: spike only. No rebrand/redesign, no embedded
  FreeLLMAPI, no new features beyond key entry + API-key mode.
  (Embedding FreeLLMAPI, provider screens, model-mapping UI, and
  HyperOS hardening come after the spike passes.)
- Be honest about what you verified vs assumed. If you cannot build
  or cannot test on device, say so plainly and hand over the patch
  plus exact build commands instead of claiming an APK works.
- One free account per provider, respect provider terms — the pool
  is more quota, not infinite quota. Never suggest multi-account
  farming or quota evasion.
- Security note to pass to the user: FreeLLMAPI's API currently
  binds all interfaces (`[::]:3001`); until locked to localhost,
  avoid untrusted Wi-Fi while it runs. Never port-forward it.

Start by confirming your understanding in a few lines, then clone,
patch, build, and report as specified above.
