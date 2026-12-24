# Phase 0 — Proof of concept on POCO X7 Pro

Goal: prove `agy` CLI in Termux can do a real coding task with model calls
served by FreeLLMAPI's free pool. No app yet. If this fails, fix it here
first — packaging won't save a broken core.

## 0. Prep

- Install **Termux** from F-Droid or GitHub (not the outdated Play Store build).
- HyperOS: Settings → Apps → Termux → Battery → **Unrestricted**.
  Also allow Termux to run in background / autostart if prompted.
- Free keys ready (one account each): Google AI Studio (Gemini), Groq,
  Cerebras, OpenRouter. Add more later.

## 1. Install Antigravity CLI in Termux

Inspect before running — the community installer patches/adapts Google's
ARM64 binary for Android:

```bash
pkg update
pkg install git curl tar clang python patchelf
git clone https://github.com/Aarstad/agy-termux-musl.git
cd agy-termux-musl
less install.sh        # read it first
./install.sh
agy --version          # or ./agy --version, per installer output
```

Success: a version prints, no TLS/seccomp crash. Note the exact version —
API-key mode + custom endpoint needs a recent CLI (1.1.13+, 1.5.x tested
in community guides).

## 2. Install and run FreeLLMAPI (second Termux session)

```bash
pkg install -y nodejs-lts git termux-api
git clone https://github.com/tashfeenahmed/freellmapi.git
cd freellmapi
npm install --no-audit --no-fund
termux-wake-lock
npm run dev
```

- Dashboard: `http://localhost:5173` in the phone browser.
- Add provider keys (Gemini, Groq, Cerebras, OpenRouter, …).
- In the Gemini/Agents model mapping, pin strong tool-calling models
  instead of pure Auto for the families `agy` requests.
- Copy the unified key (`freellmapi-...`). Keep the session running.

## 3. Point agy at FreeLLMAPI

```bash
mkdir -p ~/.gemini/antigravity-cli ~/.config/agy-freellm
echo '{"modelProvider":"gemini"}' > ~/.gemini/antigravity-cli/settings.json
cat > ~/.config/agy-freellm/env <<'EOF'
export GEMINI_API_KEY="freellmapi-PASTE-UNIFIED-KEY"
export GOOGLE_GEMINI_BASE_URL="http://localhost:3001"
EOF
chmod 600 ~/.config/agy-freellm/env
source ~/.config/agy-freellm/env
agy
```

Notes:
- Base URL is the **root** — no `/v1beta`; `agy` appends it.
- Header should show API-key mode, not your Google account email.
- To revert: remove `modelProvider` from settings.json and unset the vars.

## 4. Test like you mean it

1. Small task in a throwaway folder: create a file, run a command, edit it.
   Tool calls must actually execute, not just chat.
2. Check the FreeLLMAPI dashboard/logs: which provider/model served it?
   Confirm it was NOT your Antigravity plan quota.
3. Longer task (multi-file edit + test run) to shake out streaming,
   context, and rate-limit failover.
4. Screen off for 10 minutes mid-task: does HyperOS kill Termux/FreeLLMAPI?
5. Try `agy --hub` and open `http://localhost:4400`: does the Web UI also
   use the FreeLLMAPI endpoint, or only the terminal CLI?

## 5. Record results

Write down: agy version, installer used, models pinned, what worked,
exact error text for what didn't. That log drives Phase 1 design.
