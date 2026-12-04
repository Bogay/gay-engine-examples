#!/usr/bin/env bash
# Build a gay-engine with Gaugeloft's native plugin (sysstat) compiled in.
#
# The plugin lives here, outside the engine (docs/plugins.md, "A plugin of your
# own"): native/gay-sysstat is the plugin and native/gay-extra lists it. The
# engine's scripts build with that gay-extra in place of its empty one
# (GAY_PLUGINS, cargo's [patch]), so nothing in the engine changes.
#
# The plugin crates name the engine's gay-plugin and ysc by path, as the docs
# ask, so the engine has to be at ../../.engine (this repository's .engine/,
# gitignored), which is where this script puts it.
#
# Usage: native/build-engine.sh [--web]
#   --web   also build the browser's module (scripts/build-web.sh engine)
#
# Then: .engine/target/release/gay-engine run gaugeloft
set -euo pipefail

REV=${GAUGELOFT_ENGINE_REV:-e9a2489}
HERE=$(cd "$(dirname "$0")" && pwd)
DIR=$HERE/../../.engine
WEB=0
for a in "$@"; do
  case "$a" in
    --web) WEB=1 ;;
    *) echo "usage: $0 [--web]" >&2; exit 2 ;;
  esac
done

if [ ! -e "$DIR/.git" ]; then
  git clone https://github.com/Bogay/ysengine "$DIR"
fi
cd "$DIR"
if [ "$(git rev-parse --short=7 HEAD)" != "$REV" ]; then
  # An older build-engine.sh edited the engine's files: put them back.
  git checkout -- . && git clean -fdq crates
  git fetch origin && git checkout --detach "$REV"
fi

export GAY_PLUGINS=$HERE/gay-extra
scripts/build.sh -p gay-engine
if [ "$WEB" = 1 ]; then
  scripts/build-web.sh engine
fi
echo "built: $DIR/target/release/gay-engine (with sysstat)"
