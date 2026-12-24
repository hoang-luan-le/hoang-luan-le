"""Draw every picture on the profile. Text becomes outlines, so it looks the same everywhere.

Run from the top folder: pip install fonttools brotli, then python scripts/draw.py
"""

import math
from pathlib import Path
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS = str(Path(__file__).resolve().parents[1] / "fonts") + "/"
FACE = {"b": "chakra-petch-latin-700-normal.woff2", "m": "chakra-petch-latin-500-normal.woff2", "s": "chakra-petch-latin-600-normal.woff2"}
BG, WALL, LINE, STEEL, LIGHT, WHITE, ICE, BLUE, DIM = "#060b14", "#0b1422", "#15263a", "#27405a", "#7f9ab3", "#eef7ff", "#5fdcff", "#1687d9", "#a9bfd3"
RED = "#ff6b7d"
OUT = Path("assets")

@lru_cache
def face(k):
    f = TTFont(FONTS + FACE[k]); return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm

def width(s, size, k="m"):
    f, g, c, u = face(k); return sum(g[c[ord(ch)]].width for ch in s) * size / u

def text(x, y, s, size, fill=WHITE, k="m", anchor="start"):
    f, g, c, u = face(k); q = size / u
    if anchor != "start": x -= width(s, size, k) / (2 if anchor == "middle" else 1)
    pen = SVGPathPen(g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        gl = g[c[ord(ch)]]; gl.draw(TransformPen(pen, (q, 0, 0, -q, x, y))); x += gl.width * q
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

def lines(x, y, rows, size, lead, **kw):
    return "".join(text(x, y + i * lead, r, size, **kw) for i, r in enumerate(rows))

GRADS = (f'<linearGradient id="room" x2="0" y2="1"><stop stop-color="#0a1322"/><stop offset=".72" stop-color="#12283f"/><stop offset=".73" stop-color="#0a1626"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
         '<linearGradient id="tube" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="-26" y2="26"><stop stop-color="#fff"/><stop offset=".45" stop-color="#dbe8f2"/><stop offset="1" stop-color="#7c97ae"/></linearGradient>'
         '<linearGradient id="post" x2="1"><stop stop-color="#f4faff"/><stop offset=".5" stop-color="#d5e3ee"/><stop offset="1" stop-color="#7893aa"/></linearGradient>'
         '<linearGradient id="clean" x2="1" y2="1"><stop stop-color="#7be4ff"/><stop offset="1" stop-color="#1687d9"/></linearGradient>'
         '<linearGradient id="beam"><stop stop-color="#5fdcff" stop-opacity=".55"/><stop offset="1" stop-color="#5fdcff" stop-opacity=".04"/></linearGradient>'
         '<linearGradient id="calm"><stop offset=".72" stop-color="#0c1828"/><stop offset="1" stop-color="#0c1828" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="haze"><stop stop-color="#3fb6ff" stop-opacity=".38"/><stop offset="1" stop-color="#3fb6ff" stop-opacity="0"/></radialGradient>')

def svg(w, h, title, body, css="", r=22):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title><defs>{GRADS}</defs>'
            f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{r}"/></clipPath><g clip-path="url(#card)">{body}</g></svg>')

def wall(w, h, floor, cx, ring=0, cy=0, clear=0):
    """A dark lab: a lit back wall, a floor running to the horizon and, if asked, a ring of light."""
    top = floor - 74 if h < 600 else floor - 96
    rays = "".join(f"M{cx + (x - cx) * .22:.0f} {top}L{x} {h}" for x in range(cx - 1500, cx + 1501, 150))
    rows = "".join(f"M0 {top + (h - top) * k:.0f}H{w}" for k in (.1, .26, .5, .82))
    out = (f'<rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{top}" fill="#0c1828"/><ellipse cx="{cx}" cy="{top}" rx="{min(w * .5, 560):.0f}" ry="{top * .8:.0f}" fill="url(#haze)"/>'
           f'<rect y="{top}" width="{w}" height="{h - top}" fill="#081120"/><path d="{rays}{rows}" stroke="#1c4260" stroke-width="1.5" fill="none"/><path d="M0 {top}H{w}" stroke="#3a86b4" stroke-width="2"/>')
    if clear:  # keep the floor lines away from the words
        out += f'<path d="M0 0H{clear}V{h}H0Z" fill="url(#calm)"/>'
    if ring:
        c = 2 * math.pi * ring
        out += (f'<g fill="none"><circle cx="{cx}" cy="{cy}" r="{ring}" stroke="#1d425e" stroke-width="16"/><g transform="translate({cx} {cy})"><g style="animation:halo 40s linear infinite"><circle r="{ring}" stroke="{ICE}" stroke-width="4" stroke-linecap="round" stroke-dasharray="{c * .17:.0f} {c * .08:.0f} {c * .04:.0f} {c * .21:.0f}"/></g></g>'
                f'<circle cx="{cx}" cy="{cy}" r="{ring - 26}" stroke="#1d425e" stroke-width="2" stroke-dasharray="2 12"/></g>')
    return out

# ---------------------------------------------------------------- the arm
T, N = 2.6, 8                       # seconds per block, 7 blocks and one pause
LOOP = T * N
SX, SY, L1, L2 = 80, 214, 190, 185  # shoulder and arm lengths
GRIP = 56                           # wrist to block centre
PICK, BELT, FLOOR, B = 436, 300, 372, 44
SLOT = [(246, 328), (294, 328), (342, 328), (246, 282), (294, 282), (342, 282)]
BAD = 3                             # this one goes in the reject bin
BIN = (176, 296)
TILT = [-13, 9, -7, 16, -10, 12, -15]
goal = []
for i in range(7): goal.append(BIN if i == BAD else SLOT[i - (i > BAD)])

ease = lambda p: p * p * (3 - 2 * p)
def way():
    pts = []
    for i in range(7):
        t0, (gx, gy) = i * T, goal[i]; high = min(148, gy - GRIP - 60)
        pts += [(t0, PICK, 168), (t0 + .35, PICK, BELT - B / 2 - GRIP), (t0 + .5, PICK, BELT - B / 2 - GRIP), (t0 + .85, PICK, 150),
                (t0 + 1.4, gx, high), (t0 + 1.75, gx, gy - GRIP), (t0 + 1.9, gx, gy - GRIP), (t0 + 2.15, gx, high)]
    return pts + [(7 * T, PICK, 168), (LOOP, PICK, 168)]
WAY = way()
def wrist(t):
    for (a, x0, y0), (b, x1, y1) in zip(WAY, WAY[1:]):
        if a <= t <= b: p = ease((t - a) / (b - a)); return x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
def joints(t):
    x, y = wrist(t); dx, dy = x - SX, y - SY; d = math.hypot(dx, dy); assert d < L1 + L2, (t, d)
    a = math.atan2(dy, dx) - math.acos((L1 ** 2 + d * d - L2 ** 2) / (2 * L1 * d))
    ex, ey = L1 * math.cos(a), L1 * math.sin(a); g = math.atan2(dy - ey, dx - ex)
    return [math.degrees(v) for v in (a, g - a, -g)]

def frames(name, keys):
    """keys: [(seconds, css)]; drops frames that repeat both neighbours."""
    keep = [k for i, k in enumerate(keys) if i in (0, len(keys) - 1) or not keys[i - 1][1] == k[1] == keys[i + 1][1]]
    return f"@keyframes {name}{{" + "".join(f"{min(t, LOOP) / LOOP * 100:.2f}%{{{c}}}" for t, c in keep) + "}"
def thin(vals, tol=.25):
    out = [0]; i = 0
    while i < len(vals) - 1:
        j = i + 1
        while j + 1 < len(vals) and all(abs(vals[i][1] + (vals[j + 1][1] - vals[i][1]) * (vals[m][0] - vals[i][0]) / (vals[j + 1][0] - vals[i][0]) - vals[m][1]) < tol for m in range(i + 1, j + 1)): j += 1
        out.append(j); i = j
    return [vals[k] for k in out]
def blink(name, on):
    """Visible only during the given (start, end) times."""
    k = [(0, "opacity:%d" % any(a <= 0 < b for a, b in on))]
    for a, b in sorted(on):
        if a > 0: k += [(a, "opacity:0"), (a + .01, "opacity:1")]
        if b < LOOP: k += [(b, "opacity:1"), (b + .01, "opacity:0")]
    k.append((LOOP, "opacity:%d" % any(b >= LOOP for a, b in on))); return f"@keyframes {name}{{" + "".join(f"{t / LOOP * 100:.3f}%{{{c}}}" for t, c in k) + "}"

def plain(w, h, cx):
    return f'<rect width="{w}" height="{h}" fill="#0c1828"/><ellipse cx="{cx}" cy="{h * .7:.0f}" rx="{w * .42:.0f}" ry="{h * .6:.0f}" fill="url(#haze)"/>'

def tile(kind, i=0):
    if kind == "clean":
        cells = "".join(f'<rect x="{-15 + 11 * c}" y="{-15 + 11 * r}" width="8" height="8" rx="1.5"/>' for r in range(3) for c in range(3))
        return f'<rect x="-22" y="-22" width="44" height="44" rx="7" fill="url(#clean)"/><g fill="#fff">{cells}</g>'
    if kind == "bad":
        return f'<path d="M-22-16L-14-22H22V14L14 22H-22Z" fill="#33232f"/><path d="M-9-9L9 9M9-9L-9 9" stroke="{RED}" stroke-width="6" stroke-linecap="round"/>'
    gone = [(1, 5), (0, 7), (4,), (), (2, 3), (6, 8), (1,)][i]; off = [(3, 2), (-2, 3), (2, -3), (0, 0), (-3, -2), (3, 0), (-2, 2)][i]
    cells = "".join(f'<rect x="{-15 + 11 * (n % 3) + (off[0] if n % 2 else 0)}" y="{-15 + 11 * (n // 3) + (off[1] if n % 2 == 0 else 0)}" width="8" height="8" rx="1.5" opacity="{.4 if n % 4 == 1 else .9}"/>' for n in range(9) if n not in gone)
    shape = ["M-22-14L-15-22H22V22H-22Z", "M-22-22H22V22H-10L-22 12Z", "M-22-22H12L22-10V22H-22Z", "", "M-22-22H22V14L15 22H-22Z", "M-22-15L-14-22H22V22H-22Z", "M-22-22H22V22H-13L-22 14Z"][i]
    return f'<path d="{shape}" fill="#3b526b"/><g fill="#b4c8da">{cells}</g>'

raw = lambda i: tile("bad") if i == BAD else tile("messy", i)

def scene(right):
    css, out = [], []
    ts = [i * .05 for i in range(int(LOOP / .05) + 1)]
    for n, name in enumerate(("sh", "el", "wr")):
        v = thin([(t, joints(t)[n]) for t in ts]); css.append(f"@keyframes {name}{{" + "".join(f"{t / LOOP * 100:.2f}%{{transform:rotate({a:.1f}deg)}}" for t, a in v) + "}")
    still = 4 * T + 1.15; pose = joints(still)
    A = lambda name, base="": f'style="animation:{name} {LOOP}s linear infinite;{base}"'
    # belt with waiting blocks
    step = lambda t: sum(ease(max(0, min(1, (t - i * T - .95) / 1.1))) for i in range(7))
    out.append(f'<g><rect x="{PICK - 34}" y="{BELT}" width="{right - PICK + 80}" height="22" rx="11" fill="{STEEL}"/><path d="M{PICK - 24} {BELT + 3}H{right + 40}" stroke="{ICE}" stroke-width="3" stroke-linecap="round"/>'
               f'<path d="M{PICK - 22} {BELT + 13}H{right + 400}" stroke="{LIGHT}" stroke-width="4" stroke-dasharray="6 24" stroke-linecap="round" {A("belt")}/>'
               + "".join(f'<path d="M{x - 9} {BELT + 22}H{x + 9}L{x + 5} {FLOOR}H{x - 5}Z" fill="{LINE}"/>' for x in range(PICK + 4, right + 60, 150)) + "</g>")
    css.append(frames("belt", [(t, f"stroke-dashoffset:{step(t) * 90:.0f}") for t in ts[::2]]))
    for i in range(7):
        k = []
        for t in ts[::2]:
            d = i - step(t); picked = t > i * T + .45
            if picked: d = i + 7 - step(t)
            k.append((t, d))
        near = [(t, f"transform:translate({PICK + 90 * min(d, 5):.1f}px,{BELT - 22}px)") for t, d in k]
        # hide while it jumps back to the end of the belt
        tp = i * T + .45
        near = [x for x in near if not tp - .06 < x[0] < tp + .06] + [(tp, f"transform:translate({PICK}px,{BELT - 22}px);animation-timing-function:step-end"), (tp + .01, f"transform:translate({PICK + 450}px,{BELT - 22}px)")]
        near.sort(key=lambda x: x[0]); css.append(frames(f"b{i}", near))
        d = (i - 4) % 7 if i != 4 else 7
        out.append(f'<g {A(f"b{i}", f"transform:translate({PICK + 90 * min(d - .4, 5):.0f}px,{BELT - 22}px)")}><g transform="rotate({TILT[i]})">{raw(i)}</g></g>')
    # pallet, reject bin and finished blocks
    for i in range(7):
        t1 = i * T + 1.82; gx, gy = goal[i]
        if i == BAD:
            css.append(f"@keyframes p{i}{{0%,{(t1 - .01) / LOOP * 100:.3f}%{{opacity:0;transform:translate({gx}px,{gy}px)}}{t1 / LOOP * 100:.3f}%{{opacity:1;transform:translate({gx}px,{gy}px);animation-timing-function:ease-in}}{(t1 + .3) / LOOP * 100:.3f}%{{opacity:1;transform:translate({gx}px,{gy + 58}px) rotate(24deg)}}{(t1 + .32) / LOOP * 100:.3f}%,to{{opacity:0;transform:translate({gx}px,{gy + 58}px)}}}}")
            out.append(f'<g {A(f"p{i}", "opacity:0")}>{tile("bad")}</g>')
        else:
            css.append(f"@keyframes p{i}{{0%,{(t1 - .01) / LOOP * 100:.3f}%{{opacity:0;transform:none}}{t1 / LOOP * 100:.3f}%,{(7 * T + .7) / LOOP * 100:.2f}%{{opacity:1;transform:none}}{(7 * T + 1.4) / LOOP * 100:.2f}%,to{{opacity:0;transform:translateY(-14px)}}}}")
            out.append(f'<g {A(f"p{i}", "opacity:%d" % (i < 4))}><g transform="translate({gx} {gy})">{tile("clean")}</g></g>')
    out.append(f'<path d="M216 351H372L364 {FLOOR}H224Z" fill="{STEEL}"/><path d="M218 352H370" stroke="{ICE}" stroke-width="3" stroke-linecap="round"/>')
    out.append(f'<path d="M142 318H210L204 {FLOOR}H148Z" fill="{LINE}"/><path d="M138 316H214" stroke="{RED}" stroke-width="4" stroke-linecap="round"/><path d="M168 337L184 353M184 337L168 353" stroke="{RED}" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<ellipse cx="80" cy="{FLOOR}" rx="78" ry="9" fill="{BG}" opacity=".7"/><path d="M28 {FLOOR}Q28 346 52 346H108Q132 346 132 {FLOOR}Z" fill="{LINE}"/><path d="M52 346L55 {SY}H105L108 346Z" fill="url(#post)"/><path d="M52 338H108" stroke="{ICE}" stroke-width="5"/><path d="M55 262H105" stroke="#0d1b2b" stroke-width="10"/>')
    # held blocks travel with the wrist
    held = []
    for i in range(7):
        a, b = i * T + .45, i * T + 1.82; css.append(blink(f"h{i}", [(a, b)]))
        css.append(f"@keyframes r{i}{{0%,{(a + .15) / LOOP * 100:.2f}%{{transform:rotate({TILT[i]}deg)}}{(a + .75) / LOOP * 100:.2f}%,to{{transform:none}}}}")
        body = f'<g {A(f"r{i}")}>{raw(i)}' + ("" if i == BAD else f'<g {A(f"c{i}", "opacity:%d" % (i == 4))}>{tile("clean")}</g>') + "</g>"
        if i != BAD: css.append(f"@keyframes c{i}{{0%,{(a + .5) / LOOP * 100:.2f}%{{opacity:0}}{(a + 1) / LOOP * 100:.2f}%,to{{opacity:1}}}}")
        held.append(f'<g {A(f"h{i}", "opacity:%d" % (i == 4))}>{body}</g>')
    grips = sorted((i * T + d, v) for i in range(7) for d, v in ((.33, 9), (.47, 0), (1.8, 0), (1.92, 9))); g = [(0, 9)] + grips + [(LOOP, 9)]
    for s, nm in ((-1, "gl"), (1, "gr")): css.append(frames(nm, [(t, f"transform:translateX({s * v}px)") for t, v in g]))
    finger = lambda s, nm: f'<g {A(nm)}><path d="M{s * 10} 23H{s * 27}Q{s * 32} 23 {s * 32} 29V58L{s * 25} 64V33H{s * 10}Z" fill="#cfdeea"/><path d="M{s * 28.5} 48V59" stroke="{BLUE}" stroke-width="4" stroke-linecap="round"/></g>'
    joint = lambda r: f'<circle r="{r}" fill="#0d1b2b"/><circle r="{r * .74:.0f}" fill="url(#tube)"/><circle r="{r * .46:.0f}" fill="none" stroke="{BLUE}" stroke-width="4"/>'
    wristg = f'<g transform="translate({L2} 0)"><g {A("wr", f"transform:rotate({pose[2]:.1f}deg)")}><g transform="translate(0 {GRIP})">{"".join(held)}</g><path d="M-10 0H10V22H-10Z" fill="#0d1b2b"/>{finger(-1, "gl")}{finger(1, "gr")}<rect x="-20" y="17" width="40" height="13" rx="5" fill="#cfdeea"/>{joint(17)}</g></g>'
    fore = f'<rect y="-16" width="{L2}" height="32" rx="16" fill="url(#tube)"/><path d="M42-16H56V16H42ZM{L2 - 44}-16H{L2 - 36}V16H{L2 - 44}Z" fill="#0d1b2b"/><path d="M70-6H{L2 - 60}" stroke="{BLUE}" stroke-width="4" stroke-linecap="round"/>'
    upper = f'<rect y="-22" width="{L1}" height="44" rx="22" fill="url(#tube)"/><path d="M48-22H64V22H48Z" fill="#0d1b2b"/><path d="M80-8H{L1 - 50}" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>'
    out.append(f'<g transform="translate({SX} {SY})"><g {A("sh", f"transform:rotate({pose[0]:.1f}deg)")}>{upper}<g transform="translate({L1} 0)"><g {A("el", f"transform:rotate({pose[1]:.1f}deg)")}>{fore}{wristg}</g>{joint(27)}</g></g>{joint(36)}</g>')
    return "".join(out), "".join(css)

SPIN = "@keyframes halo{to{transform:rotate(360deg)}}"

def hero():
    name, line, where = ["Hoang", "Luan Le"], ["I turn messy data into", "data you can trust."], "Data Science, University of Calgary"
    a = "A robot arm picks messy data blocks off a belt, straightens them and stacks them. A broken one goes in the reject bin."
    s, css = scene(660)
    d = wall(1280, 440, 404, 830, 168, 190, 640) + f'<g transform="translate(560 32)">{s}</g>' + lines(60, 128, name, 90, 100, k="b") + lines(62, 292, line, 32, 41, fill=DIM) + text(62, 386, where, 22, fill=ICE, k="s")
    (OUT / "hero.svg").write_text(svg(1280, 440, a, d, css + SPIN))
    s, css = scene(620)
    d = wall(640, 830, 794, 330, 150, 578) + f'<g transform="translate(20 356) scale(1.177)">{s}</g>' + lines(40, 104, name, 92, 102, k="b") + lines(40, 262, line, 36, 45, fill=DIM) + text(40, 352, where, 26, fill=ICE, k="s")
    (OUT / "hero-phone.svg").write_text(svg(640, 830, a, d, css + SPIN))

# ---------------------------------------------------------------- project cards
CARD = SPIN + "@keyframes walk{0%{offset-distance:0%}85%,to{offset-distance:100%}}@keyframes trace{0%{stroke-dashoffset:100}85%,to{stroke-dashoffset:0}}@keyframes blinky{0%,92%,to{opacity:1}96%{opacity:0}}@keyframes spin{to{transform:rotate(360deg)}}@keyframes bob{50%{transform:translateY(-7px)}}@keyframes prop{50%{transform:scaleX(.25)}}@keyframes sweep{0%,to{transform:rotate(-13deg)}50%{transform:rotate(15deg)}}@keyframes light{0%,88%{fill:#5fdcff}94%,to{fill:#27405a}}@keyframes scan{0%,to{transform:translateY(0)}50%{transform:translateY(132px)}}@keyframes nudge{50%{transform:rotate(1.6deg)}}"

def turbine(x, y, floor, s=1.0, sec=9):
    blade = "M-5 0C-13-30-6-104 0-134C6-104 9-34 5 0Z"
    return (f'<path d="M{x - 6} {y}L{x - 13} {floor}H{x + 13}L{x + 6} {y}Z" fill="url(#post)"/><g transform="translate({x} {y}) scale({s})"><g style="animation:spin {sec}s linear infinite">'
            + "".join(f'<path d="{blade}" fill="{WHITE}" transform="rotate({r})"/>' for r in (20, 140, 260)) + f'</g><circle r="15" fill="#0d1b2b"/><circle r="8" fill="{ICE}"/></g>')

def drone(x, y, reach):
    prop = lambda dx: f'<g transform="translate({dx} -17)"><path d="M0 0V9" stroke="{LIGHT}" stroke-width="4"/><ellipse rx="25" ry="3.5" fill="{DIM}" style="animation:prop .22s linear infinite"/></g>'
    return (f'<g transform="translate({x} {y})"><g style="animation:bob 3.4s ease-in-out infinite"><g style="animation:sweep 6s ease-in-out infinite"><path d="M22 4L{reach}-46V54Z" fill="url(#beam)"/><path d="M22 4L{reach}-46M22 4L{reach} 54" stroke="{ICE}" stroke-width="2" opacity=".8"/></g>'
            f'<path d="M-46-8H46" stroke="{STEEL}" stroke-width="8" stroke-linecap="round"/>{prop(-46)}{prop(46)}<rect x="-28" y="-15" width="56" height="31" rx="15" fill="url(#tube)"/><circle cx="17" cy="4" r="10" fill="{BG}"/><circle cx="17" cy="4" r="4.5" fill="{ICE}"/><path d="M-18 16L-26 28M10 16L18 28" stroke="{LIGHT}" stroke-width="4" stroke-linecap="round"/></g></g>')

def wind():
    head, rows = "Wind Turbine Data Pipeline", ["1.2 million real sensor rows, 10 checks on", "every build, and an honest test of whether", "models can warn before a fault."]
    alt = "An inspection drone scans a turning wind turbine."
    d = wall(1280, 340, 308, 1000, clear=760) + turbine(1090, 146, 308, .98) + drone(842, 128, 224) + text(56, 108, head, 46, k="b") + lines(56, 156, rows, 26, 37, fill=DIM)
    d += "".join(f'<rect x="{56 + 30 * i}" y="258" width="20" height="14" rx="3" fill="{ICE}" style="animation:light 6s linear {i * .32 - 6:.2f}s infinite"/>' for i in range(10))
    (OUT / "wind.svg").write_text(svg(1280, 340, alt, d, CARD))
    d = wall(640, 640, 600, 400) + turbine(470, 440, 600, .98) + drone(170, 420, 232) + text(40, 88, head, 42, k="b") + lines(40, 138, ["1.2 million real sensor rows, 10 checks", "on every build, and an honest test of", "whether models can warn before a fault."], 29, 41, fill=DIM)
    (OUT / "wind-phone.svg").write_text(svg(640, 640, alt, d, CARD))

F1 = [("Random forest", .6051), ("Neural network", .568), ("Nearest neighbours", .565), ("Decision tree", .541), ("Logistic regression", .462)]
def bottle(x, top):
    body = "M-12 0H12V52C12 74 34 74 34 104V206Q34 214 26 214H-26Q-34 214-34 206V104C-34 74-12 74-12 52Z"
    return (f'<g transform="translate({x} {top})"><path d="M-9-60H9V-26H-9Z" fill="{STEEL}"/><g style="animation:nudge 5s ease-in-out infinite"><path d="{body}" fill="#7a2b44"/><path d="M-22 108V204" stroke="#c0607f" stroke-width="5" stroke-linecap="round" opacity=".6"/><rect x="-34" y="122" width="68" height="52" fill="{WHITE}"/><path d="M-20 138H20M-20 150H8" stroke="{LIGHT}" stroke-width="5" stroke-linecap="round"/><rect x="-13" y="0" width="26" height="22" rx="3" fill="{ICE}"/></g>'
            f'<path d="M-34-28H34V-16H-34Z" fill="{LIGHT}"/><path d="M-34-18H-24V22L-15 30V38L-34 24ZM34-18H24V22L15 30V38L34 24Z" fill="{DIM}"/><path d="M-56 74H56" stroke="{ICE}" stroke-width="4" stroke-linecap="round" style="animation:scan 5s ease-in-out infinite"/></g>')

def wine():
    head = "Red Wine Quality"; alt = "A gripper holds a wine bottle for scanning, beside a bar chart of five models. Random forest scores best."
    def chart(x, y, w, size, lead):
        out = ""
        for i, (n, v) in enumerate(F1):
            c = ICE if i == 0 else LIGHT; yy = y + i * lead; lw = width("Logistic regression", size) + 22
            out += text(x, yy, n, size, fill=WHITE if i == 0 else DIM) + f'<rect x="{x + lw:.0f}" y="{yy - size * .72:.0f}" width="{w * v:.0f}" height="{size * .78:.0f}" rx="4" fill="{c}"/>' + text(x + lw + w * v + 12, yy, f"{v:.2f}", size, fill=WHITE if i == 0 else DIM, k="s")
        return out
    d = plain(1280, 340, 700) + bottle(690, 66) + chart(810, 104, 290, 22, 44) + text(810, 56, "F1 score, higher is better", 19, fill=LIGHT) + text(56, 108, head, 46, k="b") + lines(56, 156, ["Five models predict a wine’s quality score", "from lab measurements. Random forest", "did best."], 26, 37, fill=DIM)
    (OUT / "wine.svg").write_text(svg(1280, 340, alt, d, CARD))
    d = plain(640, 640, 200) + bottle(96, 340) + text(176, 318, "F1 score, higher is better", 22, fill=LIGHT) + chart(176, 372, 232, 24, 46) + text(40, 88, head, 46, k="b") + lines(40, 138, ["Five models predict a wine’s quality", "score from lab measurements.", "Random forest did best."], 31, 42, fill=DIM)
    (OUT / "wine-phone.svg").write_text(svg(640, 640, alt, d, CARD))

# ---------------------------------------------------------------- tools and contact
TOOLS = ["Python", "SQL", "DuckDB", "pandas", "NumPy", "scikit-learn", "Jupyter", "Git"]
def rack():
    def dock(names, x0, y, w, gap, size):
        cw = (w - gap * (len(names) - 1)) / len(names); out = f'<path d="M{x0} {y}H{x0 + w}" stroke="{STEEL}" stroke-width="12" stroke-linecap="round"/><path d="M{x0} {y}H{x0 + w}" stroke="{ICE}" stroke-width="3" stroke-linecap="round"/>'
        for i, n in enumerate(names):
            x = x0 + i * (cw + gap); m = x + cw / 2
            out += (f'<path d="M{m - 16} {y + 4}H{m + 16}V{y + 24}H{m - 16}Z" fill="#cfdeea"/><path d="M{x + 12:.0f} {y + 22}H{x + cw:.0f}V{y + 74}L{x + cw - 12:.0f} {y + 86}H{x:.0f}V{y + 34}Z" fill="#16304a"/><path d="M{m - 10} {y + 13}H{m + 10}" stroke="{BLUE}" stroke-width="4" stroke-linecap="round"/>'
                    + text(m, y + 54 + size * .34, n, size, k="s", anchor="middle"))
        return out
    alt = "Tools docked on a rail: " + ", ".join(TOOLS)
    (OUT / "tools.svg").write_text(svg(1280, 180, alt, f'<rect width="1280" height="180" fill="#0c1828"/>' + dock(TOOLS, 50, 46, 1180, 12, 21)))
    (OUT / "tools-phone.svg").write_text(svg(640, 300, alt, f'<rect width="640" height="300" fill="#0c1828"/>' + dock(TOOLS[:4], 34, 40, 572, 10, 26) + dock(TOOLS[4:], 34, 164, 572, 10, 21)))

def ridge(w, base, peaks):
    """Mountains as faces of light and shade."""
    out, back = "", "M0 %d" % base
    for x, y, half, tone in peaks:
        k = half * .16; mid = y + (base - y) * .5
        out += f'<path d="M{x - half} {base}L{x} {y}L{x + half} {base}Z" fill="{tone[0]}"/><path d="M{x} {y}L{x + half} {base}H{x + k:.0f}L{x - k:.0f} {mid:.0f}Z" fill="{tone[1]}"/>'
        s = (base - y) * .2; out += f'<path d="M{x} {y}L{x + half * .2:.0f} {y + s:.0f}L{x + half * .05:.0f} {y + s * .72:.0f}L{x - half * .07:.0f} {y + s * 1.15:.0f}L{x - half * .2:.0f} {y + s:.0f}Z" fill="{WHITE}"/>'
    return out

def velo():
    head, alt = "Data Analyst Intern at Velo", "A small scout robot follows a glowing route past the Canadian Rockies."
    far, near = ("#1c4463", "#153651"), ("#2a6388", "#1d4a69")
    def trip(path, pins, k=1.0):
        pin = "".join(f'<g transform="translate({x} {y}) scale({k})"><path d="M0 0C-15-20-17-26-17-34A17 17 0 0 1 17-34C17-26 15-20 0 0Z" fill="{ICE}"/><circle cy="-34" r="7" fill="{BG}"/></g>' for x, y in pins)
        bot = (f'<g style="offset-path:path(\'{path}\');offset-rotate:0deg;animation:walk 12s ease-in-out infinite"><g style="animation:bob 2.2s ease-in-out infinite"><g transform="translate(0 -34) scale({k})"><path d="M-18 22L-30 40H30L18 22Z" fill="url(#beam)"/><rect x="-30" y="-18" width="60" height="42" rx="21" fill="url(#tube)"/><rect x="-20" y="-9" width="40" height="22" rx="11" fill="#0d1b2b"/>'
               f'<g fill="{ICE}" style="animation:blinky 4s infinite"><circle cx="-8" cy="2" r="4.5"/><circle cx="8" cy="2" r="4.5"/></g><path d="M0-18V-30" stroke="#cfdeea" stroke-width="4"/><circle cy="-32" r="5" fill="{ICE}"/></g></g></g>')
        return f'<path d="{path}" fill="none" stroke="#27506e" stroke-width="7" stroke-linecap="round"/><path d="{path}" pathLength="100" fill="none" stroke="{ICE}" stroke-width="5" stroke-linecap="round" stroke-dasharray="100" style="animation:trace 12s ease-in-out infinite"/>{pin}{bot}'
    d = wall(1280, 340, 330, 980, clear=690) + ridge(1280, 258, [(760, 128, 130, far), (1210, 92, 170, far), (900, 70, 160, near), (1060, 112, 130, near)])
    d += trip("M700 306C780 270 850 312 930 288S1080 262 1200 292", [(700, 306), (930, 288), (1200, 292)])
    d += text(56, 108, head, 46, k="b") + lines(56, 160, ["Working with the data behind a booking", "platform for local-led tours in Alberta", "and the Canadian Rockies."], 26, 37, fill=DIM)
    (OUT / "velo.svg").write_text(svg(1280, 340, alt, d, CARD))
    d = wall(640, 640, 610, 330) + ridge(640, 514, [(90, 372, 150, far), (590, 340, 170, far), (240, 300, 170, near), (430, 350, 150, near)])
    d += trip("M60 578C150 540 230 590 320 562S480 530 580 566", [(60, 578), (320, 562), (580, 566)], 1.15)
    d += text(40, 88, head, 42, k="b") + lines(40, 142, ["Working with the data behind a", "booking platform for local-led tours in", "Alberta and the Canadian Rockies."], 31, 42, fill=DIM)
    (OUT / "velo-phone.svg").write_text(svg(640, 640, alt, d, CARD))

MATCH = ("@keyframes shot{0%,30%{offset-distance:0%;opacity:1;animation-timing-function:cubic-bezier(.2,.6,.5,1)}46%{offset-distance:78%;animation-timing-function:ease-in}56%{offset-distance:100%;opacity:1}86%{offset-distance:100%;opacity:1}90%,96%{offset-distance:100%;opacity:0}97%{offset-distance:0%;opacity:0}to{offset-distance:0%;opacity:1}}"
         "@keyframes kick{0%,18%{transform:rotate(0)}26%{transform:rotate(42deg)}31%{transform:rotate(-48deg)}42%,to{transform:rotate(0)}}@keyframes roll{to{transform:rotate(1080deg)}}@keyframes net{0%,44%{transform:none}48%{transform:translateX(12px)}56%,to{transform:none}}"
         "@keyframes cheer{0%,48%{transform:none}54%{transform:translateY(-26px)}60%{transform:none}66%{transform:translateY(-18px)}72%,to{transform:none}}@keyframes arms{0%,46%{transform:rotate(0)}53%,72%{transform:rotate(-125deg)}80%,to{transform:rotate(0)}}@keyframes armr{0%,46%{transform:rotate(0)}53%,72%{transform:rotate(125deg)}80%,to{transform:rotate(0)}}@keyframes flash{0%,47%{opacity:.75}52%,70%{opacity:1}80%,to{opacity:.75}}@keyframes blinky{0%,92%,to{opacity:1}96%{opacity:0}}")

def soccer():
    """A robot in red scores under the floodlights. Club colours only: no crest, no sponsor."""
    SHIRT, SEAT, DARK, LOOPS = "#da2036", "#8d1526", "#14060b", "7s linear infinite"
    alt = "A robot in a red shirt shoots a soccer ball into the goal and celebrates."
    def ground(w, h, line, clear=0):
        seats = "".join(f'<rect x="{x + (r % 2) * 11}" y="{line - 92 + r * 21}" width="13" height="10" rx="4" fill="{SHIRT if (x // 22 * 7 + r * 5) % 9 else "#f3e9eb"}" opacity="{.32 + r * .11:.2f}"/>' for r in range(4) for x in range(-10, w, 22))
        mow = "".join(f'<path d="M{w * .62 + (x - w * .62) * .55:.0f} {line}H{w * .62 + (x + 130 - w * .62) * .55:.0f}L{x + 130} {h}H{x}Z" fill="#241018"/>' for x in range(-900, w + 900, 260))
        out = (f'<rect width="{w}" height="{h}" fill="{DARK}"/><ellipse cx="{w * .7:.0f}" cy="{line - 40}" rx="{w * .5:.0f}" ry="{h * .62:.0f}" fill="url(#redhaze)"/><rect y="{line - 104}" width="{w}" height="104" fill="#3a0c16"/>{seats}'
               f'<rect y="{line - 8}" width="{w}" height="8" fill="{SHIRT}"/><rect y="{line}" width="{w}" height="{h - line}" fill="#1b0c12"/>{mow}<path d="M0 {line + (h - line) * .62:.0f}H{w}" stroke="#fff" stroke-width="4" opacity=".75"/>')
        return out + (f'<path d="M0 0H{clear}V{h}H0Z" fill="url(#redcalm)"/>' if clear else "")
    def light(x, y, s=1):
        lamps = "".join(f'<circle cx="{-24 + 16 * c}" cy="{-8 + 16 * r}" r="6"/>' for r in range(2) for c in range(4))
        return f'<g transform="translate({x} {y}) scale({s})"><ellipse rx="150" ry="110" fill="url(#lamp)" style="animation:flash {LOOPS}"/><rect x="-36" y="-19" width="72" height="38" rx="7" fill="#34151d"/><g fill="#fff">{lamps}</g></g>'
    def goal(x, y, w, h):
        net = "".join(f"M{x + w * k / 7:.0f} {y}L{x + 26 + w * k / 7:.0f} {y + h}" for k in range(1, 7)) + "".join(f"M{x} {y + h * k / 6:.0f}H{x + w + 18}" for k in range(1, 6))
        return f'<g style="animation:net {LOOPS}"><path d="{net}M{x + w} {y}L{x + w + 34} {y + h}" stroke="#fff" stroke-width="1.8" opacity=".5" fill="none"/></g><path d="M{x} {y + h}V{y}H{x + w}V{y + h}" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>'
    def player(x, y, s=1):
        """x, y is the ground under the standing foot."""
        limb = lambda x1, y1, x2, y2, c, w: f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
        leg = lambda: limb(0, 0, 0, 34, "#cfdeea", 12) + limb(0, 20, 0, 36, "#1c1014", 13) + '<path d="M-8 38H12Q20 38 20 47H-8Z" fill="#fff"/>'
        return (f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="4" cy="1" rx="46" ry="6" fill="#0b0306" opacity=".6"/><g style="animation:cheer {LOOPS}"><g transform="translate(-10 -47)">{leg()}</g><g transform="translate(12 -47)"><g style="animation:kick {LOOPS}">{leg()}</g></g>'
                f'<g transform="translate(-25 -96)"><g style="animation:armr {LOOPS}">{limb(0, 0, -10, 28, "#cfdeea", 11)}{limb(0, 0, -4, 11, SHIRT, 14)}</g></g><g transform="translate(27 -96)"><g style="animation:arms {LOOPS}">{limb(0, 0, 10, 28, "#cfdeea", 11)}{limb(0, 0, 4, 11, SHIRT, 14)}</g></g>'
                f'<path d="M-28-104Q-28-108-22-108H24Q30-108 30-104L27-60H-25Z" fill="{SHIRT}"/><path d="M-10-108L1-96L12-108Z" fill="#fff"/><path d="M-26-64H28L30-42H5L1-52L-3-42H-28Z" fill="#fff"/>'
                f'<rect x="-31" y="-156" width="64" height="44" rx="22" fill="url(#tube)" /><rect x="-20" y="-146" width="42" height="23" rx="11" fill="#14060b"/><g fill="#ff6475" style="animation:blinky 4s infinite"><circle cx="-7" cy="-134.500" r="4.6"/><circle cx="9" cy="-134.500" r="4.6"/></g><path d="M1-156V-167" stroke="#cfdeea" stroke-width="4"/><circle cx="1" cy="-169" r="5" fill="{SHIRT}"/></g></g>')
    def ball(path, r):
        pent = "".join(f'<path d="M0 {-r * .98:.1f}L{r * .3:.1f} {-r * .72:.1f}H{-r * .3:.1f}Z" transform="rotate({a})"/>' for a in range(0, 360, 72))
        five = " ".join(f"{r * .42 * math.sin(math.radians(a)):.1f},{-r * .42 * math.cos(math.radians(a)):.1f}" for a in range(0, 360, 72))
        start = path[1:].split("C")[0].split()
        return f'<g transform="translate({start[0]} {start[1]})"><g style="offset-path:path(\'M0 0{path[path.index("C"):]}\');offset-rotate:0deg;animation:shot {LOOPS}"><g style="animation:roll 7s linear infinite"><circle r="{r}" fill="#fff"/><polygon points="{five}" fill="#14060b"/><g fill="#14060b">{pent}</g></g></g></g>'
    def shift(path):
        n = path.replace("M", "").replace("C", " ").replace("L", " ").split(); x0, y0 = float(n[0]), float(n[1])
        v = [f"{float(a) - (y0 if i % 2 else x0):.0f}" for i, a in enumerate(n)]
        return f"M{n[0]} {n[1]}C{' '.join(v[2:8])}L{' '.join(v[8:10])}"
    red = ('<radialGradient id="redhaze"><stop stop-color="#e02a40" stop-opacity=".5"/><stop offset="1" stop-color="#e02a40" stop-opacity="0"/></radialGradient><radialGradient id="lamp"><stop stop-color="#fff" stop-opacity=".55"/><stop offset=".35" stop-color="#ffd9de" stop-opacity=".18"/><stop offset="1" stop-color="#ffd9de" stop-opacity="0"/></radialGradient>'
           f'<linearGradient id="redcalm"><stop offset=".7" stop-color="{DARK}"/><stop offset="1" stop-color="{DARK}" stop-opacity="0"/></linearGradient>')
    say = "#e9ccd1"
    d = f"<defs>{red}</defs>" + ground(1280, 340, 236, 740) + light(700, 52, .9) + light(960, 44, .9) + goal(1050, 128, 170, 158) + player(800, 300) + ball(shift("M836 288C900 150 1000 110 1130 160L1140 274"), 14)
    d += text(56, 108, "Soccer and Manchester United", 40, k="b") + lines(56, 160, ["I enjoy playing soccer, and I’m a", "big Manchester United fan."], 26, 37, fill=say)
    (OUT / "soccer.svg").write_text(svg(1280, 340, alt, d, MATCH))
    d = f"<defs>{red}</defs>" + ground(640, 640, 470) + f'<rect width="640" height="300" fill="{DARK}" opacity=".55"/>' + light(130, 300, .9) + light(420, 290, .9) + goal(420, 330, 170, 214) + player(150, 572, 1.25) + ball(shift("M196 558C260 380 370 340 500 372L512 528"), 17)
    d += lines(40, 88, ["Soccer and", "Manchester United"], 46, 54, k="b") + lines(40, 194, ["I enjoy playing soccer, and I’m a", "big Manchester United fan."], 31, 42, fill=say)
    (OUT / "soccer-phone.svg").write_text(svg(640, 640, alt, d, MATCH))

def button(name, label, fill, ink):
    w = round(width(label, 27, "s") + 72)
    (OUT / f"{name}.svg").write_text(svg(w, 68, label, f'<rect width="{w}" height="68" fill="{fill}"/>' + text(w / 2, 43, label, 27, ink, "s", "middle"), r=12))

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero(); velo(); soccer(); wind(); wine(); rack(); button("linkedin", "LinkedIn", ICE, BG); button("email", "Email me", "#16304a", WHITE)
