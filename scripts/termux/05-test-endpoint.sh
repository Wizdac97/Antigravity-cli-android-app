#!/data/data/com.termux/files/usr/bin/bash
# Smoke-test FreeLLMAPI's native Gemini endpoint the way agy will call it.
set -eu

# shellcheck disable=SC1091
source "$HOME/.config/agy-freellm/env"

echo "=== Models (OpenAI surface) ==="
curl -s "http://localhost:3001/v1/models" \
  -H "Authorization: Bearer $GEMINI_API_KEY" | head -c 600
echo
echo
echo "=== generateContent (Gemini surface) ==="
curl -s "http://localhost:3001/v1beta/models/gemini-2.5-flash:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"contents":[{"parts":[{"text":"Reply with exactly: pool-ok"}]}]}' \
  | head -c 1000
echo
echo "Check the FreeLLMAPI dashboard to see which provider served this."
