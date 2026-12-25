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
| Arrange the street | Tab, then `[` `]` pick a model, R turns it, Space sets it down where you look, X takes the nearest away, 0 starts over |

Run it from this repository's root, since the booths open the games beside it:
`gay run stallrow`. Desktop only for now.

## How it is made

- Each booth's game is opened beside the street with `host-open` when the street starts, and
  stays paused until E. Its screen is a `host-viewport` drawn into an image that a mesh wears.
- The street is dressed with models made in the editor's Model tool. Every model in `models/` can
  be set down while arranging (Tab); what stands where is kept in the save. `models/lamp.yaml`
  and `models/crates.yaml` are written by the commands in `tools/`.
- The look is a watercolour fair: the building kit (`src/10-kit.ys`), the material shaders
  (`plugins/town/`) and the paper styles (`src/20-styles.ys`) are copies of Eaveline's; the tents,
  flags, lights and plants are in `src/30-fair.ys`.

## What it showed

- A game opened in a booth can't make meshes at run time, draw a group into an image or use
  `post` passes. Of this repository's 3D games only Brassdeep, Gearyard and Lampcove draw whole
  in a booth; Glimmerward's booth is a sign for that reason.
- The street can't be edited in the editor with its screens on: there the street is itself a
  hosted game, so its screens (groups drawn into images) are refused.
- The Model tool has no material that glows, so the lamp's light is a point light the street adds.
- A new model shows up in the street only after a restart, and the editor can't be open on the
  street while it runs with its screens.

## In the browser

The page starts with the street alone. A booth's game is one package, `game/booths/<id>.gay`
beside the page, fetched the first time you come within a few metres (`http` with a path as its
`url`, then `host-open-pack`), and at most two games run at once. `tools/gallery.ys` makes the
packages from `packs:` in `gallery.yaml` (`gay bundle <game> --out`); none is kept in the
repository. It needs an engine newer than 0.7.0 (a path as an `http` url).
