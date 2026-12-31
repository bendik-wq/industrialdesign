# guest_book: a book whose ink is laid on after the render

`guest_book.py`, used by `reels_motion/r_first_hundred.py`. Two open books on his desk: a thin new one with numbered empty lines, a thick worn one with every line written. Three papers that bury the thin one, a pen, a page that turns, the thick book pushing the thin one off the desk.

**The idea:** Blender renders light on blank paper, and beside it a picture without light that says for every half pixel which page it is and where on that page (`id`, `uv`). Ink, numbers and print are laid on in the edit. So
- one render is the empty and the full book,
- a line can be written at any speed (`written(metres)` gives the page and the place of the pen point),
- a turning page carries what you like on both sides, and the same 14 frames can turn a second page,
- small print stays sharp: it is drawn at four samples a pixel and never goes through the denoiser.

```
. env.sh first_hundred
python3 guest_book.py ink                                  # pages: rules and numbers, handwriting without letters, the heads of the three papers
THR=2 $BPY guest_book.py render push 0-30 1 24 ; python3 guest_book.py clean push 0-30      # VIEW FRAMES SCALE SAMPLES -> $LF/tmp/book/VIEW/NNNNN.npz
```
- **Views** (`VIEWS`): `desk` (0 the bare table, 1 thin book, 3 4 5 with one, two, three papers, 6 thick book), `pen` (without and with the pen), `near` (from above on line 1), `push`, `turn`, `edge` (low, along the cut side of the pages). 30 s a picture at 1080 with two threads, 100 s for `near`.
- **Lamps**, each a picture of its own: `key` back left, `rake` low from the right, `cold` the window, `front` (without it the cut side of the pages is black), `env`.
- **The table** is white in Blender. Its light divided by the light on the bare table is the shadow, one a lamp; it falls on the wood of `study.py`.
- **The lens looks level and is shifted down** (`hz` = horizon, far above the picture): his picture has upright verticals, so the book must have them too. The book is seen from 34 degrees above, he is not; nobody sees it because the edge of the desk parts the two.
- **Paper over paper**: all sheets bend by the same function of the place on the desk, else one cuts through the other. The turning page follows the curve of the book at both ends (`turning`).
- **The push** (`way`): the thin book only moves while it is touched; when the thick one slows down it slides on alone.
- **Pen**: rendered once; picture and shadow (with pen divided by without) are moved with the point.
- **Handwriting** (`hand`): loops with a few tall and deep ones, a lift between two words, thin going up and thick coming down, three inks. It must never read as a name: look at the first lines big.

## From the finished reel (`r_first_hundred.py`, 31 Dec 2026)
- **Captions above y 1530**: the app covers the lowest 380 px. The lens is shifted, so the book moves up in the picture without a new render (`LIFT`); table edge and he move with it.
- **The push is calm for the eyes because it happens in half light** (`LOWL`): bright pages with print that slide past flicker (11.6 % of the picture changed three times in a second), at half the light it was 4.3 %. The lamp comes back when the book stands. Each book has its own shutter: the thin one is sharp until it is touched.
- **Numbers only on the first spread** (`lines.png` after that): what comes later must not read as a count of anything.
- **Cut-outs before veined marble** (`cutout`, `tidy`): a light vein beside ear, cheek and collar is taken for him. By shape it can be told (thinner than an ear, or parted from him by dark), by colour it cannot: a rule for warm colours ate his ear and his pullover, and the outline of the face model is not exact enough on the far cheek. `tidy` works on finished cut-outs, the untouched ones stay in `cut0`. Look at every head on a dark blue ground, a sheet of 160 takes a minute.
- A ceiling lamp right behind the crown is taken for hair: where the empty room is blown out and he seems to be too, it goes.
- `studio_cut.py` takes 3 GB, for a moment 5: a new process for every 24 frames, and one that watches the free memory and stops only the youngest of its own.
