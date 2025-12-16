#!/usr/bin/env bash
set -euo pipefail

MODE="webserver"
CONFIG=""
USERDIR="user_data"
LANGUAGE=""
INSTALL_DEPS=false
INSTALL_SYSTEM_DEPS=false
INSTALL_UI=false

usage() {
  cat <<'EOF'
Usage: ./start_freqtrade.sh [options]

Options:
  --mode webserver|trade        Start mode (default: webserver)
  --config /path/to/config.json Config path (default: user_data/config.json or ./config.json)
  --userdir /path/to/user_data  Userdir (default: user_data)
  --language en|zh_CN           Language passed to freqtrade (--language)
  --install-deps                Install python deps (requirements-dev.txt) + pip install -e .
  --install-system-deps         Install Ubuntu system deps via apt (build tools, python venv)
  --install-ui                  Run `freqtrade install-ui`
  -h, --help                    Show this help

Examples:
  ./start_freqtrade.sh --install-system-deps --install-deps --install-ui --mode webserver --language zh_CN
  ./start_freqtrade.sh --mode trade --config ./user_data/config.json
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)
      MODE="$2"; shift 2 ;;
    --config)
      CONFIG="$2"; shift 2 ;;
    --userdir)
      USERDIR="$2"; shift 2 ;;
    --language)
      LANGUAGE="$2"; shift 2 ;;
    --install-deps)
      INSTALL_DEPS=true; shift ;;
    --install-system-deps)
      INSTALL_SYSTEM_DEPS=true; shift ;;
    --install-ui)
      INSTALL_UI=true; shift ;;
    -h|--help)
      usage; exit 0 ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 2
      ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$REPO_ROOT/.venv"

if [[ "$INSTALL_SYSTEM_DEPS" == "true" ]]; then
  sudo apt-get update
  sudo apt-get install -y \
    git curl \
    build-essential gcc \
    python3 python3-venv python3-pip
fi

if [[ ! -f "$VENV_DIR/bin/activate" ]]; then
  python3 -m venv "$VENV_DIR"
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

python -m pip install --upgrade pip wheel setuptools

if [[ "$INSTALL_DEPS" == "true" ]]; then
  python -m pip install -r "$REPO_ROOT/requirements-dev.txt"
  python -m pip install -e "$REPO_ROOT"
fi

FREQTRADE_BIN="$VENV_DIR/bin/freqtrade"
if [[ ! -x "$FREQTRADE_BIN" ]]; then
  python -m pip install -e "$REPO_ROOT"
fi

if [[ "$INSTALL_UI" == "true" ]]; then
  "$FREQTRADE_BIN" install-ui
fi

resolve_config() {
  if [[ -n "$CONFIG" ]]; then
    echo "$CONFIG"; return
  fi
  if [[ -f "$USERDIR/config.json" ]]; then
    echo "$USERDIR/config.json"; return
  fi
  if [[ -f "$REPO_ROOT/config.json" ]]; then
    echo "$REPO_ROOT/config.json"; return
  fi
  echo ""; return
}

CONFIG_RESOLVED="$(resolve_config)"
if [[ -z "$CONFIG_RESOLVED" ]]; then
  echo "No config.json found. Provide --config, or create '$USERDIR/config.json' or '$REPO_ROOT/config.json'." >&2
  exit 1
fi

ARGS=("$MODE" -c "$CONFIG_RESOLVED" --userdir "$USERDIR")
if [[ -n "$LANGUAGE" ]]; then
  ARGS+=(--language "$LANGUAGE")
fi

echo "Running: freqtrade ${ARGS[*]}"
exec "$FREQTRADE_BIN" "${ARGS[@]}"
