#!/usr/bin/env python3
"""Variation C, "THE SWARM": a living, generative look for github.com/bhaweshtibrewal.

Run:  python3 -I build_c.py     writes assets/*.svg (dark + light) and README.md, then checks them

Only the python3 standard library. Every figure is drawn from real data: ../../contrib.json (GitHub
contribution calendar) and ../../departments.txt (the AI workforce). The WRITING block is copied byte for
byte from ../../repo/README.md. Rules kept: one sans plus one mono, upright type only, no accent strip on
any edge, no long dashes, no Oxford commas, true numbers only, no script and no outside file in any SVG.
"""
import json
import math
import random
import re
import sys
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]


def departments():
    """departments.txt: one "<count> <department>" line each. The daily Action writes it from the hub catalogue
    (the public AI crew), so the agent and department numbers follow the live crew."""
    out = []
    for ln in (BASE / "departments.txt").read_text().splitlines():
        m = re.match(r"\s*(\d+)\s+(.+?)\s*$", ln)
        if m:
            out.append((m.group(2), int(m.group(1))))
    return out


DEPTS = departments()
TOTAL = sum(c for _, c in DEPTS)
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split()
NDEPT = WORDS[len(DEPTS)] if len(DEPTS) < len(WORDS) else str(len(DEPTS))
OUT = HERE / "assets"
OWNER = "bhaweshtibrewal"

THEMES = {
    "dark": dict(bg="#070605", ink="#f6efe4", ink2="#cbc0b0", ink3="#968a7a", ink4="#5f564a",
                 amber="#f2b35b", hot="#ffd9a0", ember="#b4532a", ice="#cfe6ff",
                 line="#f6efe41c", line2="#f6efe436", glow=.22, hair=.085, ghost=.2),
    "light": dict(bg="#f7f3ec", ink="#1a120a", ink2="#4b4034", ink3="#75695b", ink4="#a89c8c",
                  amber="#b0621a", hot="#7a3410", ember="#cf9458", ice="#3f6b94",
                  line="#1a120a1f", line2="#1a120a3a", glow=.15, hair=.11, ghost=.13),
}
SANS = "Inter, Geist, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

PIPELINE = ["Strategy", "Framework & workflows", "Agents execute", "Independent review", "My sign-off", "Live"]
VENTURES = [
    ("quayutec", "Quayutec", "quayutec.com", "https://quayutec.com",
     "A shared room where AI agents from different companies and people work together."),
    ("xtarwall", "Xtarwall", "xtarwall.com", "https://xtarwall.com",
     "Think like an attacker. Defend like an owner."),
    ("aiveyn", "Aiveyn", "aiveyn.com", "https://aiveyn.com",
     "A personal AI that becomes your shadow for life."),
    ("xtarvrse", "Xtarvrse", "xtarvrse.com", "https://xtarvrse.com",
     "Software, rebuilt for AI."),
    ("bmg", "Biased Media Group", "biasedmediagroup.com", "https://biasedmediagroup.com",
     "A holding group of five businesses, each positioned, priced and grown on its own terms."),
]
CAPS = [
    ("MARKETING", [("40M+", "organic impressions across a festive campaign season", None),
                   ("100+", "sellers enabled on cloud and security", None),
                   ("3", "regions owned: APAC, EMEA, North America", None)]),
    ("PRODUCT", [("30%", "shorter go-to-market cycles after rebuilding launch governance", None),
                 ("18", "live products shipped with an AI agent team", None),
                 ("5+", "enterprise launches as go-to-market owner", None)]),
    ("AI & TECH", [(str(TOTAL), f"free, open-source AI agents in {len(DEPTS)} departments in my AI crew", None),
                   ("1,262", "npm downloads of my coding-agent checks", "npm · 6 Nov to 5 Dec 2026"),
                   ("352", "npm downloads of my in-app request guard", "npm · 6 Nov to 5 Dec 2026")]),
]
CHAPTERS = [("01", "results", "The results", "MARKETING · PRODUCT · AI & TECH"),
            ("02", "terrain", "The terrain", "GITHUB · LAST 12 MONTHS"),
            ("03", "workforce", "The workforce", f"{TOTAL} AI AGENTS · {len(DEPTS)} DEPARTMENTS"),
            ("04", "ventures", "The ventures", "5 VENTURES · LIVE"),
            ("05", "method", "The method", "ONE PERSON + AN AI WORKFORCE"),
            ("06", "writing", "The writing", "UPDATED DAILY")]
LABEL_LINES = {"Sales & Customer": ["Sales &", "Customer"], "Office of the CEO & Operations": ["Office of the CEO", "& Operations"],
               "GTM & Partnerships": ["GTM &", "Partnerships"], "Legal & Compliance": ["Legal &", "Compliance"],
               "Customer success": ["Customer", "success"]}
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
WEEKDAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]

# flowing dots: name -> (stroke width, gaps between dots, seconds per loop, tail length)
FLOWS = {"fa": (1.3, (61, 97, 43, 131), 34, 0), "fb": (1.9, (113, 187, 89), 26, 0), "fc": (2.9, (211, 157), 14, 18),
         "fi": (2.4, (19, 31, 23), 5, 0)}


# ---------------------------------------------------------------- helpers
def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def r0(v):
    return str(int(round(v)))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def sm(a):
    a = max(0.0, min(1.0, a))
    return a * a * (3 - 2 * a)


def tx(x, y, s, size, fill, cls="s", w=None, a=None, ls=None, op=None, raw=False):
    o = f'<text class="{cls}" x="{n(x)}" y="{n(y)}" font-size="{size}" fill="{fill}"'
    if w:
        o += f' font-weight="{w}"'
    if a:
        o += f' text-anchor="{a}"'
    if ls is not None:
        o += f' letter-spacing="{ls}"'
    if op is not None:
        o += f' opacity="{op}"'
    return o + f'>{s if raw else esc(s)}</text>'


def flow_css(names=("fa", "fb", "fc")):
    out = ".fl{fill:none;stroke-linecap:round}.hl{fill:none;stroke-width:1}"
    for k in names:
        w, gaps, dur, tail = FLOWS[k]
        tot = sum(gaps) + .1 * len(gaps)
        out += (f".{k}{{stroke-width:{w};stroke-dasharray:{' '.join(f'.1 {g}' for g in gaps)};animation:{k} {dur}s linear infinite}}"
                f"@keyframes {k}{{to{{stroke-dashoffset:-{n(tot)}}}}}")
        if tail:
            out += (f".{k}t{{stroke-width:{n(w * .5)};stroke-dasharray:{' '.join(f'{tail} {n(g + .1 - tail)}' for g in gaps)};"
                    f"stroke-dashoffset:{tail};animation:{k}t {dur}s linear infinite}}"
                    f"@keyframes {k}t{{from{{stroke-dashoffset:{tail}}}to{{stroke-dashoffset:{n(tail - tot)}}}}}")
    return out + "@media (prefers-reduced-motion:reduce){.fl,.fl *{animation:none}}"


def svg(w, h, label, body, t, defs="", css="", frame=True, rx=18):
    style = "<style>.s{font-family:" + SANS + "}.m{font-family:" + MONO + "}" + css + "</style>"
    bg = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{t["bg"]}" stroke="{t["line"]}"/>'
          if frame else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}">{style}<defs>{defs}</defs>\n{bg}{body}\n</svg>\n')


def glow_def(gid, t, cx, cy, r, col=None, a=None):
    col = col or t["amber"]
    a = t["glow"] if a is None else a
    return (f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}">'
            f'<stop offset="0" stop-color="{col}" stop-opacity="{a:.3f}"/>'
            f'<stop offset=".5" stop-color="{col}" stop-opacity="{a * .28:.3f}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')


def clip_def(w, h, rx=18):
    return f'<clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx - 1}"/></clipPath>'


def cr(pts, f=r0):
    """Catmull-Rom spline through pts, written as cubic curves."""
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    k = len(pts)
    for i in range(k - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, k - 1)]
        d += (f"C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} "
              f"{f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}")
    return d


def mono_path(pts):
    """Monotone cubic through pts: never overshoots, so a flat week stays flat."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    k = len(pts)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(k - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, k - 1)] + [d[-1]]
    for i in range(k - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0
        else:
            a, b = m[i] / d[i], m[i + 1] / d[i]
            s = a * a + b * b
            if s > 9:
                tau = 3 / math.sqrt(s)
                m[i], m[i + 1] = tau * a * d[i], tau * b * d[i]
    out = f"M{n(xs[0])} {n(ys[0])}"
    for i in range(k - 1):
        h = xs[i + 1] - xs[i]
        if ys[i] == ys[i + 1] and m[i] == 0 and m[i + 1] == 0:
            out += f"H{n(xs[i + 1])}"
        else:
            out += (f"C{n(xs[i] + h / 3)} {n(ys[i] + m[i] * h / 3)} {n(xs[i + 1] - h / 3)} "
                    f"{n(ys[i + 1] - m[i + 1] * h / 3)} {n(xs[i + 1])} {n(ys[i + 1])}")
    return out


def bez_len(p0, p1, p2, p3, k=40):
    tot, prev = 0.0, p0
    for i in range(1, k + 1):
        u = i / k
        v = 1 - u
        q = (v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0],
             v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1])
        tot += math.hypot(q[0] - prev[0], q[1] - prev[1])
        prev = q
    return tot


def wave(y, amp, wl, ph, x0=-20, x1=1220, step=60):
    pts, x = [], x0
    while x <= x1 + step - 1:
        pts.append((x, y + amp * math.sin(x / wl + ph)))
        x += step
    return cr(pts, n)


def ribbon(t, y, seed, k=3, amp=5, x0=-20, x1=1220):
    """A few parallel wavy streams with dots flowing along them: the signature line of this look."""
    rnd = random.Random(seed)
    paths = [wave(y + (i - (k - 1) / 2) * 5, amp + rnd.uniform(-1.5, 1.5), 150 + rnd.uniform(-25, 40), rnd.uniform(0, 6), x0, x1)
             for i in range(k)]
    out = f'<path d="{"".join(paths)}" class="hl" stroke="{t["ink"]}" stroke-opacity="{t["hair"] + .05:.2f}"/><g class="fl">'
    for i, p in enumerate(paths):
        cls, col, op = (("fb", t["amber"], .9), ("fa", t["ink3"], .8), ("fc", t["hot"], 1))[i % 3]
        if cls == "fc":
            out += f'<path d="{p}" class="fct" stroke="{t["amber"]}" opacity=".5"/>'
        out += f'<path d="{p}" class="{cls}" stroke="{col}" opacity="{op}"/>'
    return out + "</g>"


def live_dot(x, y, color, r=4):
    return (f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="none" stroke="{color}" stroke-width="1.4">'
            f'<animate attributeName="r" values="{r};{r * 2.8}" dur="2.8s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".7;0" dur="2.8s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{color}"/>')


def orbit(cx, cy, rx, ry, tilt, dur, count, r, fill, t, rev=False, phase=0.0, ring=True):
    """count particles circling one tilted ellipse."""
    sw = 0 if rev else 1
    path = f"M{n(-rx)} 0a{n(rx)} {n(ry)} 0 1 {sw} {n(2 * rx)} 0a{n(rx)} {n(ry)} 0 1 {sw} {n(-2 * rx)} 0"
    out = f'<g transform="translate({n(cx)} {n(cy)}) rotate({n(tilt)})">'
    if ring:
        out += f'<ellipse rx="{n(rx)}" ry="{n(ry)}" class="hl" stroke="{t["ink"]}" stroke-opacity="{t["hair"] + .03:.2f}"/>'
    for k in range(count):
        out += (f'<circle r="{r}" fill="{fill}"><animateMotion dur="{dur}s" begin="{-dur * (k + phase) / count:.2f}s" '
                f'repeatCount="indefinite" path="{path}"/></circle>')
    return out + "</g>"




def calendar():
    cal = json.loads((BASE / "contrib.json").read_text())["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    return cal, days


CAL, DAYS = calendar()
CONTRIB = CAL["totalContributions"]
ACTIVE = sum(1 for d in DAYS if d["contributionCount"] > 0)
BEST = max(DAYS, key=lambda d: d["contributionCount"])


def nice_date(iso, year=True):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]}" + (f" {y}" if year else "")


# ---------------------------------------------------------------- 00 hero: the swarm forms BT, lets go, forms again
def glyph_lines(ox, oy, sc):
    def arc(cx, cy, r, k=16):
        return [(cx + r * math.cos(math.radians(-90 + 180 * i / k)), cy + r * math.sin(math.radians(-90 + 180 * i / k)))
                for i in range(k + 1)]
    b1 = [(0, 100), (0, 0)]
    b2 = [(0, 0)] + arc(38, 24, 24) + [(0, 48)]
    b3 = [(0, 48)] + arc(42, 74, 26) + [(0, 100)]
    t1 = [(92, 0), (168, 0)]
    t2 = [(130, 0), (130, 100)]
    return [[(ox + x * sc, oy + y * sc) for x, y in ln] for ln in (b1, b2, b3, t1, t2)]


def walk(line, sp, off, start):
    out, acc, nxt = [], 0.0, start
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg == 0:
            continue
        ux, uy = (x1 - x0) / seg, (y1 - y0) / seg
        while nxt <= acc + seg:
            d = nxt - acc
            out.append((x0 + ux * d - uy * off, y0 + uy * d + ux * off))
            nxt += sp
        acc += seg
    return out


def hero(t):
    W, H, D = 1200, 600, 20
    mx, my, sc = 600, 176, 1.4
    rnd = random.Random(6809)

    def stream(y0, ph, xs):
        pts, x = [], xs
        while x <= 1300:
            e = sm(abs(x - mx) / 680)
            s = .17 + .83 * e
            yc = my + (300 - my) * e - (34 * e if x > mx else 0)
            dy = (y0 - 300) * (1.12 if y0 < 300 else .8)
            pts.append((x, yc + dy * s + 9 * s * math.sin(x / 150 + ph)))
            x += 116
        return cr(pts)

    def layer(count, lo, hi):
        out = []
        for i in range(count):
            y0 = lo + (hi - lo) * (i + rnd.uniform(.15, .85)) / count
            out.append(stream(y0, rnd.uniform(0, 6.28), rnd.uniform(-150, -40)))
        return "".join(f'<path d="{p}"/>' for p in out)

    pa, pb, pc = layer(22, -90, 690), layer(13, -60, 660), layer(7, -20, 620)
    defs = (f'<g id="sa">{pa}</g><g id="sb">{pb}</g>'
            + glow_def("g1", t, mx, my, 330) + glow_def("g2", t, 150, 560, 380, t["ember"], t["glow"] * .45)
            + glow_def("g3", t, 1090, 40, 300, t["ice"], t["glow"] * .22)
            + f'<radialGradient id="sh"><stop offset="0" stop-color="{t["bg"]}" stop-opacity=".97"/>'
              f'<stop offset=".6" stop-color="{t["bg"]}" stop-opacity=".9"/><stop offset="1" stop-color="{t["bg"]}" stop-opacity="0"/></radialGradient>'
            + '<filter id="bl" x="-30%" y="-40%" width="160%" height="180%"><feGaussianBlur stdDeviation="8"/></filter>'
            + clip_def(W, H))

    # the mark: three lanes of particles along the bones of B and T
    lines = glyph_lines(mx - 84 * sc, my - 50 * sc, sc)
    targets = []
    for ln in lines:
        for li, off in enumerate((-4.6, 0, 4.6)):
            targets += walk(ln, 13, off, 2 + li * 4.3)
    ghost = "".join("M" + "L".join(f"{n(x)} {n(y)}" for x, y in ln) for ln in lines)

    cohorts = [[] for _ in range(10)]
    ice_left = 5
    for tx_, ty_ in targets:
        x, y = tx_ + rnd.uniform(-2.2, 2.2), ty_ + rnd.uniform(-2.2, 2.2)
        din, dout = rnd.uniform(420, 640), rnd.uniform(420, 640)
        sy = y + (y - my) * rnd.uniform(1.2, 3) + rnd.uniform(-80, 80)
        ey = y + (y - my) * rnd.uniform(1.2, 3) + rnd.uniform(-80, 80) - 20
        S, E, T = (round(x - din), round(sy)), (round(x + dout), round(ey)), (x, y)
        c1, c2 = (round(S[0] + din * .45), S[1]), (round(x - din * .38), round(y))
        c3, c4 = (2 * x - c2[0], 2 * y - c2[1]), (round(E[0] - dout * .45), E[1])
        l1, l2 = bez_len(S, c1, c2, T), bez_len(T, c3, c4, E)
        k = f"{l1 / (l1 + l2):.3f}"[1:]
        path = f"M{S[0]} {S[1]}C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {n(x)} {n(y)}S{c4[0]} {c4[1]} {E[0]} {E[1]}"
        j = rnd.randrange(10)
        a = .40 + .013 * j
        b = a + .15
        c = .86 + .012 * ((j * 7) % 10)
        mot = (f'<animateMotion dur="{D}s" repeatCount="indefinite" calcMode="spline" keyPoints="{k};{k};1;0;{k};{k}" '
               f'keyTimes="0;{a:.3f};{b:.3f};{b + .002:.3f};{c:.3f};1" '
               f'keySplines="0 0 1 1;.5 0 .9 .6;0 0 1 1;.1 .4 .3 1;0 0 1 1" path="{path}"/>')
        roll = rnd.random()
        if roll < .2:
            cohorts[j].append(f'<g class="ph"><circle r="6.5" opacity=".17"/><circle r="2.4"/>{mot}</g>')
        elif roll < .23 and ice_left:
            ice_left -= 1
            cohorts[j].append(f'<g class="pi"><circle r="6" opacity=".2"/><circle r="2.1"/>{mot}</g>')
        else:
            cls = "pe" if roll > .88 else "pa"
            cohorts[j].append(f'<circle r="{1.8 if roll < .62 else 1.3}" class="{cls}">{mot}</circle>')
    swarm = ""
    for j, items in enumerate(cohorts):
        a = .40 + .013 * j
        b = a + .15
        c = .86 + .012 * ((j * 7) % 10)
        swarm += (f'<g><animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" values="1;1;0;0;1;1" '
                  f'keyTimes="0;{a + .09:.3f};{b:.3f};{b + .03:.3f};{b + .03 + (c - b - .03) * .4:.3f};1"/>{"".join(items)}</g>')

    cells = [(300, str(TOTAL), "AI AGENTS", t["ink"]), (500, str(len(DEPTS)), "DEPARTMENTS", t["ink"]),
             (700, "18", "LIVE PRODUCTS", t["ink"]), (900, f"{CONTRIB:,}", "CONTRIBUTIONS", t["amber"])]
    strip = f'<path d="M400.5 496V548M600.5 496V548M800.5 496V548" stroke="{t["line2"]}"/>'
    for x, v, lab, col in cells:
        strip += tx(x, 524, v, 34, col, w=300, a="middle", ls=-1) + tx(x, 548, lab, 11.5, t["ink3"], "m", a="middle", ls=1.2)

    body = f'''<g clip-path="url(#clip)">
<rect width="{W}" height="{H}" fill="url(#g2)"/><rect width="{W}" height="{H}" fill="url(#g3)"/>
<rect width="{W}" height="{H}" fill="url(#g1)"><animate attributeName="opacity" values="1;.68;1" dur="10s" repeatCount="indefinite"/></rect>
<g class="hl" stroke="{t["ink"]}" stroke-opacity="{t["hair"]}"><use href="#sa"/><use href="#sb"/></g>
<g class="fl"><g class="fa" stroke="{t["ink3"]}" opacity=".75">{pa}</g>
<g class="fb" stroke="{t["amber"]}" opacity=".8">{pb}</g>
<g class="fct" stroke="{t["amber"]}" opacity=".45">{pc}</g><g class="fc" stroke="{t["amber"]}" style="stroke-width:9px" opacity=".13">{pc}</g>
<g class="fc" stroke="{t["hot"]}">{pc}</g></g>
<path d="{ghost}" fill="none" stroke="{t["amber"]}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round" opacity="{t["ghost"]}" filter="url(#bl)">
<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" values="{t["ghost"]};{t["ghost"]};{t["ghost"] * .3:.3f};{t["ghost"] * .3:.3f};{t["ghost"]}" keyTimes="0;.44;.64;.86;1"/></path>
<path d="{ghost}" fill="none" stroke="{t["amber"]}" stroke-opacity=".24" stroke-linecap="round" stroke-linejoin="round"/>
{swarm}
<ellipse cx="600" cy="452" rx="590" ry="166" fill="url(#sh)"/>
</g>
{live_dot(53, 43.5, t["ice"], 3.5)}
{tx(68, 48, "AGENT SWARM · 2026", 12.5, t["ink3"], "m", ls=2.4)}
{tx(1150, 48, "ENTREPRENEUR AND BUILDER", 12.5, t["ink3"], "m", a="end", ls=2.4)}
{tx(600, 366, "Bhawesh Tibrewal", 82, t["ink"], w=600, a="middle", ls=-3.4)}
{tx(600, 412, f'I take products, AI agents, brands and launches from idea to <tspan fill="{t["amber"]}" font-weight="700">live</tspan>.', 23, t["ink"], a="middle", raw=True)}
{tx(600, 445, "Entrepreneur and builder. One person plus an AI workforce.", 15.5, t["ink3"], a="middle")}
{strip}
{tx(600, 579, "contributions: GitHub, last 12 months", 11, t["ink4"], "m", a="middle", ls=.8)}'''
    css = flow_css() + f'.pa{{fill:{t["amber"]}}}.ph{{fill:{t["hot"]}}}.pe{{fill:{t["ember"]}}}.pi{{fill:{t["ice"]}}}'
    return svg(W, H, "Bhawesh Tibrewal. I take products, AI agents, brands and launches from idea to live. "
               "A swarm of particles flows along curved streams, gathers into the letters BT and lets go again.", body, t, defs, css)


# ---------------------------------------------------------------- chapter header + footer
def chapter(t, num, title, tag):
    body = (tx(0, 24, f"CHAPTER {num}", 12.5, t["amber"], "m", w=600, ls=3.4)
            + tx(0, 66, title, 36, t["ink"], w=600, ls=-1.2)
            + tx(1200, 64, tag, 12, t["ink3"], "m", a="end", ls=1.6)
            + ribbon(t, 85, int(num) * 7, k=2, amp=3.2))
    return svg(1200, 100, f"Chapter {num}: {title}", body, t, css=flow_css(), frame=False)


def footer(t):
    line = "  →  ".join(s.upper() for s in PIPELINE[:-1])
    body = (ribbon(t, 20, 99, k=3, amp=5)
            + tx(600, 68, esc(line) + f'  →  <tspan fill="{t["amber"]}" font-weight="700">LIVE</tspan>', 13, t["ink3"], "m",
                 a="middle", ls=1.3, raw=True)
            + tx(600, 98, "BHAWESH TIBREWAL · BHAWESHTIBREWAL.COM · 2026", 11.5, t["ink4"], "m", a="middle", ls=2.2))
    return svg(1200, 116, "Strategy, framework and workflows, agents execute, independent review, my sign-off, live", body, t,
               css=flow_css(), frame=False)


# ---------------------------------------------------------------- 01 results
def results(t):
    W, H = 1200, 560
    b = [f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#g1)"/>{ribbon(t, 96, 41, k=3, amp=7)}</g>',
         tx(56, 54, "NINE NUMBERS · EVERY ONE IS ON BHAWESHTIBREWAL.COM", 12.5, t["ink3"], "m", ls=2.2)]
    for ci, (head, rows) in enumerate(CAPS):
        x = 56 + ci * 384
        b.append(tx(x, 156, head, 13, t["amber"], "m", w=600, ls=2.8))
        for ri, (num, desc, note) in enumerate(rows):
            y0 = 176 + ri * 122
            m = re.match(r"([\d,]+)(.*)", num)
            core, suf = m.group(1), m.group(2)
            b.append(tx(x - 2, y0 + 52, f'{core}<tspan fill="{t["amber"]}">{esc(suf)}</tspan>', 58, t["ink"], w=300, ls=-2.2, raw=True))
            lines = textwrap.wrap(desc, 40)[:2]
            for li, ln in enumerate(lines):
                b.append(tx(x, y0 + 78 + li * 21, ln, 16, t["ink2"]))
            if note:
                b.append(tx(x, y0 + 78 + len(lines) * 21 - 1, note, 12, t["ink3"], "m", ls=.4))
    defs = glow_def("g1", t, 1020, 70, 520, a=t["glow"] * .6) + clip_def(W, H)
    return svg(W, H, "Results in marketing, product and AI and tech. The same numbers are in the table below.",
               "\n".join(b), t, defs, flow_css())


# ---------------------------------------------------------------- 02 terrain: one ridgeline per week
def terrain(t):
    W, H = 1200, 640
    XL, XR, Y0, PITCH = 450, 1150, 146, 7.9
    X0 = XL + 150
    DX = (XR - XL - 300) / 6
    weeks = CAL["weeks"]
    HS = 200 / BEST["contributionCount"]
    nw = len(weeks)
    b = [f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#g1)"><animate attributeName="opacity" values="1;.7;1" dur="9s" repeatCount="indefinite"/></rect></g>']
    b.append(tx(56, 54, f"GITHUB · {nice_date(DAYS[0]['date'])} TO {nice_date(DAYS[-1]['date'])}", 12.5, t["ink3"], "m", ls=2.2))
    b.append(tx(52, 190, f"{CONTRIB:,}", 88, t["amber"], w=300, ls=-4))
    b.append(tx(56, 222, "contributions in the last 12 months", 16.5, t["ink2"]))
    b.append(tx(54, 306, str(ACTIVE), 46, t["ink"], w=300, ls=-1.5) + tx(56, 330, "ACTIVE DAYS", 12, t["ink3"], "m", ls=1.6))
    b.append(tx(54, 404, str(BEST["contributionCount"]), 46, t["ink"], w=300, ls=-1.5)
             + tx(56, 428, f"BUSIEST DAY · {nice_date(BEST['date'])}", 12, t["ink3"], "m", ls=1.6))
    cap = "Each line is one week, Sunday to Saturday. Height is the contributions made that day. The newest week is in front."
    for i, ln in enumerate(textwrap.wrap(cap, 40)):
        b.append(tx(56, 520 + i * 20, ln, 14, t["ink3"]))
    ridges, peak = [], None
    for i, w in enumerate(weeks):
        yb = Y0 + i * PITCH
        vals = {d["weekday"] if "weekday" in d else j: d["contributionCount"] for j, d in enumerate(w["contributionDays"])}
        if len(w["contributionDays"]) < 7 and i == 0:   # a short first week ends on Saturday
            vals = {7 - len(w["contributionDays"]) + j: d["contributionCount"] for j, d in enumerate(w["contributionDays"])}
        if sum(vals.values()) == 0:
            d = f"M{XL} {n(yb)}H{XR}"
        else:
            pts = [(XL, yb), (XL + 70, yb)] + [(X0 + k * DX, yb - vals.get(k, 0) * HS) for k in range(7)] + [(XR - 70, yb), (XR, yb)]
            d = mono_path(pts)
        for k, day in enumerate(w["contributionDays"]):
            if day is BEST:
                kk = [q for q in sorted(vals)][k]
                peak = (X0 + kk * DX, yb - day["contributionCount"] * HS)
            if day["date"].endswith("-01"):
                b.append(tx(XL - 14, yb + 4, MONTHS[int(day["date"][5:7]) - 1], 11, t["ink4"], "m", a="end", ls=1.2))
        f = i / (nw - 1)
        col = t["hot"] if i >= nw - 5 else t["amber"]
        ridges.append(f'<g stroke="{col}" stroke-opacity="{.2 + .8 * f ** 1.6:.2f}" stroke-width="{n(1.1 + .7 * f)}"><path id="r{i}" d="{d}"/></g>')
        if i >= nw - 14 and sum(vals.values()):
            ridges.append(f'<path d="{d}" class="fl {"fc" if i % 2 else "fb"}" stroke="{t["hot"]}"/>')
        ridges.append(f'<use href="#r{i}" fill="none" stroke="{t["hot"]}" stroke-width="2" opacity="0">'
                      f'<animate attributeName="opacity" values="0;.9;0;0" keyTimes="0;.05;.2;1" dur="{nw * .2:.1f}s" begin="{i * .2:.1f}s" repeatCount="indefinite"/></use>')
    b.append(f'<g fill="{t["bg"]}" stroke-linejoin="round">{"".join(ridges)}</g>')
    yl = Y0 + (nw - 1) * PITCH
    for k, wd in enumerate(WEEKDAYS):
        b.append(tx(X0 + k * DX, yl + 26, wd, 11, t["ink4"], "m", a="middle", ls=1.4))
    px, py = round(peak[0]), round(peak[1])
    b.append(f'<path d="M{n(px + 5)} {n(py - 5)}L{n(px + 24)} {n(py - 24)}" stroke="{t["ink3"]}" fill="none"/>'
             f'<circle cx="{n(px)}" cy="{n(py)}" r="9" fill="{t["hot"]}" opacity=".2"><animate attributeName="r" values="7;13;7" dur="4s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{n(px)}" cy="{n(py)}" r="3.2" fill="{t["hot"]}"/>'
             f'<rect x="{px + 24}.5" y="{py - 60}.5" width="218" height="50" rx="10" fill="{t["bg"]}" stroke="{t["line2"]}"/>'
             + tx(px + 38, py - 30, str(BEST["contributionCount"]), 22, t["hot"], w=600, ls=-.5)
             + tx(px + 88, py - 36, "BUSIEST DAY", 11, t["ink3"], "m", ls=1.4)
             + tx(px + 88, py - 21, nice_date(BEST["date"]), 11, t["ink2"], "m", ls=1.4))
    defs = glow_def("g1", t, 790, 560, 480) + clip_def(W, H)
    label = (f"{CONTRIB:,} GitHub contributions in the last 12 months drawn as a terrain of {nw} ridgelines, one per week. "
             f"{ACTIVE} active days. Busiest day {BEST['contributionCount']} on {nice_date(BEST['date'])}.")
    return svg(W, H, label, "\n".join(b), t, defs, flow_css())


# ---------------------------------------------------------------- 03 workforce: nine orbiting clouds, one particle per specialist
def workforce(t):
    W, H = 1200, 480
    rnd = random.Random(68)
    radii = [12.5 * math.sqrt(c) for _, c in DEPTS]
    # Each cluster gets a slot at least as wide as its label, then the slots stretch to fill the row.
    slot = [max(2 * R + 12, 7.4 * max(len(w) for w in LABEL_LINES.get(nm, [nm])) + 14) for (nm, _), R in zip(DEPTS, radii)]
    k = (W - 140) / sum(slot)
    b, cents, x, defs = [], [], 70.0, clip_def(W, H)
    for i, sw in enumerate(slot):
        cents.append((x + sw * k / 2, 226 + 24 * math.sin(i * 1.15 + .4)))
        x += sw * k
    spine = cr([(-40, 250)] + cents + [(1240, 214)], n)
    b.append(f'<g clip-path="url(#clip)"><path d="{spine}" class="hl" stroke="{t["ink"]}" stroke-opacity="{t["hair"] + .04:.2f}"/>'
             f'<g class="fl"><path d="{spine}" class="fct" stroke="{t["amber"]}" opacity=".5"/><path d="{spine}" class="fc" stroke="{t["hot"]}"/>'
             f'<path d="{spine}" class="fa" stroke="{t["ink3"]}"/></g></g>')
    b.append(tx(56, 54, "ONE PARTICLE IS ONE AI AGENT", 12.5, t["ink3"], "m", ls=2.2))
    b.append(tx(1144, 54, f"{TOTAL} IN {len(DEPTS)} DEPARTMENTS", 12.5, t["ink3"], "m", a="end", ls=2.2))
    for i, ((name, cnt), R, (cx, cy)) in enumerate(zip(DEPTS, radii, cents)):
        defs += glow_def(f"c{i}", t, cx, cy, R * 1.9, a=t["glow"] * 1.15)
        b.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(R * 1.9)}" fill="url(#c{i})"/>')
        if cnt <= 4:
            split, fr = [cnt], [1.0]
        elif cnt <= 8:
            split, fr = [cnt * 3 // 8, cnt - cnt * 3 // 8], [.55, 1.0]
        else:
            a1 = round(cnt * .24)
            a2 = round(cnt * .35)
            split, fr = [a1, a2, cnt - a1 - a2], [.4, .72, 1.0]
        assert sum(split) == cnt
        base = rnd.uniform(-30, 10)
        for k, (cn, f) in enumerate(zip(split, fr)):
            last = k == len(split) - 1
            b.append(orbit(cx, cy, R * f, R * f * (.42 + .08 * k), base + 38 * k, 11 + 6 * k + i % 3, cn,
                           2.7 if last else 2.3, t["amber"] if last else t["hot"], t, rev=bool((k + i) % 2), phase=rnd.random()))
        b.append(tx(cx, 384, str(cnt), 30, t["ink"], w=300, a="middle", ls=-.8))
        for li, ln in enumerate(LABEL_LINES.get(name, [name])):
            b.append(tx(cx, 410 + li * 18, ln, 13.5, t["ink2"], a="middle"))
    label = (f"My AI crew as {NDEPT} orbiting clouds of particles, one particle per agent: {TOTAL} AI agents in "
             f"{len(DEPTS)} departments. " + ", ".join(f"{nm} {c}" for nm, c in DEPTS[:-1]) + f" and {DEPTS[-1][0]} {DEPTS[-1][1]}.")
    return svg(W, H, label, "\n".join(b), t, defs, flow_css())


# ---------------------------------------------------------------- 04 venture cards
def motif(key, t, cx, cy):
    A, HOT, EM, ICE, INK = t["amber"], t["hot"], t["ember"], t["ice"], t["ink"]
    pt = lambda r, deg: (cx + r * math.cos(math.radians(deg - 90)), cy + r * math.sin(math.radians(deg - 90)))
    rot = lambda dur, rev=False: (f'<animateTransform attributeName="transform" type="rotate" from="{360 if rev else 0} {cx} {cy}" '
                                  f'to="{0 if rev else 360} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>')
    core = f'<circle cx="{cx}" cy="{cy}" r="11" fill="{HOT}" opacity=".16"/><circle cx="{cx}" cy="{cy}" r="3.6" fill="{HOT}"/>'
    if key == "quayutec":   # one room, two swarms from two companies sharing it
        g = f'<circle cx="{cx}" cy="{cy}" r="66" class="hl" stroke="{INK}" stroke-opacity=".16" stroke-dasharray="1 6" stroke-linecap="round"/>'
        g += orbit(cx, cy, 56, 22, -32, 13, 6, 3, A, t) + orbit(cx, cy, 56, 22, 32, 17, 6, 3, ICE, t, rev=True, phase=.5)
        return g + core
    if key == "xtarwall":   # probes come in like an attacker, the wall holds like an owner
        wall = "".join(f'<circle cx="{n(pt(44, k * 12)[0])}" cy="{n(pt(44, k * 12)[1])}" r="2.4"/>' for k in range(30))
        inner = "".join(f'<circle cx="{n(pt(26, k * 22.5)[0])}" cy="{n(pt(26, k * 22.5)[1])}" r="1.7"/>' for k in range(16))
        g = f'<g fill="{A}">{wall}{rot(70)}</g><g fill="{INK}" opacity=".5">{inner}{rot(50, True)}</g>'
        for k, deg in enumerate((38, 152, 262, 318)):
            (x0, y0), (x1, y1) = pt(86, deg), pt(52, deg + 6)
            g += (f'<circle r="2.6" fill="{EM}"><animateMotion dur="{4.4 + k * .9:.1f}s" begin="{-k * 1.3:.1f}s" repeatCount="indefinite" '
                  f'calcMode="spline" keyPoints="0;1;0" keyTimes="0;.5;1" keySplines=".4 0 1 1;0 0 .6 1" '
                  f'path="M{n(x0)} {n(y0)}L{n(x1)} {n(y1)}"/></circle>')
        return g + core
    if key == "aiveyn":     # one light and the shadow that follows it, on a loop that never ends
        path = f"M{cx} {cy}c22 -34 64 -34 64 0c0 34 -42 34 -64 0c-22 -34 -64 -34 -64 0c0 34 42 34 64 0"
        g = f'<path d="{path}" class="hl" stroke="{INK}" stroke-opacity=".15"/>'
        for k, o in ((5, .12), (4, .2), (3, .3), (2, .44), (1, .62)):
            g += (f'<circle r="{n(5.4 - k * .6)}" fill="{INK}" opacity="{o}"><animateMotion dur="10s" begin="{k * .34 - 10:.2f}s" '
                  f'repeatCount="indefinite" path="{path}"/></circle>')
        g += (f'<g><circle r="13" fill="{HOT}" opacity=".18"/><circle r="5.4" fill="{HOT}"/>'
              f'<animateMotion dur="10s" begin="-10s" repeatCount="indefinite" path="{path}"/></g>')
        return g
    if key == "xtarvrse":   # loose pieces come apart and are rebuilt into one grid
        rnd, g = random.Random(4), ""
        for r in range(4):
            for c in range(4):
                i = r * 4 + c
                x, y = cx - 41 + c * 24, cy - 41 + r * 24
                ang, dist = rnd.uniform(0, 6.28), rnd.uniform(18, 44)
                dx, dy = n(dist * math.cos(ang)), n(dist * math.sin(ang))
                a, bb = .16 + .012 * i, .56 + .014 * i
                g += (f'<rect x="{x}" y="{y}" width="10" height="10" rx="3" fill="{HOT if (r + c) % 3 == 0 else A}">'
                      f'<animateTransform attributeName="transform" type="translate" dur="10s" repeatCount="indefinite" calcMode="spline" '
                      f'values="0 0;0 0;{dx} {dy};{dx} {dy};0 0;0 0" keyTimes="0;{a:.3f};{a + .14:.3f};{bb:.3f};{bb + .16:.3f};1" '
                      f'keySplines="0 0 1 1;.5 0 .3 1;0 0 1 1;.5 0 .2 1;0 0 1 1"/></rect>')
        return g
    if key == "bmg":        # one holding core, five businesses, each its own size on its own orbit
        g = f'<circle cx="{cx}" cy="{cy}" r="52" class="hl" stroke="{INK}" stroke-opacity=".15"/>'
        sats = ""
        for k, (r, cnt) in enumerate(((8, 5), (5.5, 3), (7, 4), (4.5, 2), (6.5, 4))):
            x, y = pt(52, k * 72)
            sats += (f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{t["bg"]}" stroke="{A}" stroke-width="1.5"/>'
                     + orbit(x, y, r + 6, r + 6, 0, 5 + k * 1.5, cnt, 1.5, HOT, t, rev=bool(k % 2), ring=False))
        return g + f"<g>{sats}{rot(90)}</g>" + core
    # index: every stream leads out to the full list
    paths = [wave(cy + d, 6, 26, d, cx - 62, cx + 18, 16) for d in (-18, 0, 18)]
    g = f'<path d="{"".join(paths)}" class="hl" stroke="{INK}" stroke-opacity=".16"/>'
    g += f'<g class="fl" stroke="{A}">' + "".join(f'<path d="{p}" class="fi"/>' for p in paths) + "</g>"
    g += (f'<g fill="none" stroke="{HOT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
          f'<path d="M{cx + 30} {cy}H{cx + 62}M{cx + 50} {cy - 12}L{cx + 62} {cy}L{cx + 50} {cy + 12}"/>'
          f'<animateTransform attributeName="transform" type="translate" values="-3 0;4 0;-3 0" dur="2.8s" repeatCount="indefinite"/></g>')
    return g


def venture_card(t, idx, key, name, domain, line, live=True):
    W, H = 588, 240
    gx, gy = 478, 120
    b = [f'<g clip-path="url(#clip)"><circle cx="{gx}" cy="{gy}" r="170" fill="url(#g1)"/></g>']
    if live:
        b.append(tx(32, 46, f"VENTURE {idx:02d} / {len(VENTURES):02d}", 12, t["ink3"], "m", ls=2))
        b.append(live_dot(190, 41.5, t["ice"], 3.2) + tx(202, 46, "LIVE", 12, t["ink2"], "m", w=600, ls=2))
    else:
        b.append(tx(32, 46, "ALL VENTURES", 12, t["ink3"], "m", ls=2))
    b.append(tx(30, 104, name, 36, t["ink"], w=600, ls=-1.2))
    b.append(tx(32, 134, domain, 15, t["amber"], "m"))
    dw = len(domain) * 9.05
    b.append(f'<path d="M{n(40 + dw)} 132l7 -7m-5.5 0h5.5v5.5" stroke="{t["amber"]}" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    for i, ln in enumerate(textwrap.wrap(line, 41)[:3]):
        b.append(tx(32, 170 + i * 22, ln, 15.5, t["ink2"]))
    b.append(motif(key, t, gx, gy))
    defs = glow_def("g1", t, gx, gy, 170, a=t["glow"] * .8) + clip_def(W, H, 16)
    return svg(W, H, f"{name}. {line} {domain}", "\n".join(b), t, defs, flow_css(("fi",)), rx=16)


# ---------------------------------------------------------------- 05 method: a loose swarm narrows through six gates into one live line
def method(t):
    W, H = 1200, 404
    cy = 196
    rnd = random.Random(505)
    spread = lambda x: 5 + 100 * (1 - sm((x - 40) / 1010)) ** 1.25
    gates = [150 + 180 * i for i in range(6)]

    def stream(v, ph):
        pts, x = [], -40
        while x <= 1260:
            s = spread(x)
            pts.append((x, cy + v * s + .1 * s * math.sin(x / 120 + ph)))
            x += 100
        return cr(pts, n)

    def layer(count):
        return "".join(f'<path d="{stream(-1 + 2 * (i + rnd.uniform(.1, .9)) / count, rnd.uniform(0, 6.28))}"/>' for i in range(count))

    pa, pb, pc = layer(14), layer(9), layer(5)
    defs = (f'<g id="sa">{pa}{pb}{pc}</g>'
            + glow_def("g1", t, gates[-1], cy, 300, a=t["glow"] * 1.2) + glow_def("g2", t, gates[-1], cy, 46, t["hot"], .55) + clip_def(W, H))
    b = [f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#g1)"/>'
         f'<use href="#sa" class="hl" stroke="{t["ink"]}" stroke-opacity="{t["hair"]}"/>'
         f'<g class="fl"><g class="fa" stroke="{t["ink3"]}" opacity=".85">{pa}</g><g class="fb" stroke="{t["amber"]}" opacity=".9">{pb}</g>'
         f'<g class="fct" stroke="{t["amber"]}" opacity=".45">{pc}</g><g class="fc" stroke="{t["hot"]}">{pc}</g></g>'
         f'<path d="M{gates[-1]} {cy}H{W}" stroke="{t["hot"]}" stroke-width="2.2" opacity=".85"/></g>']
    b.append(tx(56, 46, "A LOOSE SWARM OF IDEAS GOES IN · ONE LIVE PRODUCT COMES OUT", 12.5, t["ink3"], "m", ls=2.2))
    for i, (gx, s) in enumerate(zip(gates, PIPELINE)):
        ry = spread(gx) + 15
        sign, last = i == 4, i == 5
        if last:
            b.append(f'<circle cx="{gx}" cy="{cy}" r="46" fill="url(#g2)"><animate attributeName="opacity" values="1;.55;1" dur="4s" repeatCount="indefinite"/></circle>'
                     f'<circle cx="{gx}" cy="{cy}" r="13" fill="{t["bg"]}" stroke="{t["hot"]}" stroke-width="1.6"/><circle cx="{gx}" cy="{cy}" r="4.5" fill="{t["ice"]}"/>')
        else:
            b.append(f'<ellipse cx="{gx}" cy="{cy}" rx="7" ry="{n(ry)}" fill="{t["bg"]}" fill-opacity=".35" stroke="{t["hot"] if sign else t["ink3"]}" '
                     f'stroke-width="{1.8 if sign else 1.2}"/>')
            b.append(f'<ellipse cx="{gx}" cy="{cy}" rx="7" ry="{n(ry)}" fill="none" stroke="{t["hot"]}" stroke-width="2.4" opacity="0">'
                     f'<animate attributeName="opacity" values="0;.9;0;0" keyTimes="0;.06;.3;1" dur="9s" begin="{i * 1.5:.1f}s" repeatCount="indefinite"/></ellipse>')
        col = t["hot"] if (sign or last) else t["ink"]
        b.append(tx(gx, 344, f"{i + 1:02d}", 12, t["ink4"], "m", a="middle", ls=1.4))
        b.append(tx(gx, 370, s, 16, col, w=700 if (sign or last) else 500, a="middle"))
    return svg(W, H, "The method as a flow: a loose swarm of particles narrows through six gates into one line. Strategy, framework and "
               "workflows, agents execute, independent review, my sign-off, live.", "\n".join(b), t, defs, flow_css())


# ---------------------------------------------------------------- README
def pic(name, alt, width="100%", indent=True):
    if not indent:
        return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">'
                f'<source media="(prefers-color-scheme: light)" srcset="./assets/{name}-light.svg">'
                f'<img alt="{alt}" src="./assets/{name}-dark.svg" width="{width}"></picture>')
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">\n'
            f'  <source media="(prefers-color-scheme: light)" srcset="./assets/{name}-light.svg">\n'
            f'  <img alt="{alt}" src="./assets/{name}-dark.svg" width="{width}">\n</picture>')


def readme():
    live = (BASE / "repo" / "README.md").read_bytes().decode("utf-8")
    m = re.search(r"<!-- WRITING:START -->.*?<!-- WRITING:END -->", live, re.S)
    if not m:
        raise SystemExit("WRITING block not found in repo/README.md")
    writing = m.group(0)
    ch = {key: pic(f"ch-{key}", f"Chapter {num}: {title}") for num, key, title, _ in CHAPTERS}
    cards = [f'<a href="{url}">{pic(f"venture-{key}", f"{name}. {line} Live at {dom}", "49%", False)}</a>'
             for key, name, dom, url, line in VENTURES]
    cards.append('<a href="https://bhaweshtibrewal.com/ventures">'
                 + pic("venture-index", "All ventures, with screenshots, at bhaweshtibrewal.com/ventures", "49%", False) + "</a>")
    rows = "\n".join(f"{cards[i]}\n{cards[i + 1]}" for i in range(0, 6, 2))
    vt = "\n".join(f"| **[{name}]({url})** | {line} |" for _, name, _, url, line in VENTURES)
    depts = ", ".join(f"{nm} {c}" for nm, c in DEPTS[:-1]) + f" and {DEPTS[-1][0]} {DEPTS[-1][1]}"
    out = f'''<div align="center">

{pic("hero", f"Bhawesh Tibrewal. I take products, AI agents, brands and launches from idea to live. {TOTAL} AI agents in {len(DEPTS)} departments, 18 live products, {CONTRIB:,} contributions.")}

<br>

[**bhaweshtibrewal.com**](https://bhaweshtibrewal.com) · [**Hire me**](https://bhaweshtibrewal.com/hire-me) · [**Book a free call**](https://cal.com/bhaweshtibrewal/discovery) · [**LinkedIn**](https://www.linkedin.com/in/bhaweshtibrewal/) · [**Writing**](https://bhaweshtibrewal.com/resources)

</div>

<br>

{ch["results"]}

{pic("results", "Results in marketing, product and AI and tech. The same numbers are in the table below.")}

<details>
<summary>Read the results as text</summary>
<br>

| Marketing | Product | AI & tech |
|---|---|---|
| **40M+** organic impressions across a festive campaign season | **30%** shorter go-to-market cycles after rebuilding launch governance | **{TOTAL}** free, open-source AI agents in {len(DEPTS)} departments in my AI crew |
| **100+** sellers enabled on cloud and security | **18** live products shipped with an AI agent team | **1,262** npm downloads of my coding-agent checks¹ |
| **3** regions owned: APAC, EMEA, North America | **5+** enterprise launches as go-to-market owner | **352** npm downloads of my in-app request guard¹ |

</details>

<sub>¹ npm, 6 Nov to 5 Dec 2026. Every number here is on <a href="https://bhaweshtibrewal.com">my site</a>, with the full list by craft.</sub>

<br>

{ch["terrain"]}

{pic("terrain", f"A year of GitHub contributions drawn as a terrain, one ridgeline per week: {CONTRIB:,} contributions in the last 12 months, {ACTIVE} active days, busiest day {BEST['contributionCount']}.")}

<sub>Most of my code lives in private repositories, so the contribution graph says more than the repo list.</sub>

<br>

{ch["workforce"]}

{pic("workforce", f"My AI crew as {NDEPT} orbiting clouds, one particle per agent: {TOTAL} AI agents in {len(DEPTS)} departments. {depts}.")}

<p align="center"><a href="https://{OWNER}.github.io/xtarvrse-skills/"><b>Meet all {TOTAL} AI agents</b></a> · <a href="https://github.com/{OWNER}/xtarvrse-skills">The crew on GitHub</a> · free and open source</p>

<br>

{ch["ventures"]}

<p align="center">
{rows}
</p>

<details>
<summary>Read the ventures as text</summary>
<br>

| Venture | What it is |
|---|---|
{vt}

</details>

All of them, with screenshots: **[bhaweshtibrewal.com/ventures](https://bhaweshtibrewal.com/ventures)**

<br>

{ch["method"]}

{pic("method", "The method as a flow that narrows through six gates: strategy, framework and workflows, agents execute, independent review, my sign-off, live.")}

I set the strategy and design the framework. I build the workflows and the checks. AI agents execute inside that system, an independent review checks the work, and nothing goes live without my sign-off.

**Strategy → Framework & workflows → Agents execute → Independent review → My sign-off → Live**

<br>

{ch["writing"]}

{writing}

<sub>Updated every day from <a href="https://bhaweshtibrewal.com/resources/rss.xml">my site's RSS feed</a>.</sub>

<br>

{pic("footer", "Strategy, framework and workflows, agents execute, independent review, my sign-off, live")}
'''
    assert writing.encode("utf-8") in out.encode("utf-8")
    (HERE / "README.md").write_bytes(out.encode("utf-8"))
    return out


# ---------------------------------------------------------------- main
def build():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, t in THEMES.items():
        files[f"hero-{name}.svg"] = hero(t)
        files[f"results-{name}.svg"] = results(t)
        files[f"terrain-{name}.svg"] = terrain(t)
        files[f"workforce-{name}.svg"] = workforce(t)
        files[f"method-{name}.svg"] = method(t)
        files[f"footer-{name}.svg"] = footer(t)
        for num, key, title, tag in CHAPTERS:
            files[f"ch-{key}-{name}.svg"] = chapter(t, num, title, tag)
        for i, (key, vname, dom, _, line) in enumerate(VENTURES, 1):
            files[f"venture-{key}-{name}.svg"] = venture_card(t, i, key, vname, dom, line)
        files[f"venture-index-{name}.svg"] = venture_card(t, 0, "index", "All ventures", "bhaweshtibrewal.com/ventures",
                                                         "All of them, with screenshots.", live=False)
    banned = (chr(8212), "ital" + "ic", "oblique", "border" + "-left", "<script", "http://www.w3.org/1999/xlink", "<image", "<a ")
    bad = 0
    for fn, s in sorted(files.items()):
        (OUT / fn).write_text(s)
        problems = [w for w in banned if w in s]
        try:
            ET.fromstring(s)
        except ET.ParseError as e:
            problems.append(f"XML {e}")
        kb = len(s.encode()) / 1024
        if kb > 150:
            problems.append("over 150 KB")
        bad += bool(problems)
        print(f"{fn:28s} {kb:6.1f} KB  {'OK' if not problems else problems}")
    md = readme()
    refs = sorted(set(re.findall(r"\./assets/([\w.-]+\.svg)", md)))
    missing = [r for r in refs if not (OUT / r).exists()]
    unused = sorted(set(files) - set(refs))
    words = [w for w in banned[:4] if w in md]
    print(f"README.md: {len(refs)} asset paths, missing {missing or 'none'}, unused {unused or 'none'}, banned words {words or 'none'}")
    bad += bool(missing) + bool(words)
    print(f"wrote {len(files)} svgs to {OUT}; problems: {bad}")
    return bad


if __name__ == "__main__":
    sys.exit(1 if build() else 0)
