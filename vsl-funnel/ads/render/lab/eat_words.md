# eat_words: text as food

Letters are small grains. They are bitten out of a book, fall through a collar, lie in a belly whose skin is a real soft line, slosh, push it out, come up as quotes, and in the end spill over his real shoulder. First used in `reels_motion/r_books.py` ("700 business books or seven deals"). Bakes: `longform/sims/eat_books.py` (3 to 35 s each).

```python
import eat_words as E
b = E.Belly(neck=(2830, 210), wide=260, per=5000, floor=2130, n=620, seat=(2830, 2130))     # pixels of his picture, y down, y < 0 above it
b.run(9.9, each, 'eat_c', pre=2.8)      # each(b, t) once a frame: b.gulp(n), b.per (his size), b.air, b.gx (shaking), b.grav, b.neck, b.seat, b.spill(n, mouth, v), b.hf (real outline as heights)
k = E.take('eat_c'); s = E.Set(c, V); s.belly(k, t)      # letters, skin, two lights on the glass
E.head(s, pos, S, turn=, jaw=, side=, cheek=(l, r), swell=, stone=, lid=, gaze=, brow=, smile=, hold=)      # the eater
E.doer(...), E.key(...), E.book(..., bites=), E.Pile(...)      # the small one, his key, a book with teeth marks, a mountain of exactly n books
```
| | |
|---|---|
| solver `eat_words.c` | position based: grain on grain with friction, grain on skin both ways, skin = length + air + stiffness, heights of the real place. 700 letters: 0.13 s a frame on the busy machine, bake only |
| letters | one distance field per letter, placed by C at any size and angle: 700 letters in about 1 ms |
| `_rest` | what lies, lies still: a letter is averaged with its own neighbours in time, but only where it is in nearly the same place (0.5 px of tremble became 0.1 to 0.3) |
| `Set.tt` | thin letters under a full shutter fall apart into stripes: for them it is open a third as long |
| cost of a frame (drawing) | 4 to 25 ms at small size, 75 ms with the 700 books |

## Daylight without a dark set
The room goes on above the picture (`daylight` in r_books.py): ceiling, the bright gap and the white wall are carried on along their own edges, and take the light of the running frame. The background is always his untouched picture, so his hair is never cut in daylight, only where ink stands behind it. Near-black line, white paper, the wall shows through the glass. `M.FX = False`: ink does not glow by day. The camera is locked and cuts; ink is in the pixels of his picture, so it cannot swim.

## The reel
Reader = hollow, you see what is in him. Doer = solid black, says nothing. Green only for keys. Labels: 700 and 7, nothing else.

| words | picture | real contact |
|---|---|---|
| 700 books or seven deals | frame 1: a man on a mountain of exactly 700 drawn books, a book like a door in his mouth. On a ladder a small one hangs the seventh key on "seven" | ladder stands on his real hair |
| notebooks filled with my notes | five notebooks land on his shoulder; a big hand takes them away | his real shoulder |
| write, store, ruminate, digest, memorise, solidify | done one after another, on the word. Then the stone chews and looks at us: "don't waste your life doing that" | |
| a hundred books, the things, the quotes, the names | a stack of exactly 100 goes in; three bubbles, each bigger, perfect rows of letters without a word | |
| digested all the books, has all the info | the snow globe | |
| one deal? No, always more | one key in the real wall, one turn, seven doors open one behind the other, on his words | the real wall |
| never take the advice | he explains, gets the key, eats it, it will not go down; gives it back; everything comes out | letters land on his real shoulder and slide off |
| why would I listen to you? | a thin man in a very big shirt picks up a book: frame 1 | |

## Rules learned
- **A belly must have room.** Letters x their area must stay under 70 % of it, or the grains fight and tremble. More letters need a longer skin, not more pressure.
- **Seat him.** Five skin points held where he sits; without them the belly slides off sideways. For the thin man the seat comes up to him, letting go only knots the skin.
- **New grains start small** (12 % of their size, full in half a second), or a stream explodes at the mouth.
- **Contact by calculation:** the bitten edge of the book is put exactly at the mouth and is drawn between face and teeth.
- **Hollow and solid** say it before any word: glass line against black.
- Every verb has its own part: hand, cheeks, jaw, throat, skull, stone. One part moves at a time.

## Tried and dropped
Letters of 15 px (read as dots); the mountain across the whole width (his place disappears); a door of modest size (looked like a cupboard); keys on the ceiling with the small one out of reach (hence the ladder); the shirt let go during the pour (it twisted into an eight); a rebuilt empty room (not needed: his own picture is the background in every frame).

## Taken from others
1. Stable piles from friction worked out on positions, limited by how deep two grains overlap: [Unified particle physics](https://matthias-research.github.io/pages/publications/flex.pdf), [grains with position based dynamics](https://karthikriyer.github.io/blog/2024/pbd-grains).
2. One graphic shape per person as shorthand, pushed until it is almost abstract: [on caricature in Belleville](https://lilyjenkinsanimation.myblog.arts.ac.uk/?p=104), [Salon on the block-shaped twins](https://www.salon.com/2003/11/26/triplets).
3. Pantomime instead of dialogue: one clear action, then a look: [a thesis on Chomet](https://eba.ufmg.br/tccs/index.php/caad/article/download/594/599/1168).
Read from search extracts, not from the full pages.
