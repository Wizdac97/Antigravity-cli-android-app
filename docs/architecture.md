# Architecture

## Goal

Use Antigravity itself on the POCO X7 Pro, with model quota coming from a
FreeLLMAPI pool of free providers instead of the small free Antigravity plan
quota. Personal use only.

## Components (all on-device)

```
┌──────────────────────────── POCO X7 Pro ────────────────────────────┐
│                                                                      │
│  Wrapper app (Phase 1, Kotlin/Compose)                               │
│    setup wizard · start/stop · key settings · WebView hub · logs     │
│         │ controls (Termux RUN_COMMAND / intents)                    │
│         ▼                                                            │
│  Termux                                                              │
│    ┌──────────────────┐   GOOGLE_GEMINI_BASE_URL=http://localhost:3001
│    │ agy (Antigravity │ ───────────────────────────────────────┐     │
│    │ CLI, ARM64)      │   GEMINI_API_KEY=freellmapi-<unified>  │     │
│    │ modelProvider:   │                                        ▼     │
│    │   "gemini"       │                          ┌──────────────────┐│
│    └──────────────────┘                          │ FreeLLMAPI       ││
│    agy --hub → localhost:4400 (Web UI)           │ dashboard :5173  ││
│                                                  │ API       :3001  ││
│                                                  └────────┬─────────┘│
└───────────────────────────────────────────────────────────┼──────────┘
                                                            │ HTTPS
                              Gemini API · Groq · Cerebras · OpenRouter
                              Mistral · GitHub Models · … (free tiers)
```

## Key decisions

1. **CLI, not App.** Custom endpoints are CLI-only. The App/IDE and its
   unofficial Android ports (e.g. Yhoanes/antigravity-android, native Bionic,
   not Termux) accept only a real Gemini key on Google's fixed endpoint.
2. **Native Gemini wire, no agy-byom on phone.** FreeLLMAPI implements
   `/v1beta` Gemini endpoints, so `agy` connects directly. agy-byom remains
   the PC route (Antigravity App/IDE + FreeLLMAPI) if ever wanted.
3. **Wrapper first, standalone later.** Controlling stock Termux is days of
   work; embedding a Termux bootstrap (MasterPieceZez-style, GPL-3.0) is a
   fork to maintain. Only go standalone if the wrapper proves itself.
4. **Hub WebView over native chat UI.** Parsing the CLI TUI is fragile;
   `agy --hub` already serves a Web UI on `localhost:4400`.
5. **Download, don't bundle, Google's binary.** First-run download from the
   official source with checksum where available; avoids redistributing
   Google binaries in an APK/repo.
6. **Localhost only.** FreeLLMAPI dashboard/API never leave the phone.
   Optional future remote access via Tailscale, never port-forwarding.

## Known risks / unknowns to verify in Phase 0

- `agy` ARM64 build on the X7 Pro: official native Bionic build vs
  community musl/glibc patching (VA39/seccomp/TLS issues on some devices).
  Updates may break patched builds.
- Whether the hub UI (`agy --hub`) honors API-key mode + custom endpoint
  the same way the terminal CLI does, or only the TUI does.
- Tool-calling quality of free models behind the router. Pin strong
  tool-calling models in FreeLLMAPI's Gemini mapping instead of pure Auto.
- HyperOS killing Termux/FreeLLMAPI in background: wake lock, battery
  unrestricted, foreground service in Phase 1.
- API-key mode may disable some account features (partner models,
  Orchestrator extras, cloud agents). Acceptable if core coding works.
- Free tiers change limits/terms anytime. Router failover softens, not solves.

## References (checked 2026-12-24)

- Antigravity CLI auth docs: API-key mode + `GOOGLE_GEMINI_BASE_URL`
  (antigravity.google/docs)
- FreeLLMAPI: native Gemini `/v1beta` surface, Termux install (experimental),
  provider list (github.com/tashfeenahmed/freellmapi)
- agy on Termux installers: Aarstad/agy-termux-musl,
  RadnusD/Antigravity-for-Android (Apache-2.0)
- Embedded-Termux standalone reference: MasterPieceZez/antigravity-android
  (GPL-3.0, `com.agy.os`)
- Yhoanes/antigravity-android: App-engine port, BYOK Gemini key only,
  non-commercial license — not a base for this project.
