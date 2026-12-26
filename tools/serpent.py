"""Draws the fire serpent that eats my GitHub contributions, then swallows the sun.

Usage:  python tools/serpent.py USERNAME OUTPUT_FOLDER
Reads the public contribution calendar and writes serpent.svg (animated)
and serpent-still.svg (for visitors who ask for reduced motion).
"""
import math
import random
import re
import sys
import urllib.request
from pathlib import Path

from build import BODY, DISPLAY, PAPER

W, H = 1280, 380
LEFT, TOP, DX, DY, CELL = 48, 92, 17.6, 25, 12
SUN_X, SUN_Y, SUN_R, RING = 1132, 184, 62, 94
SCALES, STEP = 66, 2 * math.pi * RING / 69
SPEED = 235  # pixels per second
EMBERS = ["", "#7d2f1c", "#cf5a26", "#ff9d45", "#ffe3a8"]


def read_calendar(user):
    """Returns the contributed days as (column, row, level) and the yearly total."""
    request = urllib.request.Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": "profile-serpent"})
    page = urllib.request.urlopen(request, timeout=30).read().decode("utf-8")
    days = []
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", page):
        row, col = map(int, re.search(r"day-component-(\d+)-(\d+)", tag).groups())
        days.append((col, row, int(re.search(r'data-level="(\d)"', tag).group(1))))
    total = re.search(r"<h2[^>]*>\s*([\d,]+)\s+contributions?\s+in the last year", page)
    if len(days) < 350 or not total:
        raise SystemExit("GitHub changed its calendar page: the old image is kept.")
    return days, total.group(1)


def center(col, row):
    return LEFT + col * DX + CELL / 2, TOP + row * DY + CELL / 2


def route():
    """Way points: wide waves across the calendar, then the circle around the sun."""
    points = [(-70, 190), (-12, 215)]
    points += [(LEFT + 10 + i * 62, 236 if i % 2 else 100) for i in range(15)]
    points.append((SUN_X - 78, SUN_Y + RING + 6))
    ring_start = len(points)
    for i in range(int(2.75 * 24) + 1):
        a = math.pi / 2 - i * 2 * math.pi / 24
        points.append((SUN_X + RING * math.cos(a), SUN_Y + RING * math.sin(a)))
    return points, ring_start


def smooth(points):
    """Turns the way points into Bezier curves; also returns the distance to each point."""
    d, dense, marks = f"M{points[0][0]:.1f} {points[0][1]:.1f}", [(0.0, *points[0])], [0.0]
    for i in range(len(points) - 1):
        p0, p1, p2, p3 = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        gap = math.dist(p1, p2)

        def handle(a, b, sign, origin):
            span = math.dist(a, b) or 1
            return tuple(origin[k] + sign * (b[k] - a[k]) / span * gap * .36 for k in (0, 1))
        c1, c2 = handle(p0, p2, 1, p1), handle(p1, p3, -1, p2)
        d += "C" + " ".join(f"{v:.1f}" for v in (*c1, *c2, *p2))
        for s in range(1, 25):
            t, u = s / 24, 1 - s / 24
            x, y = (u**3 * p1[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t**3 * p2[k] for k in (0, 1))
            dense.append((dense[-1][0] + math.dist(dense[-1][1:], (x, y)), x, y))
        marks.append(dense[-1][0])
    return d, dense, marks


def mix(a, b, t):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))


def scale_shape(i):
    t = i / (SCALES - 1)
    half = 14.5 * min(1, .72 + t * 2.2) * (1 - t) ** .62 + 1.4
    colour = mix("#ffe7b0", "#ff8a35", t / .4) if t < .4 else mix("#ff8a35", "#8e2219", (t - .4) / .6)
    shape = (f'<path d="M7 {-half * .8:.1f}Q-3 {-half * 1.15:.1f} -12 0Q-3 {half * 1.15:.1f} 7 {half * .8:.1f}Z" fill="{colour}" stroke="#4a120c" stroke-width="1.3"/>')
    if i % 2 == 0:
        shape += f'<path d="M4 0L-3 {-half * .36:.1f}L-9 0L-3 {half * .36:.1f}Z" fill="#fff3d2" opacity="{.9 - .6 * t:.2f}"/>'
    return shape


HEAD = ('<circle r="46" fill="url(#fire)"/><g transform="scale(1.25)">'
        '<path class="tongue" d="M24 0H35M35 0L41 -4M35 0L41 4" stroke="#ff4a3a" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<path d="M-2 -12C-11 -21 -22 -23 -33 -18C-23 -17 -17 -12 -12 -6ZM-2 12C-11 21 -22 23 -33 18C-23 17 -17 12 -12 6Z" fill="#fff3d2" stroke="#4a120c" stroke-width="1"/>'
        '<path d="M27 0C25 -6 17 -8 9 -13C1 -17 -9 -13 -14 -7V7C-9 13 1 17 9 13C17 8 25 6 27 0Z" fill="#ffd384" stroke="#4a120c" stroke-width="1.3"/>'
        '<path d="M20 0L4 -5L-12 0L4 5Z" fill="#fff6df"/><path d="M5 -10L14 -6L8 -5ZM5 10L14 6L8 5Z" fill="#5c0d08"/></g>')


def draw(days, total, still):
    food = [d for d in days if d[2]]
    points, ring_start = route()
    d, dense, marks = smooth(points)
    length = marks[-1]
    seconds = length / SPEED
    closed = (marks[ring_start] + 2 * math.pi * RING) / length  # the head reaches the tail
    arrive = marks[ring_start] / length
    gone, back = .955, .985
    hunt = [p for p in dense if p[0] < marks[ring_start]]

    def anim(name, frames):
        """One looping animation; frames = [(moment from 0 to 1, value), ...]."""
        if still:
            return ""
        return (f'<animate attributeName="{name}" dur="{seconds:.2f}s" repeatCount="indefinite" '
                f'keyTimes="{";".join(f"{t:.4f}".rstrip("0").rstrip(".") for t, _ in frames)}" values="{";".join(str(v) for _, v in frames)}"/>')

    def follow(delay, inner):
        if still:
            want = marks[ring_start] + 2 * math.pi * RING * 1.12 - delay
            k = next(k for k, p in enumerate(dense) if p[0] >= want)
            (_, x0, y0), (_, x, y) = dense[k - 1], dense[k]
            return f'<g transform="translate({x:.1f} {y:.1f}) rotate({math.degrees(math.atan2(y - y0, x - x0)):.0f})">{inner}</g>'
        s = delay / length
        keys = f'0;{s:.5f};1" keyPoints="0;0;{1 - s:.5f}' if s else '0;1" keyPoints="0;1'
        return (f'<g>{inner}<animateMotion dur="{seconds:.2f}s" repeatCount="indefinite" calcMode="linear" rotate="auto" '
                f'keyTimes="{keys}"><mpath href="#way"/></animateMotion></g>')

    rnd = random.Random(11)
    spots = [(rnd.uniform(0, W), rnd.uniform(0, H)) for _ in range(110)]
    stars = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.5, 1.4):.1f}" opacity="{rnd.uniform(.15, .6):.2f}"/>'
                    for x, y in spots if not (x < 540 and y > 285))  # keep the text clear
    empty = "".join(f"M{LEFT + c * DX:.1f} {TOP + r * DY}h{CELL}v{CELL}h-{CELL}z" for c, r, _ in days)
    cells = sparks = ""
    reach = (gone - closed) * .8  # the shock wave brings every contribution back to life
    for c, r, level in food:
        x, y = center(c, r)
        far, hx, hy = min(hunt, key=lambda p: math.dist(p[1:], (x, y)))
        t = far / length  # the head is at its closest: the contribution is swallowed
        pull = t - .38 / seconds
        reborn = closed + .004 + reach * math.dist((x, y), (SUN_X, SUN_Y)) / 1150
        cells += (f'<rect x="{x - CELL / 2:.1f}" y="{y - CELL / 2:.1f}" width="{CELL}" height="{CELL}" rx="3" fill="{EMBERS[level]}">'
                  + anim("opacity", [(0, 1), (t, 1), (t + .001, 0), (reborn, 0), (reborn + .008, 1), (1, 1)])
                  + anim("x", [(0, round(x - CELL / 2, 1)), (pull, round(x - CELL / 2, 1)), (t, round(hx - CELL / 2, 1)), (t + .002, round(x - CELL / 2, 1)), (1, round(x - CELL / 2, 1))])
                  + anim("y", [(0, round(y - CELL / 2, 1)), (pull, round(y - CELL / 2, 1)), (t, round(hy - CELL / 2, 1)), (t + .002, round(y - CELL / 2, 1)), (1, round(y - CELL / 2, 1))]) + "</rect>")
        if not still:
            sparks += (f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="0">' + anim("r", [(0, 0), (t, 5), (t + .028, 17 + 5 * level), (1, 0)])
                       + anim("opacity", [(0, 0), (t - .0005, 0), (t, 1), (t + .028, 0), (1, 0)]) + "</circle>")
    rays = ""
    for i in range(110):
        a = 2 * math.pi * (i + rnd.random()) / 110
        tip, w = SUN_R + 24 + 120 * rnd.random() ** 2, .03 * (.5 + rnd.random())
        rays += "M" + "L".join(f"{SUN_X + math.cos(b) * q:.1f} {SUN_Y + math.sin(b) * q:.1f}" for b, q in ((a - w, SUN_R - 2), (a, tip), (a + w, SUN_R - 2))) + "Z"

    dark = [(0, 0), (closed - .004, 0), (closed + .01, 1), (gone, 1), (back, 0), (1, 0)]
    moon_x = [(0, SUN_X + 135), (arrive, SUN_X + 135), (closed, SUN_X), (gone, SUN_X), (back, SUN_X - 135), (1, SUN_X - 135)]
    body = "".join(follow(26 + i * STEP, ('<circle r="34" fill="url(#fire)" opacity=".6"/>' if i % 4 == 0 else "") + scale_shape(i)) for i in reversed(range(SCALES)))
    serpent = body + follow(0, HEAD)
    on, off = ("1", "0") if still else ("0", "1")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>A fire serpent eats my {total} GitHub contributions of the last year, then swallows the sun</title>
<style>.tongue{{animation:q .9s steps(2) infinite}}@keyframes q{{50%{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{.tongue{{animation:none}}}}</style>
<defs><path id="way" d="{d}"/>
<linearGradient id="sky" x2="1" y2="0"><stop stop-color="#08070b"/><stop offset=".6" stop-color="#120a0e"/><stop offset="1" stop-color="#2a120f"/></linearGradient>
<radialGradient id="aura"><stop offset=".12" stop-color="#ffb65c" stop-opacity=".7"/><stop offset=".4" stop-color="#d9502c" stop-opacity=".22"/><stop offset="1" stop-color="#c2432a" stop-opacity="0"/></radialGradient>
<radialGradient id="sun"><stop stop-color="#fffbe9"/><stop offset=".65" stop-color="#ffdf9c"/><stop offset="1" stop-color="#ffa143"/></radialGradient>
<radialGradient id="fire"><stop stop-color="#ff9a45" stop-opacity=".5"/><stop offset="1" stop-color="#ff5a2a" stop-opacity="0"/></radialGradient>
<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.6"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath><clipPath id="disc"><circle cx="{SUN_X}" cy="{SUN_Y}" r="{SUN_R + .6}"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="url(#sky)"/><g fill="{PAPER}">{stars}</g>
<circle cx="{SUN_X}" cy="{SUN_Y}" r="330" fill="url(#aura)"/>
<path d="{empty}" fill="{PAPER}" opacity=".065"/>{cells}
<path d="{rays}" fill="#ffcf8a" filter="url(#soft)" opacity="{on}">{anim("opacity", dark)}</path>
<circle cx="{SUN_X}" cy="{SUN_Y}" r="{SUN_R}" fill="url(#sun)"/>
<g clip-path="url(#disc)"><circle cx="{SUN_X if still else SUN_X + 135}" cy="{SUN_Y}" r="{SUN_R + 1}" fill="#050407">{anim("cx", moon_x)}</circle></g>
<circle cx="{SUN_X}" cy="{SUN_Y}" r="{SUN_R}" fill="none" stroke="#fff1d6" stroke-width="2.5" opacity="{on}">{anim("opacity", dark)}</circle>
{"" if still else f'<circle cx="{SUN_X}" cy="{SUN_Y}" r="0" fill="none" stroke="#ffe3a8" stroke-width="3" opacity="0">' + anim("r", [(0, SUN_R), (closed, SUN_R), (closed + reach, SUN_R + 1150), (1, SUN_R + 1150)]) + anim("opacity", [(0, 0), (closed, 0), (closed + .003, .9), (closed + reach, 0), (1, 0)]) + "</circle>"}
<g fill="none" stroke="#fff3d2" stroke-width="2.5">{sparks}</g>
<g>{serpent}{anim("opacity", [(0, 1), (gone, 1), (back - .005, 0), (1, 0)])}</g>
{DISPLAY.path(total, 46, 338, 46, PAPER, -.02)}{BODY.path("contributions in the last year", 46 + DISPLAY.width(total, 46, -.02) + 14, 337, 28, "#f0d9bd")}
</g></svg>'''
    return svg, seconds


if __name__ == "__main__":
    user, out = sys.argv[1], Path(sys.argv[2])
    calendar, count = read_calendar(user)
    out.mkdir(parents=True, exist_ok=True)
    for name, still in (("serpent.svg", False), ("serpent-still.svg", True)):
        image, loop = draw(calendar, count, still)
        (out / name).write_text(image, encoding="utf-8", newline="\n")
        print(f"{name:20}{len(image) / 1024:7.1f} KB  loop {loop:.1f} s")
