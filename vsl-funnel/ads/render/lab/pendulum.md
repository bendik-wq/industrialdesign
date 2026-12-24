# pendulum: a row of metronomes that really fall in and out of step, and write their own history

**Used in** `reels_motion/r_wavelength.py` ("They will never care like you do").

**The picture.** Metronomes stand on one board. The tip of every arm is chalk, the paper runs upward at a constant speed. In step = a curtain of parallel waves. Out of step = the waves tangle. Because the past stands above the present, one single still shows before and after and who was hit first: years in step at the top, the bend where the newcomer pushed in, the tangle at the bottom. It also says things without a word: a stop is a straight line, somebody who leaves is a line that ends, a whole row that goes silent is a band of straight lines.

## Use
```python
import pendulum as P
X = (n, N) places on the board at P.HZ           # they may be shoved aside: the shove swings their arms
th = P.track([(t, angle), ...], t0, t1)           # the hero arm: turning points, half a cosine between them. Two equal ones in a row = it waits and thinks
sim = P.bake('name', dict(t0=, t1=, X=X, L=1.7, hp=.2, P=1.25, A=.3, hero=dict(x=0, L=, hp=, th=th), K=, nerve=, calm=, hurt=, look=, act=, stop=, hit=, push=, kinds=))
st = P.Stage((0, 0, -1.79), k=1., x=0., A=None)   # where the board stands, its size, which place is in the middle, a 2x3 matrix that nails it to a moving picture
P.lines(c, st, X_tip, Z_tip, t, v=1.5, top=8.1, on=pen_down, relax=.35, zt=height); P.metronome(c, st, x, angle, tilt=, z=, k=, col=); P.board(c, st, give=lambda x: bend)
```
Tips come from `P.tip(X, th, ...)`. Units as everywhere: 1 = 200 canvas px.

## What is physics and what is directed
Directed: only the hero's turning points, so they land on the words. Everybody else is computed at 192 steps a second (9 s of work for 80 s, cached in `$LF/sims`):
- each metronome is a van der Pol oscillator with its own natural beat; neighbours feel each other through the board (`K`), that is why they find one beat by themselves;
- arms cannot pass through each other, nor through the hero's arm: a touch pushes and makes nervous (`hurt`);
- nerves travel to the neighbours (`nerve`) and fade (`calm`). At full nerves each one has its own way of taking it (`kinds` = beat x, swing x): one overdoes it, one freezes, one rushes, one trembles. That is what makes "no two alike" readable: line characters, not noise;
- a board that is pushed or lands swings all arms at once (`push`, `hit`); `look` = all stop and lean towards the hero, near ones first, and go on together; `act` = one of them does something on purpose; `stop` = one arm comes to rest for good.

## Recipes that worked
- **Loop for free.** One simulation, and the first act of the reel is the time after its last act (`U(T) = T + LEN`). The paper then carries the end into the beginning, no join.
- **Time-lapse.** "A few years": let simulation time run 4 times faster for a second. The paper rushes, the row stays in step.
- **A wide arm dips at its turning points**, its line would look like shells. `relax` pulls it straight to a clean wave within a third of a second.
- **Pull back and slow the paper together** (`k` 1 -> .77, `v` 1.5 -> 1.2): the whole story fits into one still.
- **Kill the detail when small.** Side faces of the pyramids are off: at 90 px they are double lines, close up they are ears.
- **Two brackets, one wave each** say "wavelength" better than any label.

## Stolen, with thanks
1. *Metronomes on a moving base are van der Pol oscillators* (Pantaleone 2002, https://www.uaa.alaska.edu/academics/college-of-arts-and-sciences/departments/physics-and-astronomy/_documents/metro.pdf): the escapement term, the coupling through the board, and the shove of the board that swings every arm at once.
2. *Stacked white lines on black, time as the second axis* (Craft's pulsar plot, https://www.scientificamerican.com/article/the-pulsar-chart-that-became-a-pop-icon-turns-50-joy-division-rsquo-s-unknown-pleasures/): repetition is the beauty, the one deviation is the story.
3. *A thing seems to think when it waits before it moves* (Lasseter 1987, https://www.evl.uic.edu/aej/527/papers/lasseter.pdf).

## Tried and dropped
- Thirty in rows on a table: a crowd, but "out of step" could only be seen in motion. One row that writes shows it in a still.
- The arm growing out from behind his own head: strong for a second, then an antenna.
- All of them nervous in the same way: fish scales. The tangle only became readable with a character for each.
- Small arcs over every white one ("their reach"): read as a low ceiling.
- A drawing that takes itself apart stroke by stroke for the one who goes: rags. It fades, its line ends, its place stays marked.
