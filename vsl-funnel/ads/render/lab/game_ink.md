# game_ink: a platform game that plays itself, drawn with the pen

WORKING NOTES (reel boss_level, `../reels_motion/r_boss_level.py`; bake `../longform/sims/game_ink_boss.py`). Cleaned up at the end.

## Three things stolen
1. All attempts at once. Super Meat Boy shows every try of a level together when it is won (40 and more), "it reminds the player of just how hard he tried": https://www.gamedeveloper.com/game-platforms/-i-super-meat-boy-i-s-mcmillen-explains-why-so-hard- . Ghosts are recorded inputs, replayed through the same fixed-step game.
2. Forgiving physics: held jump, half gravity at the top (hang time), a moment of grace after the edge: https://maddymakesgames.com/articles/celeste_and_forgiveness/
3. Hit stop: both freeze for two or three frames, that is where weight comes from: https://www.ssbwiki.com/Hitlag . Boxes: small steps and soft contacts, as in Box2D 3: https://box2d.org/posts/2024/02/solver2d/

## Decisions
- The pit is the whole phone. It runs down behind him to the bottom of the frame, he sits in it. 500 real blocks fit exactly: 6.2 units wide, 40 courses. So 100 = his shoulders, 200 = his hair, 500 = level with the edge. Every NO can be read.
- World: x = 0 left edge of the pit, 6.2 right edge, z = 0 the ledge. Runner .62 high, block about .49 x .35. On screen the ledge is z = 4.8, his size .75.
- Waves of 100 attempts, one per number he says. Blocks fly free (pass each other), slow down sideways, and are real heavy boxes from the moment they arrive (soft-contact solver, sleep). Courses come from equal heights, disorder from the solver.
