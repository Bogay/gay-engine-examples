#!/usr/bin/env bash
# gatehouse/make-shelf.sh [OUT] [--sign]: pack four of the games here as game
# packages (gay bundle --out FILE.gay) and write a gay-shelf/1 shelf.json
# beside them, a static shelf any web server can serve:
#
#   gatehouse/make-shelf.sh out/shelf
#   python3 -m http.server 8787 -d out/shelf &
#   gay run gatehouse                       # its default shelf is localhost:8787
#
# --sign signs them with the key of their id's domain (gay pkg key new
# <domain>, or GAY_SIGNING_KEY); their ids are example.org/<name>, so change
# those to your own domain first. Run from the repository's top; GE names the
# gay to use (default: gay on the PATH).
set -euo pipefail
OUT=out/shelf
SIGN=()
for a in "$@"; do
  case "$a" in
    --sign) SIGN=(--sign) ;;
    *) OUT=$a ;;
  esac
done
GE=${GE:-gay}
mkdir -p "$OUT/games"

# name|category|title|about (the shelf's text: a preview, shown before download)
GAMES=(
  "sprout|game|Sprout|A small platformer: run, jump and grow. Plays offline, nothing to allow."
  "gloamwell|game|Gloamwell|A roguelike with online co-op through the relay and a hall of fame server. Wants net, and its hall on this machine."
  "saltmarch|game|Saltmarch|Tactics on a marsh map, online through the relay. Wants net."
  "siftglass|app|Siftglass|A data explorer: open a CSV, filter, sort and chart it. Keeps its files in its own folder."
)

entries=()
for row in "${GAMES[@]}"; do
  IFS='|' read -r name category title about <<<"$row"
  file="games/$name-1.0.0.gay"
  said=$("$GE" bundle "$name" --out "$OUT/$file" "${SIGN[@]}" 2>/dev/null | grep '^packed the game')
  hash=$(sed -E 's/.*hash (sha256-[^)]*)\).*/\1/' <<<"$said")
  size=$(wc -c <"$OUT/$file" | tr -d ' ')
  signer=""
  [ ${#SIGN[@]} -gt 0 ] && signer=", \"signer\": \"did:web:example.org\""
  entries+=("    {\"kind\": \"game\", \"name\": \"$name\", \"id\": \"example.org/$name\", \"category\": \"$category\", \"title\": \"$title\", \"about\": \"$about\", \"author\": \"GAY Engine examples\"$signer, \"version\": \"1.0.0\", \"url\": \"$file\", \"hash\": \"$hash\", \"size\": $size}")
  echo "$said"
done

{
  echo '{'
  echo '  "format": "gay-shelf/1",'
  echo '  "title": "GAY Engine examples",'
  echo "  \"updated\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\","
  echo '  "games": ['
  (IFS=$'\n'; echo "${entries[*]}" | sed '$!s/$/,/')
  echo '  ]'
  echo '}'
} >"$OUT/shelf.json"
echo "wrote $OUT/shelf.json (${#entries[@]} games)"
