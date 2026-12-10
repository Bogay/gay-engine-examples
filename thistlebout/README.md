# Thistlebout

An original couch brawler made with GAY Engine, for two to four players on one machine.
Reed-and-thistle scrappers fight on a ruined arch over a misty gorge: punch, kick, launch each
other upward, guard, and jump between the ledges. Every blow adds to a scrapper's hurt, and the
more hurt they are, the farther the next blow sends them. Knock the others off the arch three
times to win. Empty seats can be filled by the computer, so one player can fight too.

| | Keys 1 | Keys 2 | A gamepad |
|---|---|---|---|
| Move | A D | left, right | stick or d-pad |
| Jump (twice in the air) | W | up | A |
| Drop through a ledge | S | down | down |
| Punch (held up: launch upward) | F | comma | X |
| Kick (in the air: a downward kick) | G | period | B or Y |
| Guard | H | slash | a shoulder button or trigger |

On the seats screen, F, comma or a pad's A takes a seat, C adds the computer and X takes one
away, Enter (or Start) fights, and P watches four computers fight. In a fight, B shows the
hitboxes and Esc goes back to the seats; after it, R or Enter fights again.

## How it is made

- **Rigs of IK limbs** (`src/20-rig.ys`). A scrapper is only a point on the ground (where its
  feet are), a speed, a facing and the blow it is throwing. Each tick the pose is worked out
  from that: the hip above the feet, a spine that leans into a run or a blow, and four limbs
  posed with the prelude's `ik-two-bone`, knees bent forward and elbows down. The feet are
  planted and stepped by a walk cycle, tucked in the air, and a kick sends the front foot out;
  the hands guard the face, and a jab or a launcher sends one hand out.
- **Hitboxes from the pose.** While a blow is live, its hitbox is the circle at the end of the
  hand or foot, *where the IK actually put it*, so a blow reaches exactly as far as the limb.
  It lands on three hurt circles: the head, the chest and the hips. Press B in a fight to see
  them.
- **Blows** (`ATTACKS` in `src/20-rig.ys`): a wind-up, a live part and a recovery, then damage
  and knockback that grows with the target's hurt (`kb + hurt * grow` at a fixed angle). Hits
  freeze the fight for a few frames (more for harder hits), shake the camera and throw
  sparks. Guarding takes a third of the damage and no launch.
- **Movement** (`src/30-fight.ys`) is the game's own: gravity, a double jump, ledges you can
  jump up through and drop down from, scrappers pushing apart instead of standing inside each
  other. Knocked past the edges of the screen, a scrapper loses a life and drops back in from
  the sky, safe for a moment.
- **Seats** (`src/10-controls.ys`, `35-seats.ys`): each seat is the keyboard's left half, its
  right half, a gamepad by its id, or the computer. Gamepads are read pad by pad from
  `input.pads`, since an action bound to `pad-a` is on when any pad presses it (FRICTION.md).
- **The computer** (`src/25-cpu.ys`) walks at the nearest scrapper, keeps a little apart, jabs
  and kicks when in reach (not every time it could), guards now and then, and jumps back to the
  arch when knocked off. Its whims come from a hash of the fight's clock, so a fight replays the
  same.
- **The camera** frames everyone who is still in, closer when they are close.
- Shapes only, no images; the sounds are made by the synth plugin.

`assets/outfit.ttf` is the Outfit font (SIL Open Font License, `assets/outfit-OFL.txt`),
copied from Thornwake.

## Checks

```bash
gay-engine test thistlebout        # seats, keys and pads, the rig, blows, guarding, ledges, falling off, four computers to the end
gay-engine lint thistlebout
gay-engine script tools/make_input.ys out/watch.jsonl "2" "1 p" "3600"
gay-engine movie thistlebout --input out/watch.jsonl --out out/thistlebout.mp4   # four computers, with sound
```

The friction log is in [FRICTION.md](FRICTION.md).
