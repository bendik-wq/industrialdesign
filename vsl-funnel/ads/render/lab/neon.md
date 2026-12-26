# neon: type and graphics of the studio look (first version)
`import neon as N`. Every piece: `fn(tau, dur, ...) -> dict(rgba, glow, light, z, box)`, float32 BGR 1080 x 1920, display 0..1. `box` = the only area where rgba is not empty (faster to lay down).
Placing: `N.at(T, [(0., 2.1, 'title', (('100% VENDOR FINANCE', 'IS IMPOSSIBLE'), dict(hot=1))), (2.1, 2.9, 'caption', dict(text='IT IS|A SCAM', key='A SCAM', tone='red'))])` -> list of layers. T and FPS (24000/1001) in seconds; `N.FPS = 30` for another rate.
Laying down: `N.comp(bg, layers)` shows it: light map (linear light, 1 = full) on what is around, then `out + glow * (1 - out)` (screen), then rgba over.
Pieces so far: `title(top, bottom, tone, hot, width)`, `caption(text, tone, key, cap)`, `quiet`, `hand`. `inn` / `out`: smear, mosaic, drift, letters (in only), fade, cut; `nin` / `nout` frames.
