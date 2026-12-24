# Stallrow

A prototype of a game gallery to walk through: one short street in first person, with a
booth for each game. A booth's screen shows its game live; walk up, press E and the game
fills the window and takes the keys and mouse. F10 puts you back in the street.

| | |
|---|---|
| Walk | W A S D |
| Look | the mouse (click to hold the pointer), or the left and right arrows |
| Play the booth you look at | E |
| Back to the street | F10 |

Run it from this repository's root, since the booths open the games beside it:
`gay run stallrow`. Desktop only for now.

## How it is made

- Each booth's game is opened beside the street with `host-open` when the street starts, and
  stays paused until E. Its screen is a `host-viewport` drawn into an image that a mesh wears.
- The Lampcove booth is dressed with models made in the editor's Model tool: `models/lamp.yaml`
  and `models/crates.yaml`, written by the commands in `tools/`.

## What it showed

- A game opened in a booth can't make meshes at run time, draw a group into an image or use
  `post` passes. Of this repository's 3D games only Brassdeep, Gearyard and Lampcove draw whole
  in a booth; Glimmerward's booth is a sign for that reason.
- The street can't be edited in the editor with its screens on: there the street is itself a
  hosted game, so its screens (groups drawn into images) are refused.
- The Model tool has no material that glows, so the lamp's light is a point light the street adds.
- Nothing places a model in the street but numbers in `main.ys`.
