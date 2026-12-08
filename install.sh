#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
APP="$HOME/.local/share/terminalglow"
BIN="$HOME/.local/bin"
SHELL_NAME="$(basename "${SHELL:-}")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: Python 3 is required. Install Python 3 and retry."
  exit 1
fi
mkdir -p "$APP" "$BIN"
rm -rf "$APP/terminalglow"
cp -R "$ROOT/terminalglow" "$APP/"
cat > "$BIN/terminalglow" <<EOF
#!/usr/bin/env sh
exec python3 "$APP/terminalglow/app.py" "\$@"
EOF
chmod 755 "$BIN/terminalglow"

case "$SHELL_NAME" in
  bash) PROFILE="$HOME/.bashrc" ;;
  zsh) PROFILE="$HOME/.zshrc" ;;
  *) echo "Installed command. Start Bash or Zsh and run: terminalglow --install"; exit 0 ;;
esac
touch "$PROFILE"
if ! grep -qF '# >>> terminalGlow PATH >>>' "$PROFILE"; then
  cat >> "$PROFILE" <<'PATHBLOCK'

# >>> terminalGlow PATH >>>
case ":$PATH:" in
  *":$HOME/.local/bin:"*) ;;
  *) export PATH="$HOME/.local/bin:$PATH" ;;
esac
# <<< terminalGlow PATH <<<
PATHBLOCK
fi
export PATH="$BIN:$PATH"
echo "terminalGlow command installed."
"$BIN/terminalglow" --install
