---
title: Lamps that cast shadows
date: 2026-12-05
shot: night
---
# Lamps that cast shadows

Nights on the farm used to be flat: the ambient light went down and the lamps made round
pools of light. Now the lamps catch the rims of trees, crops and people, and rocks, bushes
and trunks throw soft shadows away from them.

## A normal map for the whole sheet

`tools/mossmere_art.py` writes `tiles-n.png` next to the tile sheet. Ground tiles get
bumps from their own shading. Everything else is rounded off at its outline. Every sprite,
tilemap and batch in the lit group names it with `normal:`.

One surprise: a normal-mapped surface facing the camera gets less light than a plain one,
unless the light is high. The lamps went up to `height: 70` to look as bright as before.

## Shadows from invisible shapes

Tree trunks, rocks and bushes are invisible circles with `occluder: true`, and the house
and stall block with their back halves. In a top-down view, a building's whole footprint
would darken its own front. Shadows fall on the ground layer only. The trees and people
are a second lit group with the same lights and `shadows: false`, so a trunk doesn't
shade its own crown.

Days look exactly as before: the lights are off by day.
