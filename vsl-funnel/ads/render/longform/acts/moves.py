"""Which moments get which effect. Times are timeline seconds. The rule: an effect is the consequence of something in the picture (it hit, it lit up, it broke), or it stops time so a big idea can be seen."""
from fx_layer import *
NO_MORPH = {('kicking', 'lever'), ('street', 'knock'), ('two_left', 'old_system'), ('days_290', 'knocking'), ('pieces_click', 'who_gets_paid'), ('knocking', 'on_top'), ('city', 'clinics'), ('two_plus_two', 'the_scale'), ('blah', 'to_the_boss'), ('dominoes', 'search_crowd'), ('call_the_owner', 'uphill'), ('hundreds', 'blah'), ('knock', 'waiting_to_retire'), ('waiting_to_retire', 'paint_the_picture'), ('flexible_bar', 'multiply')}
LEAVE, LAND = {}, {}
def go():
    import act_1, act_3
    T0 = lambda n: S(n)['t0']
    # -- time stops: the camera swings round a frozen moment
    remix('thousand_calls', ramp=[(495.5, 495.5), (497.9, 497.9), (498.35, 498.17), (499.45, 498.34), (500.15, 499.6), (500.95, 500.5)], orbit=lambda T: (swing(T, 497.7, 500.2, .5), hump(T, 497.8, 499.9, .10)), void=lambda T: .8 * hold(T, 497.2, 500.2, .6, .5), t1=500.95)
    remix('the_sum', ramp=[(1491.4, 1491.4), (1496.35, 1496.35), (1496.75, 1496.62), (1497.55, 1496.9), (1498.75, 1498.6), (1500., 1500.)], orbit=lambda T: (swing(T, 1495.9, 1498.7, .34), hump(T, 1496., 1498.6, .10)), void=lambda T: .5 * hold(T, 1495.8, 1498.6), shocks=[(a, p, k * .55, None) for a, p, k in hits('a7_sum', 1491.45)])
    remix('ten_slabs', ramp=[(1381.6, 1381.6), (1386.35, 1386.35), (1386.75, 1386.62), (1387.4, 1386.86), (1388.5, 1388.3), (1389., 1389.)], orbit=lambda T: swing(T, 1385.7, 1388.8, .30), shocks=[(1385.32, (-6.1, 0, 1.2), .9, WH)], rays=[(1392.3, 1393.7, (0, 6, .6), .55)], void=lambda T: .45 * hold(T, 1385.4, 1393.4))
    remix('not_failing', ramp=[(1048.4, 1048.4), (1052.2, 1052.2), (1052.65, 1052.52), (1053.35, 1052.72), (1053.95, 1053.55), (1056., 1055.8)], orbit=lambda T: swing(T, 1051.9, 1054.2, .24), shocks=[(a, p, k * 1.15, RED) for a, p, k in hits('a5_tower', 1050.85)])
    remix('first_domino', orbit=lambda T: hump(T, 800.2, 804.4, .20), shocks=[(800.62, (-6.6, 2, -.2), .55, GRN), (803.95, (7.2, 1.5, -.9), 1.2, GRN)])
    remix('price_falls', shocks=[(1357.75 + a, p, k * 1.4, RED) for a, p, k in hits('a7_tagfall')[:1]])
    # -- the room falls away, for scale
    remix('clinics', void=lambda T: .72 * hold(T, 1576.3, 1592.6, 1.6, .8), rays=[(1587.2, 1592., (0, 22, 1.), .5)])
    remix('city', void=lambda T: .65 * hold(T, 1568., 1573.2, 1.2, .5))
    remix('street', void=lambda T: .7 * hold(T, 996., 1003.2, 1.5, .4))
    remix('hundreds', void=lambda T: .6 * hold(T, 244., 249.2, .8, .4), orbit=lambda T: swing(T, 244.2, 249.4, .13))
    remix('thousand', void=lambda T: .5 * hold(T, 117.6, 122., .8, .4), rays=[(120.9, 122.1, (0, 5, -.5), .45)])
    # -- something lights up
    remix('moving_target', shocks=[(24. + 5.62, tuple(act_1._target_at(5.62) + (0, 0, 2.55)), 1., GRN)], rays=[(29.65, 31.5, lambda T: act_1._target_at(5.62) + (0, 0, 2.55), .75)])
    remix('lever', shocks=[(72.75, (-6.2, 0, 2.2), .6, None)], rays=[(72.9, 75.2, (-6.2, 0, 2.2), .6)])
    remix('the_key', shocks=[(760.08, (6.5, 0, .6), 1., GRN)], rays=[(760.05, 761.6, (6.5, 0, .8), .85)])
    st = 599.8; remix('seventeen', shocks=[(st + a, (5.4, .6, 1.2), .22 + .02 * i, None) for i, a in enumerate(act_3.T17[:-1])] + [(st + act_3.T17[-1], (6.4, 1.2, .55), 1.35, WH)], rays=[(st + act_3.T17[-1] + .05, 610.9, (6.4, 1.6, .9), 1.)])
    remix('minus_plus', rays=[(1622.4, 1640., (6.3, .4, 1.3), .7)], shocks=[(1622.35, (6.3, 0, 1.3), .45, None)], void=lambda T: .4 * ease((T - 1623.) / 1.5))
    remix('ghosted', rays=[(645.2, 647.2, (6.2, .4, .7), .6)], shocks=[(645.2, (6.2, 0, .7), .6, None)])
    remix('knock', rays=[(1007.7, 1009.2, (6.6, 1., .3), .5)])
    # -- things with weight
    remix('off_the_ledge', shocks=[(851. + 3.17, (5.3, 0, .6), 1., RED)])
    remix('only_yes', shocks=[(844.98, (-7., 3., .9), .7, GRN), (846.22, (7., 3., .9), .7, RED)])
    remix('two_doors', shocks=[(973.12, (-6., 1., .8), 1.1, None)])
    remix('high_striker', shocks=[(a, (4.9, 0, -2.), .45 + .12 * i, None) for i, a in enumerate((1511.25, 1512.55, 1515.62, 1520.95))])
    remix('three_to_five', shocks=[(a, p, k * .4, None) for a, p, k in hits('a6_500', 1147.35)[:7]])
    remix('seesaw', shocks=[(104.9 + .88, (-5.7, 2., -.3), .7, None), (104.9 + 5.7, (-3.2, 2., -.4), .8, GRN)])
    remix('kicking', shocks=[(64.6 + 1.52, (-5.6, 0, -1.6), .5, None), (64.6 + 2.86, (-5.6, 0, -1.8), .4, None)])
    # -- the office itself: it comes apart piece by piece when an idea is bigger than the room, and is put back afterwards
    def away(a, b, i=1.5, o=1.2): M.ROOM.append((a - .1, b + o + .1, lambda T: dict(peel=ease((T - a) / i) * (1 - ease((T - b) / o)))))
    def crumble(a, b, i=1.6, o=1.4): M.ROOM.append((a - .1, b + o + .1, lambda T: dict(atom=ease((T - a) / i) * (1 - ease((T - b) / o)))))
    away(496.6, 500., 1.2, 1.1); away(1567.6, 1592.2, 1.5, 1.6); crumble(995.4, 1002.4); away(243.9, 248.7, 1.3, 1.); crumble(117.4, 121.2, 1.3, 1.3)
    M.ROOM.append((1619., 1700., lambda T: dict(peel=ease((T - 1619.6) / 2.6))))                 # "it's minus": everything that is not needed is taken away. "It's addition": only he and the tag are left
    S('city')['t1'] = 1573.95
    # -- a slow swing, so depth is felt
    for n, a, b, k in (('on_top', 583.8, 592., .16), ('ai_sorts', 723., 731., .22), ('no_one_else', 1446., 1452.4, .16), ('ten_years', 1480.6, 1490., .12), ('above_market', 1406., 1412.6, .10), ('network', 961.5, 970., .10), ('doors', 191.5, 198., .10)):
        if S(n): remix(n, orbit=lambda T, a=a, b=b, k=k: swing(T, a, b, k))
