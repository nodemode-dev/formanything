#!/usr/bin/env bash
FORMANYTHING_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export FORMANYTHING_ROOT
FORMANYTHING_WINDOW_PORT=6269
FORMANYTHING_PREVIEW_PORT=6270
FORMANYTHING_PORT="${FORMANYTHING_PORT:-8269}"
export FORMANYTHING_PORT
fa_say() { printf '[formanything] %s\n' "$*"; }
fa_die() { printf '[formanything] error: %s\n' "$*" >&2; exit 1; }
fa_os() {
  case "$(uname -s 2>/dev/null)" in
    Darwin) echo macos ;;
    Linux) echo linux ;;
    MINGW*|MSYS*|CYGWIN*|*_NT-*) echo windows ;;
    *) echo unknown ;;
  esac
}
fa_python() {
  local c
  for c in "${FORMANYTHING_PYTHON:-}" "${pythonLocation:+$pythonLocation/bin/python3}" "${pythonLocation:+$pythonLocation/python.exe}" python3.14 python3.13 python3.12 python3 python; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)' 2>/dev/null; then
      echo "$c"
      return 0
    fi
  done
  return 1
}
fa_venv_python() {
  if [ -x "$FORMANYTHING_ROOT/backend/venv/bin/python" ]; then
    echo "$FORMANYTHING_ROOT/backend/venv/bin/python"
  elif [ -x "$FORMANYTHING_ROOT/backend/venv/Scripts/python.exe" ]; then
    echo "$FORMANYTHING_ROOT/backend/venv/Scripts/python.exe"
  else
    return 1
  fi
}
fa_venv() {
  local act="$FORMANYTHING_ROOT/backend/venv/bin/activate"
  [ -f "$act" ] || act="$FORMANYTHING_ROOT/backend/venv/Scripts/activate"
  [ -f "$act" ] || fa_die "engine venv missing, run ./formanything install"
  source "$act"
}
fa_node_ok() {
  command -v node >/dev/null 2>&1 && node -e 'const [a, b] = process.versions.node.split(".").map(Number); process.exit(a > 22 || (a === 22 && b >= 12) || (a === 20 && b >= 19) ? 0 : 1)'
}
fa_listening() { (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }
fa_native_path() {
  if [ "$(fa_os)" = windows ] && command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s\n' "$1"; fi
}
fa_exe() { [ "$(fa_os)" = windows ] && echo ".exe" || echo ""; }
fa_version() {
  sed -n "s/^export const VERSION = '\(.*\)';$/\1/p" "$FORMANYTHING_ROOT/frontend/src/version.ts" 2>/dev/null
}
fa_target_triple() {
  if [ -n "${FORMANYTHING_TARGET:-}" ]; then echo "$FORMANYTHING_TARGET"; return 0; fi
  command -v rustc >/dev/null 2>&1 || return 1
  rustc -vV | awk '/^host:/ {print $2}'
}
fa_rust_env() {
  [ -d "$HOME/.cargo/bin" ] && PATH="$HOME/.cargo/bin:$PATH"
  export PATH
  unset RUSTC RUSTC_WORKSPACE_WRAPPER RUSTFLAGS CARGO_ENCODED_RUSTFLAGS CARGO_BUILD_RUSTFLAGS CARGO_BUILD_TARGET CARGO_TARGET_DIR CARGO_BUILD_TARGET_DIR CARGO_BUILD_RUSTC
  export RUSTC_WRAPPER="" CARGO_BUILD_RUSTC_WRAPPER=""
  if [ -n "${FORMANYTHING_RUST_TOOLCHAIN:-}" ]; then
    export RUSTUP_TOOLCHAIN="$FORMANYTHING_RUST_TOOLCHAIN"
  elif [ -f "$FORMANYTHING_ROOT/rust-toolchain.toml" ]; then
    unset RUSTUP_TOOLCHAIN
  elif command -v rustup >/dev/null 2>&1 && rustup toolchain list 2>/dev/null | grep -q '^stable'; then
    export RUSTUP_TOOLCHAIN=stable
  fi
}
fa_rust_fresh() {
  local target="${CARGO_TARGET_DIR:-$FORMANYTHING_ROOT/src-tauri/target}" now
  now="$(rustc -vV 2>/dev/null | tr '\n' ' ')"
  if [ -f "$target/.formanything-rustc" ] && [ "$(cat "$target/.formanything-rustc")" != "$now" ]; then
    fa_say "the Rust compiler differs from the one that built the Rust folder; cleaning it"
    ( cd "$FORMANYTHING_ROOT/src-tauri" && cargo clean )
  fi
  mkdir -p "$target"
  printf '%s' "$now" > "$target/.formanything-rustc"
}
