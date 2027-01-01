# Gatehouse

A game library: it reads shelves of game packages, downloads the game you pick and runs it in
a sandbox, with what its policy allows. It is the engine's game-package flow from one end to the
other, and a starting point for a launcher of your own: the shelf, the policy and the screen are
all YS here, and the engine only checks, keeps and enforces.

| | |
|---|---|
| Pick | Up, Down |
| Download, then run | Enter |
| Forget a downloaded game | Delete (not while it runs) |
| Read the shelves again | R |
| Open any address: a shelf, or one game's `.gay` | U (type or Ctrl+V, then Enter) |

It runs on the desktop and on a web page. On a page a game runs in a sandboxed frame over the
launcher instead of a window of its own, and keeps its saves in the page's storage.

## Try it

```bash
gatehouse/make-shelf.sh out/shelf             # pack four games here into a static shelf
gay server static out/shelf &                 # any web server is a shelf
gay run gatehouse                             # or --server shelf=https://your.host/path
```

`make-shelf.sh` packs Sprout, Gloamwell, Saltmarch and Siftglass with `gay bundle <game> --out
FILE.gay` and writes a [gay-shelf/1](https://github.com/Bogay/ysengine/blob/main/docs/shelf-format.md)
`shelf.json` beside them. Those four each want something different: Sprout nothing, Gloamwell
online play and its hall of fame on this machine, Saltmarch online play, and Siftglass (an app)
only its own files.

A shelf can also be the engine's gay-server shelf app (`examples/server/cart-shelf` in the
engine repository), where the editor's **Publish game** uploads a game.

## On a web page

```bash
gay bundle gatehouse --web --out out/gatehouse-web    # needs GAY Engine 0.6 or later
```

Serve that folder with the headers in its `_headers` file, and open it with the shelf to read:
`index.html?server.shelf=https://your.host/path`. A shelf named in the address counts as typed in,
so every game from it asks first: anyone can hand out such a link. The shelf, its `.gay` files and
each signer's `did.json` must allow the page with CORS (`Access-Control-Allow-Origin: *`); a
signature whose DID document can't be read counts as not verified.

A game runs in a sandboxed frame over the launcher, under a strip with its name, its signer and a
Close button. Its saves stay in the page's storage, keyed by its signer and id as on the desktop.

## What happens

1. **Shelves**: `GET <shelf>/shelf.json`, then every shelf it `includes`, at most 3 deep, each
   once; the same game (its `id` and signer, else its hash) shows once. Only `kind: game` entries
   on the `gay` runtime are listed (`src/10-shelf.ys`).
2. **Download**: `http` `"as" "pack" "game" true`, pinned to the shelf's hash, with a progress bar
   from `input.http-progress`. The engine checks the files, verifies the signature itself and
   answers with its verdict: the shelf's `signer` is only a hint.
3. **Policy** (`src/20-policy.ys`): from that verdict, what the game may do (`--allow` words, or
   `all`) and whether to ask first. The default trusts no one, allows nothing beyond the sandbox,
   asks before an unsigned game, and lists what the examples' own games need, by their verified
   ids.
4. **Run**: `launch(id hash allow)`, a game-open effect with `"display" "window"`: `gay run <kept package> --sandboxed --allow ...` in a process of
   its own, which ends when the launcher does. `input.games` says when it runs and how it ended.

5. **An address typed in** (U): a `.gay` is listed and downloaded at once (with no hash to pin
   it to); anything else is read as a shelf (`/shelf.json` added to a bare host). Either way the
   game runs sandboxed as the policy says, and the launcher always asks first (`ask-typed` in
   `POLICY`), even for a verified signature: the player chose the source, not you. R reads the
   typed shelves again too. The launcher can reach any host for this: `http: ["*"]` in its
   `config()` (a launcher for one server lists only that host).

The question before an unsigned game offers **S**, run it with nothing allowed, beside Enter.

## Your own policy

Change `POLICY` in `src/20-policy.ys`:

```yaml
POLICY =::
  trusted: [did:web:bogay.dev]          # games these signed run with trusted-allow
  trusted-allow: all
  games: {bogay.dev/fernreach: [net]}   # a verified game's id -> its --allow words
  default-allow: []
  ask: unverified                       # always, unverified or never
  ask-typed: true                       # always ask about a game from an address typed in
```

A launcher for friends who trust every game on their shelf: `default-allow: all`, `ask: never`.
The words: `net` (online play), `notify`, `open`, `secrets` (the OS keychain), `http-local` (this
machine and its network), `http=HOST`. Saves stay in each game's own folder either way.

## Signing

`make-shelf.sh --sign` signs the packages with the key of their ids' domain. The ids here are
`gay-engine-website.bogay.workers.dev/<name>`: the examples' website, whose
[`did.json`](https://gay-engine-website.bogay.workers.dev/.well-known/did.json) holds the public key,
so only its owner can sign them. To sign with a domain of yours, run `gay pkg key new <domain>`,
serve the `did.json` it prints at `https://<domain>/.well-known/did.json`, and change the ids in the
games' `config()` and in `POLICY`, and `DOMAIN` in `make-shelf.sh`. Unsigned games run too: their
saves are kept by hash, so a new version starts afresh.

Tests: `gay test gatehouse`.
