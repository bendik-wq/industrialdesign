# paper_flood: paper as physics

Falling sheets, a wave, a hill, a heap that throws a picture as its shadow. All of it stands in the real, moving place (camera solve, `W.on(c)`), all of it is our pen: dark paper, white outline. Built for the reel `feedback` ("I'd be broke"): clients' wishes come one by one, then as a flood. Good for anything that piles up: mails, invoices, applications, tasks, reviews.

```python
import paper_flood as PF, world; W = world.get()
k = PF.fly(P0, V=.., R=.., size=(1.3, 1.8), secs=6, t0=.., wind=(1, 0, 0), ground=-5.3)      # 10 000 throws in a few seconds: bake, pick, k.save('NAME'), later PF.take('NAME')
P, R, bend, on = k.at(T - T0)
with W.on(c): PF.sheets(c, P, R, k.S, bend, write=1., dim=PF.hush(c, P, dim))                # hush = quiet under the caption
RAIN = PF.Rain(k, T0, ground); RAIN.at(T)                                                   # the same flights land on ground(x, y, T), also while it rises
PF.Swell(wid, length).at(H, foot, beta, turn, flow)      PF.Heap(x, y, step).at(height)      # the wave, the hill -> P, R, S, bend
PF.sheets(c, **PF.join(dict(P=.., R=.., S=.., dim=..), rain, wave))                          # several groups, one drawing order
```
| | |
|---|---|
| `lettered(('COFFEE', 'MACHINE'))` | a sheet with real words on it. `arts=` takes the number, `+ 1000` prints it on both sides, upright again after a flip |
| `readable(flight, ..)`, `seen(project, P, R, S, words)` | gives the words to the sheets that can really be read from the lens: big, free, upright |
| `art_from(c, items, plane, size)` | a Blender model becomes the same drawing on a flat sheet, seen from here to the pixel: "it was only paper" |
| `page(c)` | the page he really holds up, as a drawing; his fingers stay in front, the pen draws the part above the photo |
| `with PF.tucked(c):` | in front of him, but it slips behind his jaw |
| `confess(c, P, R, S, lamp, wall, disc)` | the heap's shadow on the wall. Places: `sims/paper_flood_heap.py` (your silhouette in `target()`, about a minute) |
| `Link(W, scene)` | one stretch of footage in two solved scenes: carry things over |

**Looks best** at `dim` .85 to 1 and camera size .84 to .95, sheets 1.3 x 1.8 units, him small and low, the dark above him for the paper.

## Rules learned
- **One thing lit.** Bright and thick is only what is near or meant; everything else gets `dim` .2 to .6. A layer without lines (`Swell.under`) closes the gaps. Without this it is wallpaper.
- **Three sheets with his words beat a hundred with squiggles.** Let `seen` choose them; words on a covered sheet are noise.
- **Every rise hangs on a word.** Pile on "priority", shoulder on "concerns", over his head on "complaints", the four "blah" to the top edge.
- **Throw thousands, keep one.** Judge flights on the screen, not in the room: where it enters, how it swings, how slowly it arrives. If the camera swings, no page can keep up: let it enter afterwards.
- A sheet that rushes past carries no writing (it turns into a grid) and none comes nearer than 3.4 units.
- Everything that switches on a cut (camera keys, layouts) switches half a frame early, or the first picture shows both.
- The shadow: hide the lamp in the heap, keep the picture above the caption, leave one piece out and let the last sheet bring it.

## How it works
A thin plate drags much air when it moves flat and none on edge. From that one fact (Kirchhoff's plate, added mass, lift, lift by turning, a spring for the bend) come swoop, stall, tumble and glide. The wave's sheets keep their size and slide up a profile curve that bends over. The heap is simulated annealing on 38 sheets until their joint shadow covers the drawing (99.7 %, 0.6 % spill).

**Cost** (one core): 400 sheets 10 ms in the preview, about 0.12 s at full quality, times 8 pictures of motion blur, times `flow.shutter(k)`: the wave takes about 3 s a finished frame with k = 3, everything else under 1 s (cutting him out takes longer). Frames do not depend on each other (tested: any order, bit for bit).

**Bakes** in `longform/sims/`: `paper_flood_make.py` (machine, table), `_page.py` (his page), `_falls.py` (flights), `_heap.py` (shadow heap, last page), `_office.py` (one set of axes for three takes: a joint camera model; do not run `world.py fit` after it).

## Tried and dropped
A sheet right in front of the lens, coins flying onto the therapist's face, table legs under the caption, paper on both sides of him in the last shot (pattern), moving in on his face while the paper is still coming.

## Stolen from (read as search extracts, the papers themselves were not opened)
1. The flight: [Andersen, Pesavento and Wang, fluttering and tumbling plates](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/unsteady-aerodynamics-of-fluttering-and-tumbling-plates/1FC26E817B4D5B91714C9875F070CF8D), and the real-time version by [Xie and Miyata](https://www.jaist.ac.jp/~xie/2013_tvc_Lightweight.html).
2. Few lines for a mass, "indication": [Winkenbach and Salesin, computer-generated pen and ink](https://grail.cs.washington.edu/projects/cg-illus).
3. A messy heap whose shadow is a clean picture: [Tim Noble and Sue Webster](https://en.wikipedia.org/wiki/Tim_Noble_and_Sue_Webster).

Also: layers instead of everything colliding with everything ([Houdini forum](https://www.sidefx.com/forum/topic/62486)); paper as a lit silhouette ([Gilliam on Brazil](https://www.dga.org/craft/dgaq/issues/0603-fall-2006/shot-to-remember-brazil)).

## What the engine could take over
One joint camera model when several takes show the same room (solve.py keeps them apart, so ink jumps at the cut). `cam()` cuts half a frame early by itself. `check` could know `tucked` and the real page: it reports both as strokes on his face.
