# Sievehall

A prototype, to find out whether clearing a hall full of numbers feels good: first by hand, then
with a line that sifts them. One hall, one player.

The hall is 72 cells by 48 and holds some 15,900 numbers from 1 to 999, heaped like hills up to
nine high. You start in an open square in the middle, by the four chutes, and the farther from it
a pile lies the bigger its numbers. The sky is Ulam's spiral with a star for every prime
(`tools/sievehall_sky.py` draws it, 12 KB). A chute takes whatever fits its rule, and the rarer
rule pays more, the more so for a big number: even and odd 1 coin, a prime 2 and one more for
every 20 in it, a square 6 and one more for every 10. So 13 may go in as odd for 1 or as a prime
for 2, and 997 is worth 51 as a prime. Every number is the same stone, so you read it; only
the size of the block tells how many digits it has. The lens (4, 30 coins) makes the digits of
those near you glow in the colour of what they are. A cleared cell shows the mosaic under the
dust.

The hall is of old stone under a low golden sun: the numbers are blocks with their edges cut
off and their digits cut into the top and into the side that faces you, the chutes are stone
bound in bronze, and pillars taller than the hall stand along its walls. Face the sun and its light falls in
shafts between them. The engine's `postfx` plugin draws those, and it darkens the gaps between the
blocks and smooths their edges (`EFFECTS` in `main.ys`). The block and its grain come from `tools/sievehall_art.py` (15 KB together).

- You see the hall through your own eyes. The mouse turns you once you have clicked the hall
  (left and right do too), W S A D or up and down walk.
- Space or a click takes the one number you look at: it is lit, and named under the cross. You
  hold ten at most.
- Your load has an order. E by a chute hands in the top number only: a wrong one is thrown back
  and costs 2 coins. Held, E goes on while the top one belongs there. By a mouth E tips in all
  of it; elsewhere it puts the top one down.
- B lays belt behind you as you walk (1 coin a cell); what lay there is shoved aside.
- 1 puts a mouth where you stand (20): it sucks in what lies within 3.6 cells and feeds its belt.
- 2 puts a sieve on the belt cell you stand on (12), and again gives it its next rule (square,
  prime, even, odd); F turns its arm to the other side. What the rule fits leaves by the arm.
- 3 buys a sweeper (40), which carries piles to the nearest mouth and needs no fuel.
- X takes up what you stand on and gives its price back. 0 gives 100 coins: a shortcut for
  trying the machines, since this is a prototype.

A belt's end beside a chute feeds it, and so does a sieve's arm that points at one. A chute throws
back what does not belong in it.

The numbers are drawn a chunk of 8 by 8 cells at a time: a number that moves redraws its own
chunk, and at most two chunks are redrawn a tick. With a mouth and two sweepers at work the game's
code takes about 0.6 ms a tick.

`tests/line.ys` holds the rules, and `tests/whole.ys` lets a trunk line with three sieves and two
sweepers work for a minute and checks that nothing is thrown back or lost.
