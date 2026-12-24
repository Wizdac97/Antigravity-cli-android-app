#!/data/data/com.termux/files/usr/bin/bash
# Install Antigravity CLI (agy) in Termux via the community musl installer.
# Inspect-first: this script clones the installer and shows it before running.
set -eu

pkg update
pkg install -y git curl tar clang python patchelf

if [ ! -d "$HOME/agy-termux-musl" ]; then
  git clone https://github.com/Aarstad/agy-termux-musl.git "$HOME/agy-termux-musl"
fi
cd "$HOME/agy-termux-musl"

echo "=== install.sh (review before continuing) ==="
sed -n '1,200p' install.sh
printf 'Run this installer? [y/N] '
read -r answer
case "$answer" in
  y|Y) ./install.sh ;;
  *) echo "Skipped. Re-run when ready."; exit 0 ;;
esac

echo "=== agy version ==="
agy --version || ./agy --version || echo "agy not on PATH yet; check installer output"
