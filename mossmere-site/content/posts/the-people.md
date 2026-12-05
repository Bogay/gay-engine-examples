---
title: Wren, Bram and Pip
date: 2026-12-03
shot: zh-tw
---
# Wren, Bram and Pip

Everyone you meet talks through [Yarn](https://yarnspinner.dev) scripts. Before each talk
the game tells the script the day, the season, the weather and what you are holding. The
script calls back with commands such as `<<shop>>`, `<<give cake 1>>` and `<<pay 150>>`.

## Bram's seasons

Bram's talk is a node group: each node has a `when:` header, so the season picks what he
says. Wren's greetings are a line group with conditions. Friendship points are Yarn
variables, saved with the farm.

## Two languages

Every line has a `#line:` id, and `lang/zh-TW.yaml` holds the Traditional Chinese for
each one, plus the menus and item names. A pixel font with 10,000 glyphs (Cubic 11)
draws both scripts, and wrapping and fullwidth punctuation came out right first time.
