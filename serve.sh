#!/data/data/com.termux/files/usr/bin/bash
# DownVid — turn this phone into the video-downloader server.
#
# First run: installs what it needs, asks for storage permission once.
# Every run: prints a public https link (with a QR code) that anyone can use.
#
# Stop everything with Ctrl+C.

set -u
cd "$(dirname "$0")"

PORT="${PORT:-8080}"
LOG=/tmp/webdl-server.log

c()    { printf '\033[1;36m== %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m!! %s\033[0m\n' "$*"; }

# ---------- 1. dependencies (idempotent) ----------
command -v python >/dev/null 2>&1 || { c "Installing python"; pkg install -y python; }
python -c 'import flask, yt_dlp' >/dev/null 2>&1 || { c "Installing flask + yt-dlp"; pip install -U flask yt-dlp; }
command -v qrencode >/dev/null 2>&1 || pkg install -y qrencode >/dev/null 2>&1 || true

# ---------- 2. shared storage so files land in Movies/WebDL ----------
if [ ! -e "$HOME/storage/movies" ]; then
  c "Requesting storage permission — tap Allow on the popup"
  termux-setup-storage || true
  sleep 2
fi

# ---------- 3. keep Android from freezing the server ----------
termux-wake-lock 2>/dev/null || true

# ---------- 4. cloudflared: public tunnel, no account needed ----------
CF_DIR="${PREFIX:-$HOME/.local/bin}"
export PATH="$PATH:$CF_DIR"
if ! command -v cloudflared >/dev/null 2>&1; then
  c "Installing cloudflared tunnel"
  case "$(uname -m)" in
    armv7l|armv8l) CF=cloudflared-linux-arm ;;
    x86_64)        CF=cloudflared-linux-amd64 ;;
    *)             CF=cloudflared-linux-arm64 ;;
  esac
  mkdir -p "$CF_DIR"
  if curl -fL --progress-bar -o "$CF_DIR/cloudflared" \
       "https://github.com/cloudflare/cloudflared/releases/latest/download/$CF"; then
    chmod +x "$CF_DIR/cloudflared"
  else
    warn "cloudflared download failed — the site will only be reachable on your Wi-Fi"
  fi
fi

# ---------- 5. show where files will go, then start the app ----------
SAVE_DIR=$(python -c 'import downvid; print(downvid.pick_download_dir(None))' 2>/dev/null || echo "unknown")
c "Downloads will be saved to: $SAVE_DIR"
c "Starting DownVid on port $PORT"
python downvid.py --serve --port "$PORT" >"$LOG" 2>&1 &
APP_PID=$!
sleep 3
if ! kill -0 "$APP_PID" 2>/dev/null; then
  warn "Server did not start — log:"
  cat "$LOG"
  exit 1
fi

# ---------- 6. public URL + QR ----------
PUB=""
if command -v cloudflared >/dev/null 2>&1; then
  c "Opening the tunnel to the internet…"
  cloudflared tunnel --url "http://127.0.0.1:$PORT" --no-autoupdate >/tmp/webdl-tunnel.log 2>&1 &
  TUN_PID=$!
  for _ in $(seq 1 30); do
    PUB=$(grep -m1 -o 'https://[a-z0-9-]*\.trycloudflare\.com' /tmp/webdl-tunnel.log 2>/dev/null || true)
    [ -n "$PUB" ] && break
    sleep 1
  done
fi

LAN=$(python -c "import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(('8.8.8.8',80));print(s.getsockname()[0])" 2>/dev/null || echo "")

c "READY — share this with anyone:"
if [ -n "$PUB" ]; then
  echo "    $PUB"
  command -v qrencode >/dev/null 2>&1 && qrencode -t ansiutf8 "$PUB"
else
  warn "No public tunnel — use the Wi-Fi link below (or rerun ./serve.sh)"
fi
[ -n "$LAN" ] && echo "    http://$LAN:$PORT   (same Wi-Fi only)"

c "Notes"
echo "  • Videos download to this phone first, then stream to whoever asked."
echo "  • The public link changes on every restart — rerun ./serve.sh for a fresh one."
echo "  • Keep Termux open; set its battery to Unrestricted (Settings > Apps > Termux)."
echo "  • Stop everything with Ctrl+C."

cleanup() {
  c "Stopping"
  kill "$APP_PID" 2>/dev/null
  [ -n "${TUN_PID:-}" ] && kill "$TUN_PID" 2>/dev/null
  termux-wake-unlock 2>/dev/null || true
}
trap cleanup EXIT INT TERM
wait "$APP_PID"
