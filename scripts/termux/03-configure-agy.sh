#!/data/data/com.termux/files/usr/bin/bash
# Point agy (API-key mode) at the local FreeLLMAPI Gemini endpoint.
# Usage: ./03-configure-agy.sh freellmapi-<unified-key>
set -eu

KEY="${1:-}"
if [ -z "$KEY" ]; then
  echo "Usage: $0 freellmapi-<unified-key-from-dashboard>"
  exit 1
fi

mkdir -p "$HOME/.gemini/antigravity-cli" "$HOME/.config/agy-freellm"
printf '{"modelProvider":"gemini"}\n' > "$HOME/.gemini/antigravity-cli/settings.json"

cat > "$HOME/.config/agy-freellm/env" <<EOF
export GEMINI_API_KEY="$KEY"
export GOOGLE_GEMINI_BASE_URL="http://localhost:3001"
EOF
chmod 600 "$HOME/.config/agy-freellm/env"

echo "Configured. In each new Termux session run:"
echo "  source ~/.config/agy-freellm/env && agy"
echo "Revert: remove modelProvider from ~/.gemini/antigravity-cli/settings.json"
