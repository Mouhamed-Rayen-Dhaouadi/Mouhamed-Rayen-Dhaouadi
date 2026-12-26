"""Draws every image of the profile README (banner, project cards, buttons).

Usage:  pip install fonttools  then  python tools/build.py
Text is converted to outlines because GitHub images cannot load web fonts.
"""
import math
import random
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / "fonts"
OUT = ROOT / "assets"


class Face:
    def __init__(self, file):
        self.font = TTFont(FONTS / file)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size, track=0.0):
        s = size / self.upm
        return sum(self.glyphs[self.cmap[ord(c)]].width * s + track * size for c in text)

    def path(self, text, x, y, size, fill, track=0.0, anchor="start", extra=""):
        if anchor != "start":
            w = self.width(text, size, track)
            x -= w if anchor == "end" else w / 2
        s = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
            x += glyph.width * s + track * size
        return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'


DISPLAY = Face("bricolage-grotesque-latin-800-normal.woff")
TITLE = Face("bricolage-grotesque-latin-700-normal.woff")
BODY = Face("instrument-sans-latin-500-normal.woff")

INK = "#08070b"
PAPER = "#fff4e2"
MUTED = "#b9aea6"
GOLD = "#ffb65c"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def save(name, w, h, title, css, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img"><title>{escape(title)}</title><style>{css}{STILL}</style>{body}</svg>')
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
    print(f"{name:24}{len(svg) / 1024:7.1f} KB")


# ---------------------------------------------------------------- banner
def banner():
    rnd = random.Random(7)
    w, h, cx, cy, r, sea = 1280, 520, 930, 205, 112, 408

    def rays(count, low, high, width):
        out = []
        for i in range(count):
            a = 2 * math.pi * (i + rnd.random()) / count
            length = r + low + (high - low) * rnd.random() ** 2.4
            d = width * (0.4 + rnd.random())
            p = [(cx + math.cos(a + s * d / r) * r * .97, cy + math.sin(a + s * d / r) * r * .97) for s in (-1, 1)]
            tip = (cx + math.cos(a) * length, cy + math.sin(a) * length)
            out.append(f"M{p[0][0]:.1f} {p[0][1]:.1f}L{tip[0]:.1f} {tip[1]:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}Z")
        return "".join(out)

    spots = [(rnd.uniform(0, w), rnd.uniform(0, sea - 25)) for _ in range(170)]
    spots = [(x, y) for x, y in spots if not (50 < x < 730 and 110 < y < 365)]  # keep the text clear
    stars = "".join(
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.5, 1.6):.1f}" '
        f'opacity="{rnd.uniform(.2, .8):.2f}"' + (f' class="tw" style="animation-delay:-{rnd.uniform(0, 5):.1f}s"' if i % 4 == 0 else "") + "/>"
        for i, (x, y) in enumerate(spots))
    glints = ""
    for i in range(34):
        t = i / 33
        y = sea + 5 + t ** 1.35 * (h - sea - 10)
        half = (24 + 135 * t) * rnd.uniform(.45, 1)
        x = cx + rnd.uniform(-1, 1) * (8 + 34 * t)
        glints += (f'<rect class="gl" style="animation-delay:-{rnd.uniform(0, 4):.1f}s" x="{x - half:.0f}" y="{y:.1f}" '
                   f'width="{2 * half:.0f}" height="{1.2 + 2 * t:.1f}" rx="1.5" opacity="{.85 - .6 * t:.2f}"/>')
    css = (".a,.b{transform-origin:%dpx %dpx}.a{animation:s 160s linear infinite}.b{animation:s 230s linear infinite reverse}"
           ".halo{animation:p 7s ease-in-out infinite}.tw{animation:t 5s ease-in-out infinite}.gl{transform-box:fill-box;transform-origin:center;animation:g 4s ease-in-out infinite}"
           "@keyframes s{to{transform:rotate(360deg)}}@keyframes p{50%%{opacity:.72}}@keyframes t{50%%{opacity:.08}}"
           "@keyframes g{50%%{transform:scaleX(.55)}}") % (cx, cy)
    body = f'''<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#07060a"/><stop offset=".7" stop-color="#160c10"/><stop offset="1" stop-color="#3a1b14"/></linearGradient>
<linearGradient id="water" x2="0" y2="1"><stop stop-color="#1d0e0f"/><stop offset="1" stop-color="#060508"/></linearGradient>
<radialGradient id="halo"><stop offset=".22" stop-color="#ffd9a0" stop-opacity=".95"/><stop offset=".34" stop-color="#ff9a45" stop-opacity=".5"/><stop offset=".6" stop-color="#c2432a" stop-opacity=".17"/><stop offset="1" stop-color="#c2432a" stop-opacity="0"/></radialGradient>
<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="330"><stop offset=".33" stop-color="#fff2d8"/><stop offset=".55" stop-color="#ffad58" stop-opacity=".55"/><stop offset="1" stop-color="#ff6a3a" stop-opacity="0"/></radialGradient>
<radialGradient id="spark"><stop stop-color="#fff"/><stop offset=".25" stop-color="#fff0d2" stop-opacity=".9"/><stop offset="1" stop-color="#ffb65c" stop-opacity="0"/></radialGradient>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.4"/></filter>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="20"/></clipPath><clipPath id="above"><rect width="{w}" height="{sea}"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#sky)"/><g fill="{PAPER}">{stars}</g>
<g clip-path="url(#above)"><circle class="halo" cx="{cx}" cy="{cy}" r="440" fill="url(#halo)"/>
<g fill="url(#ray)" filter="url(#soft)"><path class="a" d="{rays(120, 18, 215, 3.2)}" opacity=".6"/><path class="b" d="{rays(80, 10, 130, 5)}" opacity=".55"/></g></g>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="#050407" stroke="#fff1d6" stroke-width="2.5"/>
<circle class="halo" cx="{cx + r * .72:.0f}" cy="{cy - r * .69:.0f}" r="46" fill="url(#spark)"/>
<rect y="{sea}" width="{w}" height="{h - sea}" fill="url(#water)"/><rect y="{sea}" width="{w}" height="1.5" fill="{GOLD}" opacity=".4"/>
<g fill="#ffbe72">{glints}</g>
{DISPLAY.path("Mouhamed Rayen", 64, 178, 74, PAPER, -.022)}
{DISPLAY.path("Dhaouadi", 64, 258, 74, PAPER, -.022)}
{BODY.path("Cybersecurity and cloud engineering student", 66, 318, 26, "#f0d9bd")}
{BODY.path("ESPRIT, Tunisia", 66, 353, 26, "#f0d9bd")}
</g>'''
    save("banner.svg", w, h, "Mouhamed Rayen Dhaouadi, cybersecurity and cloud engineering student at ESPRIT, Tunisia", css, body)


# ----------------------------------------------------------------- cards
W, H = 830, 560


def card(name, title, lines, stack, light, css, art):
    text = TITLE.path(title, 44, 366, 54, PAPER, -.015)
    for i, line in enumerate(lines):
        text += BODY.path(line, 45, 416 + i * 39, 29, "#d9cec5")
    text += BODY.path(stack, 45, 516, 26, light)
    body = f'''<defs><radialGradient id="glow" cx=".5" cy=".3" r=".62"><stop stop-color="{light}" stop-opacity=".3"/><stop offset="1" stop-color="{light}" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x2="0" y2="1"><stop offset=".42" stop-color="{INK}" stop-opacity="0"/><stop offset=".56" stop-color="{INK}"/></linearGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="{INK}"/><rect width="{W}" height="{H}" fill="url(#glow)"/>{art}<rect width="{W}" height="{H}" fill="url(#fade)"/>{text}</g>'''
    save(name, W, H, f"{title}: {' '.join(lines)}", css, body)


def threat():
    c, cx, cy, r = "#ff7a66", 415, 330, 270
    dots = ""
    n = 2200
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        a = i * math.pi * (3 - 5 ** .5)
        q = math.sqrt(1 - y * y)
        x, z = math.cos(a) * q, math.sin(a) * q
        if z > 0 and y > -.1:
            land = math.sin(3.1 * x + 1.3) + math.sin(4.3 * y - .6 + 2 * x) + math.sin(5 * z + 2.2 * y)
            if land > -.35:
                dots += f'<circle cx="{cx + x * r:.0f}" cy="{cy - y * r:.0f}" r="{1.2 + 1.7 * z:.1f}" opacity="{.25 + .65 * z:.2f}"/>'
    target = (430, 170)
    arcs = ""
    for i, (x, y) in enumerate([(205, 205), (300, 110), (560, 118), (640, 230)]):
        mx, my = (x + target[0]) / 2, min(y, target[1]) - 85
        d = f"M{x} {y}Q{mx:.0f} {my:.0f} {target[0]} {target[1]}"
        arcs += (f'<path d="{d}" stroke="{c}" stroke-width="2" opacity=".4"/><path class="f" pathLength="100" d="{d}" stroke="#fff" stroke-width="3.5" '
                 f'stroke-linecap="round" stroke-dasharray="9 200" style="animation-delay:-{i * .9}s"/><circle cx="{x}" cy="{y}" r="6" fill="{c}"/>')
    css = (".f{animation:f 3.6s linear infinite}@keyframes f{from{stroke-dashoffset:9}to{stroke-dashoffset:-100}}"
           ".r{transform-box:fill-box;transform-origin:center;animation:r 3.6s ease-out infinite}@keyframes r{from{transform:scale(.3);opacity:1}to{transform:scale(1.5);opacity:0}}")
    art = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#160a0c" stroke="{c}" stroke-opacity=".55" stroke-width="2"/><g fill="#ffc0b3">{dots}</g>'
           f'<g fill="none">{arcs}</g><circle class="r" cx="{target[0]}" cy="{target[1]}" r="34" fill="none" stroke="#fff" stroke-width="2.5"/><circle cx="{target[0]}" cy="{target[1]}" r="9" fill="#fff"/>')
    card("threat-intel.svg", "Attijari Threat Intel", ["Scans suspicious IPs, domains and files for a", "bank SOC, then a local AI writes the report."],
         "Django, Ollama, VirusTotal, AbuseIPDB", c, css, art)


def devsecops():
    c = "#6fe0b0"
    css = ("@keyframes m{0%{transform:translateX(0);opacity:0}6%{opacity:1}88%{transform:translateX(790px);opacity:1}100%{transform:translateX(830px);opacity:0}}.m{animation:m 6s linear infinite}"
           "@keyframes l{0%,3%{opacity:1}22%,100%{opacity:.18}}.l{animation:l 6s linear infinite}")
    art = f'<path d="M0 172H830" stroke="{c}" stroke-width="2" opacity=".45"/>'
    for i, label in enumerate(["gitleaks", "semgrep", "trivy", "pytest"]):
        x = 118 + i * 198
        delay = (x / 790 * .88) * 6
        gate = f'M{x - 34} 252V118a34 34 0 0 1 68 0V252'
        art += (f'<path class="l" style="animation-delay:{delay - 6:.2f}s" d="{gate}" fill="none" stroke="{c}" stroke-width="12" filter="url(#blur)" opacity=".5"/>'
                f'<path d="{gate}" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-width="3.5"/>'
                + TITLE.path(label, x, 62, 29, PAPER, anchor="middle"))
    art += '<g class="m"><circle cy="172" r="20" fill="#d8ffee" filter="url(#blur)"/><circle cy="172" r="8" fill="#fff"/><path d="M-70 172H0" stroke="#fff" stroke-width="3" opacity=".5"/></g>'
    card("devsecops.svg", "DevSecOps Pipeline", ["Four security gates block every unsafe merge.", "Each one was made to fail, to prove it works."],
         "GitHub Actions, Docker, FastAPI. Azure is next.", c, css, art)


def jarvis():
    c, cx, cy = "#86c8ff", 415, 158
    css = (".w{transform-box:fill-box;transform-origin:center;animation:w 1.5s ease-in-out infinite}@keyframes w{50%{transform:scaleY(.35)}}"
           ".o{transform-origin:415px 158px;animation:o 26s linear infinite}.i{transform-origin:415px 158px;animation:o 18s linear infinite reverse}@keyframes o{to{transform:rotate(360deg)}}")
    ticks = ""
    for i in range(96):
        a = 2 * math.pi * i / 96
        r2 = 141 if i % 8 else 149
        ticks += f"M{cx + math.cos(a) * 133:.1f} {cy + math.sin(a) * 133:.1f}L{cx + math.cos(a) * r2:.1f} {cy + math.sin(a) * r2:.1f}"
    bars = ""
    for i in range(-15, 16):
        near = abs(i) < 5
        size = (74 * math.cos(i / 5 * 1.25) if near else 34 * math.exp(-((abs(i) - 9) / 3.2) ** 2)) * (.72 + .28 * math.sin(i * 2.1)) + 5
        x = cx + i * 17 + (0 if near else math.copysign(82, i))
        bars += f'<rect class="w" style="animation-delay:-{(i * .37) % 1.5:.2f}s" x="{x - 3.5:.1f}" y="{cy - size / 2:.1f}" width="7" height="{size:.1f}" rx="3.5"/>'
    art = (f'<circle cx="{cx}" cy="{cy}" r="112" fill="none" stroke="{c}" stroke-width="16" opacity=".6" filter="url(#blur)"/><circle cx="{cx}" cy="{cy}" r="112" fill="#07101a" stroke="#e4f3ff" stroke-width="3.5"/>'
           f'<path class="o" d="{ticks}" stroke="{c}" stroke-width="2" opacity=".75"/><circle class="i" cx="{cx}" cy="{cy}" r="97" fill="none" stroke="{c}" stroke-width="3" stroke-dasharray="120 40 18 26" opacity=".8"/><g fill="#e4f3ff">{bars}</g>')
    card("jarvis.svg", "JARVIS", ["Say \u201cHey Jarvis\u201d: it listens in French or", "English, opens apps and sums up documents."],
         "Python, Whisper, openWakeWord, Gemini", c, css, art)


def novaflex():
    c = "#ffb65c"
    css = ".n{animation:n 2.8s ease-in-out infinite}@keyframes n{0%,100%{opacity:.2}35%{opacity:1}}.fl{animation:fl 6s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-9px)}}"
    waves = ""
    for i in range(4):
        q = 34 + i * 32
        waves += f'<path class="n" style="animation-delay:{i * .28 - 2.8:.2f}s" d="M{548 + q * .64:.0f} {150 - q * .77:.0f}A{q} {q} 0 0 1 {548 + q * .64:.0f} {150 + q * .77:.0f}" stroke-width="7"/>'
    bolt = "M352 82L292 170H336L318 232L388 138H342Z"
    art = (f'<g class="fl"><g transform="rotate(-9 340 157)"><rect x="162" y="48" width="356" height="218" rx="22" fill="{c}" opacity=".5" filter="url(#blur)"/>'
           f'<rect x="162" y="48" width="356" height="218" rx="22" fill="#191014" stroke="{c}" stroke-width="3"/><path d="{bolt}" fill="{c}" opacity=".7" filter="url(#blur)"/><path d="{bolt}" fill="#fff0d6"/></g></g>'
           f'<g fill="none" stroke="{c}" stroke-linecap="round">{waves}</g>')
    card("novaflex.svg", "NOVAFLEX", ["My startup. One tap of an NFC card opens a", "local shop\u2019s website on the customer\u2019s phone."],
         "React, TypeScript, Cloudflare, Supabase", c, css, art)


# ------------------------------------------------------------ small cards
def small(name, title, lines, stack, css, icon):
    text = TITLE.path(title, 236, 78, 42, PAPER, -.01)
    for i, line in enumerate(lines):
        text += BODY.path(line, 237, 124 + i * 35, 27, "#d9cec5")
    text += BODY.path(stack, 237, 206, 25, GOLD)
    body = f'''<defs><radialGradient id="glow" cx=".13" cy=".5" r=".4"><stop stop-color="{GOLD}" stop-opacity=".26"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="{W}" height="240" rx="24"/></clipPath></defs><g clip-path="url(#frame)"><rect width="{W}" height="240" fill="{INK}"/><rect width="{W}" height="240" fill="url(#glow)"/>
<g fill="none" stroke="{GOLD}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{icon}</g>{text}</g>'''
    save(name, W, 240, f"{title}: {' '.join(lines)}", css, body)


def small_cards():
    beat = "M34 122H74L88 92L108 160L128 74L144 122H196"
    small("diabetes.svg", "Diabetes readmission", ["Ranks patients by their risk of", "returning to hospital in 30 days."], "scikit-learn, Streamlit",
          ".e{stroke-dasharray:22 78;animation:e 2.4s linear infinite}@keyframes e{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}",
          f'<path d="{beat}" opacity=".45"/><path class="e" pathLength="100" d="{beat}" stroke="#fff0d6"/>')
    hill = "M34 104C62 172 104 192 128 146C146 112 158 84 190 78"
    small("mountain-car.svg", "Mountain Car", ["An agent teaches itself to climb", "a hill. Team of six students."], "Q-Learning, SARSA, Python",
          ".c{offset-path:path('%s');offset-rotate:auto;animation:c 5s ease-in-out infinite}@keyframes c{0%%{offset-distance:46%%}18%%{offset-distance:66%%}40%%{offset-distance:16%%}72%%,86%%{offset-distance:97%%}100%%{offset-distance:46%%}}" % hill,
          f'<path d="{hill}"/><path d="M190 78V38L166 49L190 59" stroke="#fff0d6"/><circle class="c" cy="-13" r="10" fill="#fff0d6" stroke="none"/>')
    small("autoloc.svg", "AutoLoc", ["Back end for a car rental agency:", "fleet, bookings, contracts, pricing."], "Spring Boot, JPA, MySQL",
          ".k{transform-origin:78px 120px;animation:k 4s ease-in-out infinite}@keyframes k{0%,60%,100%{transform:rotate(0)}75%,85%{transform:rotate(-24deg)}}",
          '<g class="k"><circle cx="78" cy="120" r="34"/><circle cx="66" cy="120" r="7" fill="#fff0d6" stroke="none"/><path d="M112 120H190V144M166 120V138"/></g>')
    small("linux-labs.svg", "Linux services labs", ["Network administration labs, with", "every command explained in French."], "Linux, networking",
          ".u{animation:u 1.1s steps(1) infinite}@keyframes u{50%{opacity:0}}",
          '<rect x="34" y="62" width="160" height="116" rx="14"/><path d="M62 100L84 120L62 140"/><path class="u" d="M100 142H134" stroke="#fff0d6"/>')


# --------------------------------------------------------------- buttons
def button(name, label):
    w = round(BODY.width(label, 17) + 48)
    save(name, w, 44, label, "", f'<rect x="1" y="1" width="{w - 2}" height="42" rx="21" fill="{INK}" stroke="{GOLD}" stroke-width="1.5"/>'
         + BODY.path(label, w / 2, 28, 17, PAPER, anchor="middle"))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    banner()
    threat()
    devsecops()
    jarvis()
    novaflex()
    small_cards()
    button("btn-linkedin.svg", "LinkedIn")
    button("btn-email.svg", "Email me")
    button("btn-novaflex.svg", "Visit NOVAFLEX")
