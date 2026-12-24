#!/data/data/com.termux/files/usr/bin/bash
# Install FreeLLMAPI in Termux (experimental upstream Android support).
# After this, start it with 04-start.sh and add provider keys in the
# dashboard at http://localhost:5173 — keys never go in this repo.
set -eu

pkg update
pkg install -y nodejs-lts git termux-api

if [ ! -d "$HOME/freellmapi" ]; then
  git clone https://github.com/tashfeenahmed/freellmapi.git "$HOME/freellmapi"
fi
cd "$HOME/freellmapi"
npm install --no-audit --no-fund

echo "FreeLLMAPI installed. Start it with scripts/termux/04-start.sh"
echo "Dashboard: http://localhost:5173   API: http://localhost:3001/v1"
