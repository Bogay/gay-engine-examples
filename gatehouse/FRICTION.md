# Gatehouse: friction log

What building a game library on GAY Engine's game packages showed (engine main after
Bogay/ysengine#865, with #868 for the shelf format). Gatehouse is about 330 lines of YS
(shelf 70, policy 60, app 200) with 22 checks in `tests/`; it changes nothing in the engine.
Linux x86_64 cloud container, no GPU (lavapipe), checked under Xvfb.

## What worked well

- **The engine checks, the launcher decides.** The download's answer carries the engine's own
  signature verdict, so the policy is a pure function of it (`policy-decide`), easy to test
  and to replace. Nothing the shelf says is trusted.
- **Launching is one effect.** `{"launch" hash "id" .. "allow" [..]}` and `input.launched`
  were all the launcher needed; the child ends with the launcher. All four packed games
  (Sprout, Gloamwell, Saltmarch, Siftglass) ran sandboxed from it unchanged, their saves in
  their own folders keyed by signer and id.
- **A static shelf is enough.** `python3 -m http.server` serving `shelf.json` and the packages
  works; no server code.

## Friction

Items 1 to 3 are fixed in [Bogay/ysengine#869](https://github.com/Bogay/ysengine/pull/869): a kept
package asked for by its hash answers from the kept copy, `pack-forget` keeps a package a launched
game runs from, and the preview gains `wants`, which the question before a run now shows.

1. **A kept package can't be launched after a restart without downloading it again.** `launch`
   takes only a package this run of the launcher loaded, and loading one always fetches it,
   even when a copy with that hash is kept. A launcher wants "use the kept copy of this hash"
   (an `http` pack ask that answers from the kept copy, or a way to list kept game packages).
2. **`pack-forget` removes a package a launched game is running from.** Its count of users is
   per process, so the launcher's Delete removed Gloamwell's folder under the running child.
   Gatehouse refuses Delete while a game runs; the engine should keep a launched game's package
   until it exits.
3. **A launcher can't see what a game will ask for.** Its `config()` `http` hosts and `relay`
   decide whether it needs `net` or `http=HOST`, but the package's preview doesn't list them, so
   `POLICY` names each game's words by hand. A preview of them (untrusted, like the rest) would
   let a launcher show "this game wants net" before running it.
4. **Signing needs a real domain.** Verification fetches `https://<domain>/.well-known/did.json`,
   so the examples' first ids, on the stand-in `example.org`, verified only in tests (`GAY_DID_WEB`).
   Fixed: their ids are now on the examples' website, which publishes its key there.
5. **Keys under Xvfb need `xdotool windowfocus`** on the launcher's window, also after a child
   window opened over it.
