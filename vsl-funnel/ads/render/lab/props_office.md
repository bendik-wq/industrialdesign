# props_office: a telephone and a plastic chair, every lamp in its own picture

`props_office.py`, used by `reels_motion/r_suit_up.py`. Black bakelite telephone with a finger wheel (body, wheel with ten holes and figures, saddles, receiver, coiled cord) and a one-piece white plastic chair with slots and arms. No name, no sign.

```
. env.sh suit_up
for l in body mirror floor bare; do $BPY props_office.py render phone $l 1 160; done ; python3 props_office.py clean phone
```
- **Views**: `phone` (on the desk, 1.30 m away, for a desk whose far edge is at y 1408), `phone_near` (.80 m away, table top at .88 m), `chair` (3.2 m away, on the floor). `box` = the part of the 1080 x 1920 layout that is rendered.
- **Layers**: `body`; `mirror` = the thing as the table top gives it back (geometry and lamps turned over); `floor` and `bare` = a white table with and without the shadow, their quotient is the shadow, one a lamp. The chair needs only `body`.
- **Lamps** (light groups, all white; colour and strength belong to the edit): `lamp` the desk lamp of club_room.py, `rim` a long strip behind and above (it draws the edge along receiver and saddles that makes black readable on black), `cold` the tall night window behind on the right, `key` his light, and for the day `day` a white ceiling with rows of lamps, `win` a bright slit behind on the right, `env` the bright room all round. So one render stands in the library at night and in a cafe at noon, and can go from one to the other.
- **clean**: the denoiser on every lamp apart (as in steel_light.py) -> `$LF/tmp/props/VIEW.npz`: `lamp cold ...` light, `a` cover, `m_*` + `ma` mirror, `s_*` what is left of each lamp's light on the table.
- Look at the shapes without Blender first: any drawing of the meshes in painter's order shows proportions in a second.

## The table and the two worlds (in r_suit_up.py, for the next reel of this kind)
- `laminate(I, cover, camera, world, day)`: a pale table in front of him, colour measured on the table behind him in the take. Its far edge hides the lower edge of the take: he can sit at two fifths of the height instead of at the bottom, and no ceiling has to be invented above him. The filmed picture must reach the top: `te - 2150 * s <= 0`.
- `privacy(picture, his cover)`: people, posters and signs of the place out of focus, with a blur that knows where he is.
- What goes: `GO`; each piece has its own way out (the town falls, shelf after shelf, the woodwork flies up, the lamp leaves to the side, the chair sinks, the walnut is drawn away under the telephone). The light of the day rises evenly over all of it (`DAY`), in stops: no flash. Dark, the filmed room gets more contrast and a breath of blue, otherwise it looks like fog.
- He goes from one light to the other along the mean of the logarithms (`mix` in `frame`), the shape of him does not change by a pixel.
- Fast hands before a pale wall (`web`): the nets keep the wall between the fingers and cut blurred tips off. The empty room is known (`platebuild.py`) and has no colour: how far a pixel is on the way from wall to skin is its cover. What is darker than skin is he; beside his temple nothing pale is his. Look at every hand on a dark ground before rendering, a contact sheet of all frames takes a minute.
- Words lie on the table (dark ink by day, ivory at night): `r_suit_up.py hands` finds any skin inside a caption by colour; the hand tracker loses fast hands.
- Letters with their own light come after the film grade, else its halation gives them a glow.
