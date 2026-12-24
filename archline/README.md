# Archline

A building toy in Taipei around 1910, made with GAY Engine. Draw a line and a row of arcade shophouses
grows along it: narrow, deep, wall to wall, each with its piece of the covered walk (亭仔腳) in front.
There is nothing to win. A path through a row opens a lane gate, a path that ends among trees finds the
earth god, and when it rains everybody walks under the arcades.

It is [Eaveline](../eaveline/README.md), the Edo building toy, made over for another country. It began as a
copy of that folder to find out which parts of its design stretch and which don't; the answers are in
[FRICTION.md](FRICTION.md). Like Eaveline it was inspired by
[Tiny Glade](https://store.steampowered.com/app/2198150/Tiny_Glade/) by Pounce Light and is not connected with
it. The shapes, texts and code were made for this example, the sounds are Eaveline's, and the font is
LXGW WenKai TC (`assets/kai-OFL.txt`).

| | |
|---|---|
| Draw, plant, rub out | hold the left button and move; a click stands for one house |
| Tools | keys 1 to 9 or the seals on the left: houses, path, river, rice field, fence, trees, floors, rub out, pull |
| Pull | tool 9: a row, path, river or fence bends after the hand; Shift moves all of it; a tree is moved |
| Go on with a row | start at its end; back at its own start it closes into a ring |
| Straight line | hold Shift |
| Camera | right button turns, wheel nears, W A S D or arrows move, Q and E turn; on a phone two fingers |
| Turn a row's front round | F over it |
| Undo, redo | Ctrl+Z, Ctrl+Y or Ctrl+Shift+Z |
| Light, rain, album | N, R, B |
| Drawing style | G or the seals on the right |
| Painted boards on and off | P or the seal 圖 |
| Follow a resident | V or the seal 人 |
| Hide the sheet's seals | H |
| Copy the town as text, paste one | Ctrl+C, Ctrl+V |
| Numbers | F3 |

The seal 街 puts down a town that is ready, first a straight street, then one that bends.

## How it is made

Eaveline's README tells how lines become pieces and pieces meshes. What is different here:

- **The line is the front, not the middle.** A drawn line is the edge of the arcade, and the house goes back
  from it as far as it can, at most 14.6 m (`depth-of` in `src/20-plan.ys`). A path, water, an older row or the
  row's own bend makes it shorter, and where fewer than 5 m are left no house stands.
- **A deep house has a light well.** With room enough it is two buildings with an open yard between
  them, a jar and some plants in it (`src/32-shop.ys`).
- **The front depends on the floors.** One floor is a plain house with a tiled eave. Two are mostly brick,
  three mostly washed stucco under a gable, with arches, arched windows and a rail of green
  glazed vases.
- **People know what is over them.** For each point of a path and both its sides `src/41-cover.ys` keeps how
  far out the arcade is and how high its floor. The residents take it always, others when it rains.
- **One table says what a kind of piece is** (`src/39-kinds.ys`): its shape, how far it reaches behind and
  before its line, its height and its sound.

## The styles

The town can be drawn in six ways: as a film poster painted by hand, a lithograph, gouache, transparent
watercolour, ink and dots, or pen and colour. Each is one post shader over the whole picture and one line in `STYLES`
(`src/55-look.ys`), and only the chosen one runs. The buildings know nothing of it, except that the lithograph
asks walls and roofs for no joints. A save keeps the choice.

What is new in the town has to read well in all of them. `python3 tools/archline_styles.py` puts every style by day
and by night on one sheet, `out/archline-styles.png`.

Film posters painted by hand belong to Taiwan's cinemas of the 1950s and 60s, later than the town itself.

## The wall of tiles

A row of shops with two floors or more has a wall of glazed tiles at one end, if there is room before it. The seal 磚
shows near it, and a click opens it: every tile holds a quarter of a flower, and a click turns it. When all of it
joins, the album has a page on such tiles. The wall keeps the tiles as they were left, also in a town that is
saved or copied (`src/33-tiles.ys`, `src/46-tiles.ys`). There are four ways to lay them.

## Truth and play

It is a toy with the air of a time, not a model of a place. The first electric light in Taipei and the brick
and stucco fronts belong to the years after 1905. The boards over the shops name goods, not
real shops, and nobody in it is a real person. Glazed tiles came a few years later, from about 1915; the album
says so.

## Tests

`gay test archline` draws rows, paths and rivers with the hand's own functions and checks what grows, how
deep the houses are, that each mesh is sound, and who walks where in the rain.

`python3 tools/town_shots.py` plays the same recordings with this game and Eaveline as they are now and as they are
on main, and names every picture that differs.

The boards, cloth signs, tiles and bills come from sheets painted by an image model (Gemini) without any writing;
`tools/archline_pictures.py` cuts them and sets the words with the font.

`python3 tools/archline_town.py` writes the two sample towns, `python3 tools/archline_art.py` the icon and the font.
