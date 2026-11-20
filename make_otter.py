#!/usr/bin/env python3
"""Builds otter.svg: a pixel-art otter swimming across a banner.
Edit the sprite grids below ('.' = transparent) and run: python3 make_otter.py"""
import math

P = 6               # screen px per art pixel
W, H = 134, 34      # banner in art pixels (804x204 px)

COLORS = {
    'O': '#4B2E24', 'B': '#A9744F', 'D': '#7B4E34', 'L': '#F3DCC0', 'K': '#24150F',
    'P': '#F4A3A3', 'R': '#E3606E', 'S': '#F9C0CB', 'W': '#FFFFFF',
    'Y': '#FFD24D', 'y': '#FFF6C9', 'H': '#EE6F80', 'h': '#FFC9D1',
    'C': '#FFFFFF', 'c': '#F4E1E8',
    'E': '#8ED4E8', 'e': '#D2F1F8',                 # back wave
    'F': '#4FAFD3', 'f': '#A8E2F2', 'G': '#3D95BF', # front wave
}

HEAD = [  # 22 wide, front-facing
    "....OO..........OO....",
    "...ODDOOOOOOOOOODDO...",
    "..OBBBBBBBBBBBBBBBBO..",
    ".OBBBBBBBBBBBBBBBBBBO.",
    ".OBBBBBBBBBBBBBBBBBBO.",
    "OBBBBBBBBBBBBBBBBBBBBO",
    "OBBBKWBBBBBBBBBBKWBBBO",
    "OBBBKKBBBLLLLBBBKKBBBO",
    "OBBBBBBLLLLLLLLBBBBBBO",
    "OBPPBBLLLLKKLLLLBBPPBO",
    "OBBBBLLLLLLLLLLLLBBBBO",
    ".OBBBLLLLORROLLLLBBBO.",
    ".OBBBBLLLLOOLLLLBBBBO.",
    "..OBBBBLLLLLLLLBBBBO..",
    "...OOBBBBBBBBBBBBOO...",
    ".....OOOOOOOOOOOO.....",
]
BODY = [  # on its back, round belly up; starts at sprite row 7, col 7
    "............OOOOOOOOOOOOOOOOOOOOOOOO",
    ".......OOOOOLLLLLLLLLLLLLLLLLLLLLLLL",
    "....OOOLLLLLLLLLLLLLLLLLLLLLLLLLLLLL",
    "..OOLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLL",
    ".OBBLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLL",
    "OBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
    "OBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
    "ODDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD",
    ".ODDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD",
    "..OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
]
TAIL = [
    "OO........",
    "ODOO......",
    ".ODDOOOO..",
    "..ODDDDBBB",
    "...OOOOOO.",
]
FOOT = [".OOOO.", "ODDDDO", "ODPPDO", "ODDDDO", ".OBBO.", ".OBBO.", ".OBBO."]
SHELL = [  # seashell held in both paws
    ".....OOO.....",
    "....OSSSO....",
    "...OSRSRSO...",
    ".OODSRSRSDOO.",
    "ODDDOOOOODDDO",
    ".OOO.....OOO.",
]
HEART = [".HH.HH.", "HhHHHHH", "HHHHHHH", ".HHHHH.", "..HHH..", "...H..."]
SPARKLE = ["..Y..", "..Y..", "YYyYY", "..Y..", "..Y.."]
TWINKLE = [".Y.", "YyY", ".Y."]
CLOUD = [
    ".....CCCC.........",
    "...CCCCCCCC.CCC...",
    ".CCCCCCCCCCCCCCCC.",
    "CCCCCCCCCCCCCCCCCC",
    ".cccccccccccccccc.",
]
SW, SH = 60, 17        # sprite canvas
WATERLINE = 13         # sprite row that sits on the front wave
FRONT_Y, BACK_Y = 24, 20


def blank(w, h):
    return [['.'] * w for _ in range(h)]


def stamp(canvas, rows, ox, oy):
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                canvas[oy + y][ox + x] = c


def paths(rows, ox=0, oy=0):
    """One <path> per colour, merging horizontal runs."""
    by = {}
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c, n = row[x], 1
            while x + n < len(row) and row[x + n] == c:
                n += 1
            if c != '.':
                by.setdefault(c, []).append(f'M{ox + x} {oy + y}h{n}v1h-{n}z')
            x += n
    return ''.join(f'<path fill="{COLORS[c]}" d="{"".join(d)}"/>' for c, d in by.items())


def head26():
    g = [list('..' + r + '..') for r in HEAD]
    for x in (0, 1, 24, 25):
        g[9][x] = 'O'          # whiskers
    for x in (0, 1, 2, 23, 24, 25):
        g[11][x] = 'O'
    return g


def feet(foot1_y, foot2_y):
    """Only the feet change between the two paddle frames."""
    feet = blank(SW, SH)
    stamp(feet, FOOT, 8, foot1_y)
    stamp(feet, FOOT, 13, foot2_y)
    return feet


def rest():
    g = blank(SW, SH)
    stamp(g, BODY, 7, 7)
    stamp(g, TAIL, 0, 9)
    stamp(g, SHELL, 20, 3)
    stamp(g, head26(), 34, 0)
    return g


def wave(base, amp, fill, top, deep=None, foam=()):
    w, off = W + 32, base - amp
    g = blank(w, H - off)
    for x in range(w):
        t = base + round(amp * math.sin(2 * math.pi * x / 32)) - off
        g[t][x] = top
        for y in range(t + 1, H - off):
            g[y][x] = deep if deep and y + off >= base + 6 else fill
    for fx, fy in foam:
        for k in range(0, w - fx - 1, 32):
            g[fy - off][fx + k] = g[fy - off][fx + k + 1] = 'W'
    return paths(g, 0, off)


def sky():
    bands = ['#FFF5EE', '#FDEDE8', '#FBE4E3', '#F8DCE2']
    return ''.join(f'<rect y="{i * 5}" width="{W}" height="{5 if i < 3 else H}" fill="{c}"/>'
                   for i, c in enumerate(bands))


def sprite(rows, x, y, cls='', style=''):
    a = f' class="{cls}"' if cls else ''
    a += f' style="{style}"' if style else ''
    return f'<g{a}>{paths(rows, x, y)}</g>'


blink = blank(SW, SH)
for x in (40, 41, 52, 53):
    blink[6][x] = 'B'   # eyelid over the top half of each eye

wake = ["....WWW.......", "WW.......WWW.."]

oy = (FRONT_Y - WATERLINE) * P

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W * P} {H * P}" width="{W * P}" height="{H * P}" shape-rendering="crispEdges" role="img" aria-labelledby="t">
<title id="t">A pixel-art otter floating on its back, holding a seashell, paddling across the water</title>
<style>
.swim  {{ animation: swim 24s steps({(W + SW)}) infinite; }}
.bob   {{ animation: bob 1.6s steps(1) infinite; }}
.fa    {{ animation: fa .8s steps(1) infinite; }}
.fb    {{ opacity: 0; animation: fb .8s steps(1) infinite; }}
.blink {{ opacity: 0; animation: blink 3.5s steps(1) infinite; }}
.heart {{ opacity: 0; animation: rise 4s steps(1) infinite; }}
.tw    {{ animation: tw 1.6s steps(1) infinite; }}
.cloud {{ animation: cloud 40s steps(20) infinite alternate; }}
.front {{ animation: wave 3.2s steps(32) infinite; }}
.back  {{ animation: wave 6.4s steps(32) infinite; }}
@keyframes swim  {{ from {{ transform: translateX(-{SW * P}px); }} to {{ transform: translateX({W * P}px); }} }}
@keyframes bob   {{ 50% {{ transform: translateY(-1px); }} }}
@keyframes fa    {{ 50% {{ opacity: 0; }} }}
@keyframes fb    {{ 50% {{ opacity: 1; }} }}
@keyframes blink {{ 92% {{ opacity: 1; }} 96% {{ opacity: 0; }} }}
@keyframes rise  {{ 0% {{ opacity: 1; }} 10% {{ transform: translateY(-1px); }} 20% {{ transform: translateY(-2px); }} 30% {{ transform: translateY(-3px); }} 40% {{ transform: translateY(-4px); }} 50% {{ transform: translateY(-5px); }} 60% {{ transform: translateY(-6px); opacity: 1; }} 70% {{ opacity: 0; }} }}
@keyframes tw    {{ 50% {{ opacity: 0; }} }}
@keyframes cloud {{ to {{ transform: translateX(20px); }} }}
@keyframes wave  {{ to {{ transform: translateX(-32px); }} }}
@media (prefers-reduced-motion: reduce) {{
  * {{ animation: none !important; }}
  .swim {{ transform: translateX({(W - SW) // 2 * P}px); }}
}}
</style>
<g transform="scale({P})">
{sky()}
{sprite(CLOUD, 12, 4, 'cloud')}
{sprite(CLOUD, 86, 2, 'cloud', 'animation-delay:-20s')}
{sprite(SPARKLE, 60, 3, 'tw')}
{sprite(TWINKLE, 120, 9, 'tw', 'animation-delay:-.8s')}
{sprite(SPARKLE, 108, 11, 'tw', 'animation-delay:-.4s')}
{sprite(TWINKLE, 42, 11, 'tw', 'animation-delay:-1.2s')}
<g class="back">{wave(BACK_Y, 1, 'E', 'e')}</g>
</g>
<g class="swim"><g transform="translate(0 {oy}) scale({P})">
<g class="bob">
{sprite(feet(3, 2), 0, 0, 'fa')}
{sprite(feet(2, 3), 0, 0, 'fb')}
{sprite(rest(), 0, 0)}
{sprite(blink, 0, 0, 'blink')}
</g>
{sprite(HEART, 23, -5, 'heart')}
{sprite(HEART, 31, -7, 'heart', 'animation-delay:-2s')}
</g></g>
<g transform="scale({P})"><g class="front">{wave(FRONT_Y, 2, 'F', 'f', 'G', foam=((6, FRONT_Y + 4), (22, FRONT_Y + 8)))}</g></g>
<g class="swim"><g transform="translate(0 {oy}) scale({P})">{sprite(wake, -16, WATERLINE + 1)}</g></g>
</svg>
'''

if __name__ == '__main__':
    assert all(len(r) == 22 for r in HEAD), 'HEAD rows must be 22 wide'
    assert len({len(r) for r in BODY}) == 1, 'BODY rows must be equal width'
    with open('otter.svg', 'w') as f:
        f.write(svg)
    print(f'wrote otter.svg ({len(svg) // 1024} KB)')
