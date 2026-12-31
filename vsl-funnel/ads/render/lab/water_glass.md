# water_glass: a tumbler of water, traced over the finished picture

`water_glass.py` + `water_glass.cpp`, used by `reels_motion/r_nervous.py`. A heavy tumbler with water in it, drawn by a small ray tracer of our own (C++, built on the first call with g++). No Blender, no noise, no denoiser: every frame of moving water costs 2 to 12 s at 1080 with two threads, so the number of new 3D frames is no longer the limit.

**The idea:** a glass has no colour of its own, it only shows what stands round it. So it is put on last and bends the picture that is already there: him, his desk, the town. He really is behind the glass, and small and upside down in its foot.

## What is in it
- **Glass 1.50, water 1.333**, wall, thick foot, every edge rounded (`fillet`), a meniscus, reflection and refraction at every face until less than 1 % is left, total reflection.
- **Water** (`rings`): height over the radius. Every `beat` seconds a ring starts in the middle, under it a fine trembling that never rests; `still` calms it. Time may run backwards in the water alone.
- **What a ray meets** (`world`): the desk (looked up in the picture, where the lens sees that place), upright things behind the desk (`bill`), lamps. A ray that is hardly bent sees what stands right behind it in the picture, so his shirt goes on behind the empty rim.
- **Lamps of kind 2 are seen only in the water.** That is how one lamp stands in the still water and is torn into rings when it moves; as a real lamp it would also burn as a white block in the foot of the glass.
- **Light on the wood** (`gathered`, `on_desk`): the light of a small round lamp is followed through glass and water down to the desk: shadow and the bright figure in it, both moving with the rings. 1 = as if there were no glass.
- **In the polish** the desk gives the glass back (second picture of `glass`), blurred and only a hand's breadth long.

## How to call it
```python
cam = WG.camera(3000., (0, -.515, .345), 540, -745.)        # level lens, shifted: his uprights stay upright, the glass is seen from 34 degrees above
h = WG.rings(t, amp=.0003); L = [WG.disc(...), WG.rect(...)]
s = WG.scene(P, cam, h, lights=L, desk=..., bill=...); E = WG.gathered(s, lamp)
O, M, (x, y) = WG.glass(P, cam, h, lights=L, desk=..., bill=...)     # O: colour times cover, cover
```
`Q` = pixels of the picture a layout pixel (.4 for a draft). See `put_glass` in `r_nervous.py` for the order: pool of light and shadow, glass, focus, picture in the polish.

## Four views that work (r_nervous.lens)
| view | what for |
|---|---|
| `top` | he behind the glass, rings readable at 6 cm |
| `water` | from above, 41 degrees: the lamp in pieces, the lamp whole |
| `edge` | from the side: the glass creeps to the end of the desk; needs its own slab (`slab`) |
| `pass` | the lens goes through the glass: at 17 cm it fills the picture, behind it the empty chair becomes his |

## Learned
- Slope decides, not height: .3 mm high waves 10 mm apart are enough to tear a lamp.
- Real rings of this size run 23 cm a second, at 24 frames that is a flicker. A tenth of that looks true and heavy.
- A disc of light has to stand where the mirrored view points: from the lens to the water, then up at the same angle. Work it out, do not search.
- A round glass looks the same from all sides: going round it needs no second render, only the lens moves.
- `bare_wall.py` (from r_suit_up): what the nets leave of the pale room between his fingers, beside his hair; a red flower in the window.
