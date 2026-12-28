# Sievehall

A prototype, to find out whether clearing a hall full of numbers feels good: first by hand, then
with a line that sifts them. One hall, about ten minutes, one player.

The floor is buried under some 680 numbers from 1 to 99. Each has one place: a square goes in
the violet case, a prime in the gold chute, and the rest in the blue chute (even) or the orange
one (odd). What a number is shows without reading it: blue or orange by parity, a prime glows
gold, a square is a violet disc, and a number of two digits is the bigger block. A cleared cell
shows the mosaic under the dust, and the hall grows lighter as it empties.

- Arrows or WASD walk. Space, held, sucks up what lies in front of you (ten at most).
- E empties your load: by a chute it takes what belongs there, by a mouth all of it, else it
  falls where you stand.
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
