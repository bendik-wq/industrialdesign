# game_ink: a platform game that plays itself, drawn with the pen

One marker runner who can act, hundreds of attempts at the same jump in one picture, and every block that hits them is a real box that ends up in a real pile. Time runs both ways. Reel that uses all of it: `../reels_motion/r_boss_level.py`. Bakes: `../longform/sims/game_ink_boss.py` (500 attempts, 500 blocks), `../longform/sims/game_ink_shoulder.py` (his real shoulder as ground).

Good for: trying again and again, rejection, streaks, levels, "one out of n", anything that piles up until you can walk on it.

## Three things stolen
1. **All attempts at once.** Super Meat Boy replays every try of a level together once it is won: https://www.gamedeveloper.com/game-platforms/-i-super-meat-boy-i-s-mcmillen-explains-why-so-hard- . Here a ghost is a recorded input that runs through the same small game, so no two are alike and none is animated by hand.
2. **Forgiving physics.** Held jump, half gravity at the top of the arc, a moment of grace after the edge: https://maddymakesgames.com/articles/celeste_and_forgiveness/ . That is what makes a jump look hopeful before it fails.
3. **Hit stop.** Both freeze for two frames, that is where the weight comes from: https://www.ssbwiki.com/Hitlag . And for the boxes: small steps, soft contacts: https://box2d.org/posts/2024/02/solver2d/

## What is in the box
```python
from game_ink import *
v = View(1., w=(3.1, 0.), r=(0., 4.1))                  # the camera of the game: world (x right, z up) -> frame. k = size
run, info = attempt(8.0, hit=.40)                       # one run, takes off at reel second 8.0, is hit .4 s later; info['hit'] = when and where
figure(c, v, run(T), 1.15)                              # him. 1.15 = his height in units; hair=1..3 other men, hold=(l, r) both hands on something
walk = stroll(lambda T: 4 * ease((T - 3) / 2), 3, 5.4)  # any path (in body heights) -> walk or run, planted feet, ground=height(x)
P = act(walk(T), T, tilt=((3.2, 0.), (3.5, .5)))        # acting on top: tilt, lean, eyx, eyz, lid, brow, mouth ... through keys
bricks(c, v, X, H, tone, text='NO', apart=flying)       # any number of lettered blocks. X = x, z, turn; H = half sizes; tone = brightness of each
bed(c, v, X, H, lying, x0, x1)                          # call it first: dark mortar behind the heap, or the room shines through crooked gaps
crowd(c, v, rows, 1.15, .3)                             # hundreds of runners as quiet light
m = Money('boss_money'); X, fly = m.blocks(t); rows, who = m.runners(t)      # a bake at second t. 0 = the last block lies. t may run backwards
```
Also `stand`, `sit`, `poses`, `step`, `blend` (acting by hand), `melt` (fade a whole drawing as one picture), `line` (one line whose brightness changes along the way), `courses` + `tumble` (n boxes into a wall with even rows) and `settle` (a few loose boxes).

**A new pile:** copy `game_ink_boss.py`, set width, height of a course and how many, write the waves (`centre in seconds, how many, spread`) to the words he says. One take costs about a second, so cast 50 and keep the flattest.

**A real edge as ground:** `game_ink_shoulder.py` follows the folds of his shirt and reads outline and jaw from the cut-out for every frame. Give `stroll` that height as `ground`, move `v.w` with the cloth, and he stands on a real shoulder.

## Cost
At 1080x1920, one draw, one core: 500 lying blocks 11 ms, 213 runners 10 ms, one runner 1 ms, the busiest frame of the reel 37 ms. The shutter multiplies that by its sub-frames. Bake about 1 s, 3.6 MB.

## Rules that came out of it
- **Physics only where it is seen.** In the air the blocks pass each other and slow down sideways. They become heavy boxes from .2 units above their place. All 500 free from the hit on: they jam, hang and leave holes.
- **Even courses, crooked blocks.** The rows come from `courses`, the mess from the solver. So every block can be read, the count is true, and the top is a road.
- **One hero.** One runner in full white, all others at .17 to .39 and added as light. Heads hide who is behind them, so it is people and not a scribble.
- **Flying is big and bright, lying is small and dark.** Blocks fly at 1.3 times their size and get darker with depth and near the caption.
- **Sizes for a phone:** a runner at least 1.15 units, a two letter block at least .49 x .35. At .62 nobody saw him.
- **Waves end on a word.** The last block of a wave lies when he says the number; then everybody stands still and one single block closes the last gap.
- **Fear before the jump.** He looks down, steps back, then runs. A failed attempt leaves a small cross in the air: the empty pit is never empty again.
- Hit stop .075 s for both, he trembles by .03, a few drops of ink. No camera shake.

## Tried and dropped
- Every block a free body from hit to floor: chaos, and a surface nobody can walk on.
- Fading by mixing the line toward black: a dark hole in the shape of a man. Now crowds are added as light and single figures use `melt`.
- Following the shoulder by phase correlation: jumps. Optical flow on the folds of the shirt holds.
- A counter that counts every block: nervous. It only shows numbers he says.
