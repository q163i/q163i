"""Generate the animated profile banner (light and dark) as plain SVG.

The right side is the same GPU-cluster dot grid as q163i.github.io: every 6x6 block is a node,
and the nodes light up stage by stage through one MLOps cycle (Code, Train, Eval, Build, Scan,
Deploy, Monitor). Everything is CSS inside the SVG, so GitHub renders it without JavaScript.

Run: python3 assets/make_banner.py   (writes assets/banner-light.svg and assets/banner-dark.svg)
"""
from pathlib import Path

W, H = 1200, 360
GAP = 14                      # distance between dots
BLOCK = 7 * GAP               # 6 dots + one gap per block
GX, GY = 690, 30              # top-left corner of the grid
COLS, ROWS = 5, 3             # blocks across and down
CYCLE = 9.0                   # seconds for one full MLOps cycle

STAGE_COLOURS = {'code': '#2563EB', 'train': '#EA580C', 'eval': '#CA8A04', 'build': '#0891B2',
                 'scan': '#E11D48', 'deploy': '#16A34A', 'monitor': '#0F766E'}

# which nodes each stage holds: rows 0-1 are GPU nodes, row 2 are CPU nodes
gpu = [(r, c) for r in (0, 1) for c in range(COLS)]
cpu = [(2, c) for c in range(COLS)]
STAGES = [  # (key, start s, end s, nodes, per-node delay s)
    ('code', 0.0, 1.0, cpu[:2], 0),
    ('train', 1.0, 3.0, gpu[:8], 0),
    ('eval', 3.0, 4.2, gpu[:4], 0),
    ('build', 4.2, 5.4, cpu, 0.12),
    ('scan', 5.4, 6.6, cpu[:4], 0),
    ('deploy', 6.6, 7.8, cpu[:3], 0.3),   # rolled out node by node
    ('monitor', 7.8, 9.0, cpu[:2], 0),
]


def pct(s):
    return f'{max(0.0, min(100.0, s / CYCLE * 100)):.2f}%'


def keyframes(node, base):
    """Fill keyframes for one node over the whole cycle: base colour, the stage colour while busy."""
    frames = [('0%', base)]
    for key, start, end, nodes, delay in STAGES:
        if node not in nodes:
            continue
        on = start + nodes.index(node) * delay
        frames += [(pct(on), base), (pct(on + 0.15), STAGE_COLOURS[key]),
                   (pct(end - 0.15), STAGE_COLOURS[key]), (pct(end), base)]
    frames.append(('100%', base))
    return ' '.join(f'{p} {{ fill: {c}; }}' for p, c in frames)


def banner(theme):
    dark = theme == 'dark'
    bg, ink, muted, dot = ('#0D1117', '#E6EDF3', '#8B949E', '#30363D') if dark else ('#FFFFFF', '#16181D', '#6B7280', '#D3D7DE')
    link = '#58A6FF' if dark else '#1F4FC9'
    css, groups = [], []
    for r in range(ROWS):
        for c in range(COLS):
            name = f'n{r}{c}'
            css.append(f'@keyframes {name} {{ {keyframes((r, c), dot)} }}')
            css.append(f'.{name} {{ fill: {dot}; animation: {name} {CYCLE}s linear infinite; }}')
            x0, y0 = GX + c * BLOCK, GY + r * BLOCK
            circles = ''.join(f'<circle cx="{x0 + i * GAP}" cy="{y0 + j * GAP}" r="2.6"/>' for j in range(6) for i in range(6))
            groups.append(f'<g class="{name}">{circles}</g>')
    # stage legend under the grid, each word lit while its stage runs
    legend, lx = [], GX
    for key, start, end, _, _ in STAGES:
        css.append(f'@keyframes l{key} {{ 0%, {pct(start)} {{ fill: {muted}; }} {pct(start + 0.1)}, {pct(end - 0.1)} {{ fill: {STAGE_COLOURS[key]}; }} {pct(end)}, 100% {{ fill: {muted}; }} }}')
        css.append(f'.l{key} {{ animation: l{key} {CYCLE}s linear infinite; }}')
        legend.append(f'<text class="leg l{key}" x="{lx}" y="{GY + (ROWS - 1) * BLOCK + 5 * GAP + 34}">{key}</text>')
        lx += len(key) * 8.2 + 18
    serif = "Georgia, 'Times New Roman', serif"
    sans = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Roman Litvinov, Senior Software Engineer, ML infrastructure. I build GPU platforms and MLOps for AI research teams.</title>
<style>
  .name {{ font: 400 52px {serif}; fill: {ink}; letter-spacing: -0.5px; }}
  .role {{ font: 500 20px {sans}; fill: {muted}; }}
  .role tspan {{ fill: {link}; font-weight: 600; }}
  .head {{ font: 400 27px {serif}; fill: {ink}; }}
  .open {{ font: 500 16px {sans}; fill: {ink}; }}
  .leg {{ font: 500 13px ui-monospace, 'SF Mono', Menlo, monospace; }}
  {' '.join(css)}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<rect width="{W}" height="{H}" fill="{bg}"/>
<text class="name" x="40" y="96">Roman Litvinov</text>
<text class="role" x="42" y="134">Senior Software Engineer · <tspan>ML infrastructure</tspan></text>
<text class="head" x="40" y="200">I build GPU platforms and MLOps</text>
<text class="head" x="40" y="236">for AI research teams.</text>
<circle cx="47" cy="285" r="5" fill="#1F9D55"/>
<text class="open" x="62" y="290">Open to fast-growing teams with ambitious ML products</text>
{''.join(groups)}
{''.join(legend)}
</svg>
'''


out = Path(__file__).parent
for theme in ('light', 'dark'):
    (out / f'banner-{theme}.svg').write_text(banner(theme))
    print('wrote', out / f'banner-{theme}.svg')
