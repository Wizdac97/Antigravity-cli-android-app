#!/data/data/com.termux/files/usr/bin/bash
# Start FreeLLMAPI with a wake lock, wait for health, then launch agy.
# Run FreeLLMAPI in its own Termux session if you prefer visible logs:
#   cd ~/freellmapi && termux-wake-lock && npm run dev
set -eu

termux-wake-lock || true

if ! curl -s -o /dev/null "http://localhost:3001/v1/models"; then
  echo "Starting FreeLLMAPI in background (log: ~/freellmapi.log)…"
  (cd "$HOME/freellmapi" && nohup npm run dev > "$HOME/freellmapi.log" 2>&1 &)
  for i in $(seq 1 30); do
    sleep 2
    if curl -s -o /dev/null "http://localhost:3001/v1/models"; then
      break
    fi
    echo "waiting for FreeLLMAPI… ($i)"
  done
fi

curl -s -o /dev/null -w 'FreeLLMAPI /v1/models HTTP %{http_code}\n' \
  "http://localhost:3001/v1/models" || {
    echo "FreeLLMAPI not responding. Check ~/freellmapi.log"
    exit 1
  }

# shellcheck disable=SC1091
source "$HOME/.config/agy-freellm/env"
exec agy "$@"
