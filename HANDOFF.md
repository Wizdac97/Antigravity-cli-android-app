# Handoff / current status

Last updated: 2026-12-25

## Phase 0 core proof: DONE on the POCO X7 Pro

Full evidence in `docs/phase-0-results.md`. Summary:

- Classic F-Droid Termux (Play Store build removed — no mirrors, own
  signing key, downloads reset). Base packages installed: git 2.98,
  Node 24.24, Python 3.14, clang 21, patchelf, curl, make.
- `agy 1.5.18` installed via Aarstad/agy-termux-musl after joint
  inspection of `install.sh`; runs natively in Termux.
- FreeLLMAPI installed (797 npm packages), dashboard localhost:5173,
  API localhost:3001. Run it with wake lock + nohup background start;
  foreground run died on app switch (HyperOS).
- `agy` in Gemini API-key mode (`modelProvider: gemini`,
  `GOOGLE_GEMINI_BASE_URL=http://localhost:3001`, unified key in
  `~/.config/agy-freellm/env` chmod 600). No Google sign-in, no plan
  quota. Chat + agent task with file-write and shell tool calls
  completed through the pool ("Phase 0 proof works").
- Pool needs real keys: no-key-only stalled mid-task ("Model
  unavailable"); Google AI Studio + OpenRouter keys added by wizi,
  both healthy, retry recovered.
- Security notes: first unified key was exposed in a screenshot and
  regenerated (dead). FreeLLMAPI API binds `[::]:3001` — lock to
  localhost, avoid untrusted Wi-Fi while running.

## Not done yet (do not claim otherwise)

- Dashboard activity check: which provider served each `agy` request.
- Longer multi-file task; screen-off 10+ min survival test.
- `agy --hub` (localhost:4400) in API-key/custom-endpoint mode —
  unverified; decides Phase 1 UI.
- Model pinning for the Gemini 3.1 Pro (Low) name `agy` requests.
- No wrapper-app code yet.

## Decision 2026-12-25: fork Mobile Harness (Phase 0.5 spike)

Wizi chose effective over simple: fork Mobile Harness (MIT) and test
Antigravity inside it on the FreeLLMAPI pool. Private copy into this
repo (GitHub forks of public repos stay public), keep license/
attribution, change applicationId. Minimal patch: env injection at
`AntigravityRuntimeBridge` (currently `emptyMap()`), settings.json in
rootfs, API-key auth-gate bypass; spike v1 points at Termux
FreeLLMAPI localhost:3001. Full plan + pass/fail test:
`docs/fork-spike-plan.md`. Build needs JDK 17 + Android SDK 36
(not installed yet).

## How to run it today (on the phone)

```bash
# Terminal 1 / background: FreeLLMAPI
cd ~/freellmapi
termux-wake-lock
nohup npm run dev > ~/freellmapi.log 2>&1 &

# Terminal 2: Antigravity through the pool
source ~/.config/agy-freellm/env
~/agy-termux-musl/agy
```

Dashboard: `http://localhost:5173` (provider keys, health, activity).

## Repo notes

- Private repo `Wizdac97/Antigravity-cli-android-app`, personal use only.
- Snapshot pushes do not preserve executable bits. Run scripts with
  `bash scripts/termux/<name>.sh`, or `chmod +x` them after cloning.
- Keys never in chat, repo, logs, or screenshots. Inspect third-party
  installers together before running; wizi decides per item.
