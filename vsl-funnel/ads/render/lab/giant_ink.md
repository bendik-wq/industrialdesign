# GIANT INK: a drawn giant behind the real roofs, and the street that goes on above the picture

`giant_ink.py` stands a drawn figure of any size in handheld footage of a real street. Real twigs, roofs, signs and people hide him, his fingers lie on a real roof edge to the pixel, and above the top of the 16:9 picture the real walls and the real sky go on, so a 9:16 frame looks as if it had been filmed that way.
First used in the reel `more` ("How much more do you want?", `reels_motion/r_more.py`).

## The five parts
1. **The sky as a hold-out.** `street(run, solids, notsky, lines, tones)` describes one solved scene once. The blue channel is the key (sky is 250, wood, leaves and brick are under 90), so a twig gets its true share of sky and loses the sky's light in its edges (no bright rim when the sky goes dark). Pale walls are excluded with outlines that ride on pins. Nothing below the horizon is sky. `with G.behind(c): ...` draws far away.
2. **The picture goes on upward.** `solids` = real outlines continued far up, `tones` = their real colours. A white wall goes on as a white wall and fades only as fast as the sky beside it, a black awning goes on black. In the storm the pen takes over (`lines`: roof edge, corner, post as marker lines in true perspective).
3. **One light for the whole place.** `G.LIGHT = lambda T: 0..1` turns the filmed day into storm light and back: one continuous sky by height above the horizon, the sunlit street stays sunlit. It is a story value, not a look: in `more` the daylight comes back with every answered question.
4. **Contact.** The solved camera is right for the street but 5 to 60 px off on things a few steps away. `longform/sims/giant_ink_track.py` follows a flat piece of the place in the picture itself (outlines in `giant_ink_pins.py`), fit .98 to 1.0. `with G.on(c, 'post_a', pixel, X): ...` nails anything to it. A hand on a roof edge: `roofgrip()` in the reel.
5. **The figure.** `giant_ink_parts.py`: Blender builds the parts once, numpy bends the same points into any pose every frame (`banker(head=, gaze=, lid=, mouth=, hat=, hl=, curl_l=, ...)`), the pen of `blend_ink` draws them on flat paper. `_soft` and `_join` make one confident line out of the outline of a mesh. `facing()` takes out the stretch of a wide lens high above the picture, `reach()` puts a hand on a canvas point, `between()` walks him through the world.

## How to use it in another reel
```
import giant_ink as G, giant_ink_parts as P;  G.install()
G.street(1, solids=lambda T: [...], tones=lambda T: [(outline, BGR, by day, in the storm)], lines=lambda T: [...]);  G.LIGHT = lambda T: ...
@shot(t0, t1, dim=.02)
def f(c, t):
    at_ = G.facing(c.T, source_pixel, 600., 7.6, 100.)                       # his eyes at that pixel, 600 units away
    with G.on(c), G.behind(c): G.ink(c, G.body(P.banker(head=(0, .2, 0)), pos=at_[0], rot=at_[1], scale=at_[2]), w=...)
    G.edges(c)                                                               # the pen lines above the picture
```
Order of work: outline the sky's neighbours in one frame, add pins (`$LF/pins.json` while trying, then `giant_ink_pins.py`), `giant_ink_track.py NAME`, `show NAME OUT.jpg`, look at 24 frames, only then draw.

**Cost.** At 1080x1920 one banker is about 30 ms to pose and 60 to 90 ms to draw, the sky pass about 60 ms; 60 to 180 ms a frame for a whole shot, times eight only while the figure moves fast enough for motion blur. Bakes: 90 KB. Pins: seconds each.

## The reel in one paragraph
Most people see a giant when they look at a bank. He laughs, picks them up with two fingers, shakes everything they own into his bowler hat. If you let them. Then his fingers drum on the real awning: how are you removing the risk? His list of questions drops over the real parapet, and every question that is answered before he asks turns into a tick, costs him a head of height and brings some daylight back. At the end an ordinary man climbs down his own list, walks up, takes his hat off and asks: how much more do you want? He turns up at the other shoulder with the hat full of money, then small on a road sign, where nobody looks at him. "Let me say that again": he looks round, turns back to us, and behind the house a hat comes up. Which is frame 1.

| s | what he says | picture | real thing it touches |
|---|---|---|---|
| 0 | most people go to the bank | hat and face rise behind roofs and twigs, the day darkens; a tiny customer on the lamp post holds up a letter | post collar |
| 5.3 | they laugh at you | he bends down through the real tree and laughs, the customer is a flag on the post | post collar |
| 9.5 | take you for a ride | two fingers lift the customer off the post and swing him | post, canopy |
| 13.8 | guarantee, assets, home, business, everything | the hat goes round like a collection plate, each thing falls in on its word, then back on his head | canopy |
| 22.3 | if you let them | his face, his own raised finger, no ink | |
| 23.6 | how are you removing the risk | four fingers drum on the awning behind him | awning edge |
| 27.7 | a gamut of questions, materials you can present | **the picture of the reel**: list over the parapet, five ticks, he shrinks, the day comes back | parapet |
| 39.5 | the only thing left for them to say is how much more | he climbs down his list, walks up, hat in hand | wall, footpath |
| 48.6 | do you want some more money | other shoulder, the hat full of green | |
| 50.3 | highly unregulated, no one gives a f*ck | tiny on the round-about sign, the real head passes in front of him | post of the sign |
| 57.6 | let me say that again | he looks round, nobody there, then the hat behind the cream house | roof line |

One object carries it: the bowler hat (rises, collects, peeks, comes off, comes back full, rises).

## What I took from others
- Movement slows with the square root of size (Froude): [sjsu.edu/faculty/watkins/froude.htm](https://sjsu.edu/faculty/watkins/froude.htm). Animators start giants from motion capture slowed by at least half and give them longer anticipation: [Big, heavy animation](https://res.cloudinary.com/hrsvcp9vu/image/upload/v1641252319/production-TjoCZY/35240892f15b6625b626/BIG___HEAVY_ANIMATION___LinkedIn.pdf). Here a blink takes .42 s, a beat of his laugh .46 s.
- Low viewpoint, always something real in front of him, only parts of him visible: [Creating a gentle giant for I'm a Virgo](https://theasc.com/articles/creating-a-gentle-giant-for-im-a-virgo), [the illusion of scale](https://www.premiumbeat.com/blog/cinematography-tip-creating-the-illusion-of-scale/).
- Contact is what the eye checks ("bumping the lamp"): [Who framed Roger Rabbit](https://medium.com/@labjorfaap/who-framed-roger-rabbit-bumping-the-lamp-e72a5c22b354). And judge it at the size of a phone: [Monarch](https://awn.com/vfxworld/kaiju-vfx-are-all-rage-and-then-some-monarch-legacy-monsters).

## Tried and dropped
- A key on brightness, then on a colour score: bright fringes on every twig. The blue channel with the spill taken out solved it.
- Trusting the 3D solve for contact: 5 to 60 px of swimming on near things. Hence the pins.
- Darkness above the picture in daylight: a black column over a white wall reads as a mistake.
- The giant as tall as the frame: his hat ran into the captions. Now the captions keep one height above his hat (570), and 1180 from the moment he is an ordinary man.
- The ordinary man coming up the footpath from the far corner: too low in the frame, the phone's own buttons sit there. He climbs down his list instead, which is also funnier.
- A pile of small notes in the hat: grass. Eight notes that stand like flowers read as money.

## Notes for whoever goes on
Passers-by from source frame 606 on walk in front of the white wall on the right, later along the shops on the left. Nothing is drawn on them: the ordinary man stands on the left until 48.6 s and on the right after that. He keeps clear of the real head by himself (`beside()`).
Dark clean sky, sunlit street, flat paper, plain white moustache, four clear fingers.
