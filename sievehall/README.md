# Sievehall

A prototype, to find out whether clearing a hall full of numbers feels good: first by hand, then
with a line that sifts them. One hall, about ten minutes, one player.

The floor is buried under some 680 numbers from 1 to 99. A chute takes whatever fits its rule, and the rarer rule pays more, the more so for a big number: even and
odd 1 coin, a prime 2 and one more for every 8 in it, a square 6 and one more for every 4. So 13
may go in as odd for 1, but is worth 3 as a prime, and 97 is worth 14. Every number is the same dust grey, so you read it; only a number of two digits is
the bigger block. The lens (4, 30 coins) shows the colour of those near you. A cleared cell
shows the mosaic under the dust, and the hall grows lighter as it empties.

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

A belt's end beside a chute feeds it, and so does a sieve's arm that points at one. A chute
throws back what does not belong in it.

`tests/line.ys` holds the rules, and `tests/whole.ys` builds one trunk line with three sieves
and two sweepers and lets it clear the hall untouched (about five and a half minutes).
