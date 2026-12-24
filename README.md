# tiny-data

Characters for Tiny, a 64×32 LED display. Each one is a folder in `characters/` with a
`character.json` and its sprite sheets.

## Try your character

```bash
python3 simulate.py
```

This opens a page where you pick a character from `characters/` and watch it walk over
some text. New characters and saved edits show up by themselves. If a character doesn't
load, the page says why.

Space pauses, and the left and right arrows step one frame.

Without a checkout of this repo, open `simulator.html` in a browser and drop a
character's folder on it.

`simulate.py` and `simulator.html` are generated, so please don't edit them here.
