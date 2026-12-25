# Phase 0 results — POCO X7 Pro

Core proof completed 2026-12-25 (early morning, Africa/Khartoum).
Antigravity CLI runs natively in Termux on the phone, in Gemini API-key
mode, pointed at FreeLLMAPI on localhost, and completed a real agent task
with tool calls served by the free-provider pool. No Google account
sign-in, no Antigravity plan quota used.

## Verified on device

- Termux: classic F-Droid build (the Google Play build
  `googleplay.2026.06.21` was removed first — it only serves packages
  from `termux.net` with its own signing key, has no mirrors and no
  `termux-change-repo`, and downloads reset on the user's network).
  Classic build installed from a mirror without issue.
- Base packages: git 2.98, Node 24.24, Python 3.14.11, clang 21.1.8,
  patchelf 0.19.3, curl 8.24, make.
- `agy`: installed via Aarstad/agy-termux-musl after inspecting
  `install.sh` together (171 lines; only network fetch is Google's
  official `google-antigravity/antigravity-cli` GitHub release, ~58 MB;
  everything installs inside `~/agy-termux-musl/`; reversible by
  deleting the folder). `patch.py` and the proxy C source were not
  line-by-line reviewed — noted as extended trust.
  Result: `agy 1.5.18` executes natively (`agy.bin` 259 MB, proxy 50 KB).
- FreeLLMAPI: cloned from tashfeenahmed/freellmapi, inspected
  `package.json` (no install hooks in workspace packages; Node >=20.18;
  `dev` runs server+client via concurrently), `npm install` added 797
  packages in ~2 min including native better-sqlite3 build.
  Dashboard `http://localhost:5173` (200), API port 3001 (401 without
  key, as expected). Server binds `[::]:3001` (all interfaces) — must be
  locked to localhost; do not leave running on untrusted Wi-Fi.
  First foreground run died when switching apps (likely HyperOS);
  restarted with `termux-wake-lock` + `nohup npm run dev >
  ~/freellmapi.log 2>&1 &`, which survived app switching.
- Endpoint: `GET /v1beta/models` with the unified key lists `models/auto`,
  `models/gemini-3.8-flash`, etc. `POST /v1beta/models/auto:generateContent`
  returned "OK" with `modelVersion: Qwen3.8-27B` (no-key provider).
- `agy` config: `~/.gemini/antigravity-cli/settings.json` =
  `{"modelProvider":"gemini"}`; env file `~/.config/agy-freellm/env`
  (chmod 600) exports `GEMINI_API_KEY` (FreeLLMAPI unified key) and
  `GOOGLE_GEMINI_BASE_URL=http://localhost:3001`.
  Note: the first unified key was exposed in a screenshot during setup
  and was regenerated immediately; the exposed key is dead.
- `agy` first run: welcome/setup, no Google sign-in. Header:
  "Antigravity CLI 1.5.18 · Gemini API key · Gemini 3.1 Pro (Low)".
  Chat reply worked through the pool.
- Agent task: "Create a file hello.py that prints \"Phase 0 proof
  works\", run it with python3, and show me the output."
  `agy` edited/created `hello.py`, then hit "Model unavailable
  (attempt 2/9)" mid-task — the no-key pool was thin (9 of 112
  providers configured, 1 paused by free limits). After adding real
  free provider keys (Google AI Studio and OpenRouter, both healthy in
  the dashboard), the retry recovered: `Ran (python3 hello.py)`,
  output `Phase 0 proof works`.

## Lessons

- Play Store Termux is a dead end for this project; F-Droid build only.
- No-key providers prove the pipeline but are too fragile for agent
  work. At least 2 real free provider keys (here: Gemini AI Studio +
  OpenRouter) are needed for failover. Groq/Cerebras would deepen it.
- Paste secrets in a separate step from commands: a merged paste
  corrupted the first env file and exposed the first unified key.
  Regenerate immediately if a key ever appears in a screenshot.
- FreeLLMAPI needs wake lock + background start to survive HyperOS
  app switching; battery must be Unrestricted for Termux.

## Still unverified (Phase 0 remainder)

- Which provider served each `agy` request (dashboard activity log).
- Longer multi-file task: streaming, context, failover under load.
- Screen-off/background survival for 10+ minutes.
- `agy --hub` (localhost:4400): does it honor API-key mode + custom
  endpoint like the terminal CLI? Decides Phase 1 UI (hub WebView vs
  terminal/logs).
- Model mapping/pinning: `agy` asks for Gemini 3.1 Pro (Low); pinning
  that name to a strong tool-calling model may improve reliability.
- Binding FreeLLMAPI API to localhost only.

## Next

Finish the unverified list, then Phase 1: Kotlin wrapper app
(start/stop, keys/settings, logs, Antigravity screen) around this
proven core. See `docs/architecture.md`.
