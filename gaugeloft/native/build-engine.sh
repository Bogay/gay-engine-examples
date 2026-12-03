#!/usr/bin/env bash
# Build a gay-engine with Gaugeloft's native plugin (sysstat) compiled in.
#
# Native plugins are crates inside the engine's workspace, listed by hand in
# crates/ysc-host (docs/plugins.md, "Writing one"); there is no way to add
# one from outside. So this makes an engine checkout at a pinned rev, copies
# the plugin crate in, and makes the three edits the docs describe:
#
#   1. the workspace's members get crates/gay-sysstat (Cargo.toml),
#   2. crates/ysc-host gets it as an optional dependency and a default feature,
#   3. crates/ysc-host/src/plugins.rs lists it.
#
# Usage: native/build-engine.sh [checkout-dir] [--web]
#   checkout-dir  where the engine goes (default: ../.engine, beside this game)
#   --web         also build the browser's module (scripts/build-web.sh engine)
#
# Then: <checkout-dir>/target/release/gay-engine run gaugeloft
set -euo pipefail

REV=${GAUGELOFT_ENGINE_REV:-08c55f7}
HERE=$(cd "$(dirname "$0")" && pwd)
DIR=$HERE/../../.engine
WEB=0
for a in "$@"; do
  case "$a" in
    --web) WEB=1 ;;
    *) DIR=$a ;;
  esac
done

if [ ! -e "$DIR/.git" ]; then
  git clone https://github.com/Bogay/ysengine "$DIR"
fi
cd "$DIR"
if [ "$(git rev-parse --short=7 HEAD)" != "$REV" ]; then
  git fetch origin && git checkout --detach "$REV"
fi

rm -rf crates/gay-sysstat
cp -r "$HERE/gay-sysstat" crates/gay-sysstat

python3 - <<'EOF'
import re, pathlib
def edit(path, old, new, done):
    p = pathlib.Path(path); t = p.read_text()
    if done in t: return
    if old not in t: raise SystemExit(f"{path}: can't find {old!r}; the engine changed, update build-engine.sh")
    p.write_text(t.replace(old, new, 1))

edit("Cargo.toml", '"crates/gay-tui",', '"crates/gay-tui", "crates/gay-sysstat",', "crates/gay-sysstat")
edit("crates/ysc-host/Cargo.toml",
     'gay-yarn = { path = "../gay-yarn", optional = true }',
     'gay-yarn = { path = "../gay-yarn", optional = true }\ngay-sysstat = { path = "../gay-sysstat", optional = true }',
     "gay-sysstat = {")
edit("crates/ysc-host/Cargo.toml",
     'default = ["spatial", "tui", "nav", "yarn"]',
     'default = ["spatial", "tui", "nav", "yarn", "sysstat"]\n# Gaugeloft\'s system counters: sys-sample, sys-cpu, sys-top.\nsysstat = ["dep:gay-sysstat"]',
     '"sysstat"]')
edit("crates/ysc-host/src/plugins.rs",
     '        &gay_yarn::Yarn,\n',
     '        &gay_yarn::Yarn,\n        #[cfg(feature = "sysstat")]\n        &gay_sysstat::SysStat,\n',
     "gay_sysstat::SysStat")
EOF

cargo build --release -p gay-engine
if [ "$WEB" = 1 ]; then
  scripts/build-web.sh engine
fi
echo "built: $DIR/target/release/gay-engine (with sysstat)"
