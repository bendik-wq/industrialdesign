import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
new(); floor(-2.6); random.seed(3)
bake('demo_blocks', [box((-7 + (i % 3) * 1.1 + random.uniform(-.1, .1), .3, 4 + i * 1.3), (.95, .95, .95), rot=(random.uniform(-.4, .4), random.uniform(-.4, .4), random.uniform(-.4, .4))) for i in range(9)], 4)
