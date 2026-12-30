# Strideyard

A small prototype, made to answer one question: can one piece of code walk any mech, whatever legs it
is built from, and look right without physics? Mechs with two, four and eight legs wander over rough
ground. The four-legged one carries a gun far too big for it. Sliders change their weight, stride, tempo and stance; buttons swap their legs or take one off.

    gay run strideyard

W A S D walks, 1 2 3 pick the legs and 4 shows all three. L swaps the leg part, X takes a leg off, Z puts
them back. G shows what the walk is thinking, K leaves only the IK for comparison, F is slow motion.

Click the ground and the gun turns to it and fires (Space fires again). H swaps the big gun for a small
one, V switches its lift off and on.

## How it works

- `src/10-parts.ys` is data: where a chassis has its hips, and how long, heavy and thick a leg is.
- `src/30-gait.ys` works the walk out from that data. No gait is written down. A foot steps when it is
  far enough from where it should be, and two neighbours never lift together. From this rule two legs
  get their left and right, four walk in diagonal pairs and eight in two sets of four. With a leg gone
  the neighbours are worked out again, and the mech limps on, slower.
- `src/40-body.ys` lets the body follow the feet: its height and tilt come from the plane they stand on,
  it leans over the feet that carry it, and springs make it late. Then two-bone IK joins hip and foot.
- `src/45-gun.ys` turns the gun. A gun has two masses: what it weighs on its lift (2 tonnes) and what it
  really weighs (160). The legs, the walk and the recoil all read the one that counts now, and nothing
  is written for the lift itself. So a shot throws the light mech back for metres while its feet plough
  the sand, and with the lift off the usual legs give way, and only the short heavy ones can bear it and walk.
- The view only draws the pose that these worked out.

`tests/` walks every chassis with every leg part, at the ends of the sliders and with legs missing, and
measures that standing feet don't move, legs reach their feet, knees never fold the other way and
neighbours never lift together. `tests/gun.ys` fires the gun and drops it.

All numbers are first guesses. The font is a subset of [Huninn](https://github.com/justfont/Huninn) (OFL 1.1).
