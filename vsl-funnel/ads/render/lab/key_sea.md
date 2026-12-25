# KEY SEA: a wave that is a town

A breaking wave built from small shops. At every door stands an owner with silver hair who holds up a key. When it breaks, every shop turns into its own key exactly where it stands, and the wave falls as keys. First used in `reels_motion/r_tsunami.py`.

```python
import key_sea as S
p = S.Pad(im, im.shape[1] / 1080)                         # draws in final pixels (1080 x 1920); line widths are final pixels at any distance
S.Sea(rows=6, size=150).draw(p, g, T, up=lambda x: 1., wave=lambda x: 1.)     # g: 0 flat, 1 a hill, 2 the great wave, 3 closes over the room
with p.at(x, y, 400): S.salon(p, T, floors=2, tally=20)   # local drawings: 1 = their own size, feet at 0, z up; p.sub() nests them
with p.at(x, y, 230, 0, -1): S.old(p, **S.SIT)            # the barber with joints; also deckchair, bait, dog, parasol, customer, dubai, street, swell
```

| | |
|---|---|
| `Sea` | two edges (`OUT` back and crest, `IN` the hollow) in four key poses, splines between them. Every row of the town lies on a line between the edges, back row first. In front of each row a dark band with one white edge covers their feet: that is what makes it water. The crest is one solid white rope that opens into claws |
| lean | a shop on a slope leans only with 42 % of the slope. With the full slope they lie on their side and nobody reads "shop" |
| `gone(x, y)`, `out=[]` | gives the shops away one by one and tells where they stood, so something else can take their place |
| `water(x, T)` | the height of the near water: whatever floats uses the same function, so nothing slides |

**Cost** at 1080 x 1920: the whole wave 40 to 70 ms, one shop .5 ms, a scene with the barber 10 ms. No bake, no pictures, a pure function of the moment.

## Why it does not look like a pattern
Three washes (card, deep, slate), one solid white (crest, awnings, aprons, hair), light in the windows. The first idea, a wave drawn from thousands of thin keys, is a texture: from two metres it is grey. Forty shops of 150 px are a town at first sight.

## Taken from others
- Moana's running and breaking waves were shaped with profile curves that artists posed, not left to a simulation: [Moana: Crashing Waves](https://disneyanimation.com/publications/moana-crashing-waves/). `OUT` and `IN` are that, by hand.
- Its performing ocean was simple shapes first, posed and timed, water filled in afterwards: [the secrets behind Moana's water](https://www.creativebloq.com/features/the-secrets-behind-moanas-water-vfx).
- Hokusai's wave has its depth in the dark hollow, where white, light and deep blue meet: [the Met on the Great Wave](https://www.metmuseum.org/articles/great-wave). So the hollow stays empty and dark, the white is one flat shape. (The claws are my own reading of the print.)
- Slow because it is big, as in `giant_ink.md`.
- Learned here: keep faces light on a dark set: white hair puffs beside a dark face read as an animal at 200 px.

## Decisions for the reel tsunami
- The wave became a wave of shops *and* people (wish of the lead), the keys are what it breaks into. No old people surfing, no warning sign.
- Story = one barber. His pole turns in every shot: as long as it turns the business is running. That is the whole answer to FAILING.
- "Supporting his lifestyle" is literal: the shop carries him, a parasol and a dog, and dips in the water with each of them. 20 strokes, exactly.
- "Not motivated by the money": the bag hangs on a fishing line, in the middle of his view. He looks past it and moves it aside with one slipper.
- The key is caught in his real hand: he opens it by himself in the pause after "is". The key stands *behind* his fingers (skin told from the black shirt by its light, inside the shape of the tracked fingers).
- The end builds the wave up again on "building something up to sell" and runs into frame 1.
- The place is announced as locked, but the camera drifts by up to 56 px of 960, and the rebuilt plate showed torn window frames and a halo. So stage.json is kind `live` (`{"kind": "live", "foc": 2800, "lift": 1.6}`): the running picture is the room. The panes are outlines in one reference frame (`PANES`), carried by `$LF/track_glass.npz` from `longform/sims/key_sea_track.py`; the wooden posts in front of the glass are told by their colour in every frame.
- Three drawn labels: $, FOR SALE, FAILING.
