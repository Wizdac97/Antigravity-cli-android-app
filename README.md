# Antigravity CLI for Android (personal project)

A personal Android app that wraps the **Antigravity CLI (`agy`)** running in
Termux, pointed at a **FreeLLMAPI** free-provider pool running on the same
phone — so Antigravity draws on stacked free quotas (Gemini API, Groq,
Cerebras, OpenRouter, Mistral, GitHub Models, …) instead of the small free
Antigravity plan quota.

Target device: **POCO X7 Pro** (ARM64, HyperOS). Private, personal use only.
Not affiliated with Google.

## Why this shape

- The Antigravity **App/IDE** (including unofficial Android ports) only accepts
  a real Gemini API key against Google's fixed endpoint. No custom endpoint,
  no third-party pool.
- The Antigravity **CLI** officially supports API-key mode plus a custom
  Gemini-compatible endpoint:
  - `~/.gemini/antigravity-cli/settings.json` → `{"modelProvider":"gemini"}`
  - `GEMINI_API_KEY=<key>`
  - `GOOGLE_GEMINI_BASE_URL=<endpoint root, no /v1beta>`
- **FreeLLMAPI** speaks the native Gemini wire format on `/v1beta`
  (`generateContent`, `streamGenerateContent`, `countTokens`) and maps Gemini
  model names to Auto or a pinned catalog model, routing across free providers
  with failover. So `agy` thinks it is calling Gemini; the router decides
  which free provider actually answers.

## Roadmap (improve day by day)

1. **Phase 0 — Proof in stock Termux** (`docs/proof-of-concept.md`)
   `agy` CLI + FreeLLMAPI on the phone, endpoint config, one real coding task
   with tool calls. Verify in the FreeLLMAPI dashboard which provider answered.
2. **Phase 1 — Wrapper app MVP** (Kotlin/Compose)
   Setup wizard, start/stop services, foreground service + wake lock,
   key settings (Android Keystore), WebView to the Antigravity hub
   (`localhost:4400`), terminal + logs.
3. **Phase 2 — Hardening**
   HyperOS battery/background handling, health checks, auto-restart,
   model-mapping presets for strong tool-calling models, update checks.
4. **Phase 3 — Standalone (only if needed)**
   Embedded Termux bootstrap fork so no separate Termux app is required.

## Ground rules

- FreeLLMAPI stays on **localhost only**. The dashboard holds provider keys;
  never port-forward or expose it. Remote access, if ever, via Tailscale only.
- One account per free provider; respect provider terms. This stacks legit
  free tiers, it does not farm accounts.
- No API keys in this repo, ever. Keys live in FreeLLMAPI's encrypted store
  and `~/.config/agy-freellm/env` (chmod 600) on the phone.
- Inspect third-party installers before running them. No blind `curl | bash`.

## Layout

- `docs/architecture.md` — design and decisions
- `docs/proof-of-concept.md` — Phase 0 step-by-step for the POCO X7 Pro
- `scripts/termux/` — inspectable setup/start/test scripts for Termux
- `app/` — Android wrapper app (Phase 1, not started yet)

## Status 2026-12-25

- Phase 0 proven on the POCO X7 Pro: `agy` in Termux + FreeLLMAPI pool
  (Google AI Studio + OpenRouter healthy), file-write and shell tool calls
  completed with no Google sign-in or plan quota. FreeLLMAPI is bound to
  `127.0.0.1:3001` only.
- Phase 1 spike: private Mobile Harness fork via
  `mobile-harness-freellmapi-spike.patch` (MIT attribution kept), built by
  GitHub Actions and published as preview prereleases.
- v0.2.0: app renamed to **FreeLLMAPI** with a levitating-A orbit icon
  (same applicationId, so updates keep the saved key and runtime), model
  parser keeps full display names such as `Gemini 4 Neon (High)`, fallback
  models match agy's display names, and pool errors explain the fix
  (start FreeLLMAPI in Termux / re-copy unified key / pool limits).
- v0.2.2: app renamed to **Antigravity CLI** (including localized strings
  and remaining setup/git author references; same applicationId) with a
  Google Antigravity-style multi-color arch icon, fixed API-key hello error
  truncation/redaction, save/clear key race & cache cleanup, `GPT-OSS`-style
  hyphenated display name parsing, `xhigh` effort toast label, HTTP 401/429
  word-boundary matching, `CancellationException` handling, onboarding
  non-local URL warning, and tag-based release publishing in preview mode.
- v0.2.3: shared FreeLLMAPI pool config (one URL + Keystore-encrypted key +
  model picker) across **Antigravity CLI**, **Claude Code**, and **DeepSeek
  Harness** with per-agent toggle to keep native sign-in/provider options;
  real model discovery from `GET /v1/models?available=true` with search,
  refresh, count, tool-capability filtering, and real errors (no Gemini
  fallback); routing presets (`auto`, `auto:smart`, `auto:fast`, `auto:cheap`)
  plus specific models; loopback `FreeLlmApiProxy` with per-session token auth,
  chunked request decoding, streaming SSE passthrough, Gemini path rewriting
  (omits `--model` in `agy` FreeLLMAPI mode), Anthropic `/v1/messages` main +
  small/fast model routing, DeepSeek `openai-completions` routing, and
  `X-Routed-Via` + latency display showing which model answered.
