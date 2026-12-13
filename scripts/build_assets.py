"""Builds every SVG in assets/ for the profile README.

usage:  python scripts/build_assets.py
Edit the text constants (HEADER_*, CODE, FOCUS, STACK, BANNERS) and re-run; then commit assets/.

Every SVG is self-contained (system fonts, logos embedded as data URIs): GitHub shows README
images through <img>, which blocks external files and scripts.
Rule used everywhere: the un-animated state is the finished picture, so static renderers and
prefers-reduced-motion still show everything.
"""
import ast
import base64
import math
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
OUT, LOGOS = HERE.parent / "assets", HERE / "logos"

BG, PANEL, LINE, EDGE = "#0B0F1A", "#0E1422", "#1E293B", "#334155"
TXT, SOFT, MUTED, DIM = "#E2E8F0", "#CBD5E1", "#94A3B8", "#64748B"
CYAN, BLUE, VIOLET, PINK = "#22D3EE", "#60A5FA", "#A78BFA", "#F472B6"
EMB, ATT, FFN, NORM, OUTC = "#F9A8D4", "#FDBA74", "#7DD3FC", "#FDE68A", "#86EFAC"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SERIF = "Georgia,'Times New Roman',serif"
CW = 0.6  # monospace advance in em; mono text gets textLength = chars * CW * size so every font lines up

# ------------------------------------------------------------------ content
HEADER_ROLE = "Machine Learning · Deep Learning · Newer Architectures"
HEADER_TAGLINE = "A thinker and creator in how the world learns"
HEADER_INPUTS = ('"python"', '"math"', '"data"', '"papers"', '"curiosity"')

CODE = [  # {class:text} marks syntax colours; the plain text must be valid Python (checked)
    "{kw:import} torch.nn {kw:as} nn",
    "",
    "{kw:class} {cl:DhruvGupta}(nn.Module):",
    '    {dc:"""A thinker and creator in how}',
    '    {dc:the world learns."""}',
    "",
    "    {kw:def} {fn:__init__}({sf:self}):",
    "        {sf:super}().{fn:__init__}()",
    '        {sf:self}.focus = [{st:"Machine Learning"},',
    '                      {st:"Deep Learning"},',
    '                      {st:"Newer Architectures"}]',
    '        {sf:self}.ask_me = [{st:"Python"}, {st:"ML"}, {st:"DL"}]',
    "        {sf:self}.training = {sf:True}  {cm:# always}",
    "",
    "    {kw:def} {fn:forward}({sf:self}, x):",
    "        {cm:# fun fact: I can learn how things}",
    "        {cm:# try to learn what they should learn}",
    "        {kw:return} {sf:self}.{fn:learn}({sf:self}.{fn:learn}(x))",
]

FOCUS = [("building", ATT, "a deep-learning project", .34),  # weights must sum to 1 (checked)
         ("learning", FFN, "Transformers", .24),
         ("learning", FFN, "Vision Mamba (Vim) architecture", .20),
         ("seeking", OUTC, "collaboration on open-source projects", .12),
         ("seeking", OUTC, "help developing new deep-learning architectures", .10)]

STACK = [("languages", CYAN, [("python", "Python"), ("cplusplus", "C++"), ("c", "C"), ("java", "Java")]),
         ("deep learning", BLUE, [("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"), ("keras", "Keras"),
                                  ("opencv", "OpenCV"), ("scikitlearn", "scikit-learn")]),
         ("data & viz", VIOLET, [("numpy", "NumPy"), ("pandas", "pandas"), ("matplotlib", "Matplotlib"),
                                 ("seaborn", "seaborn"), ("jupyter", "Jupyter")]),
         ("tools", PINK, [("anaconda", "Anaconda"), ("streamlit", "Streamlit"), ("git", "Git"),
                          ("figma", "Figma"), ("photoshop", "Photoshop")])]

# (number, file slug, title, subtitle, formula, colour, top connector, bottom connector)
BANNERS = [("01", "embedding", "Embedding", "who I am & what I'm working on", "e = embed(dhruv)", EMB, "line", "fork"),
           ("02", "dense", "Dense", "tech stack: languages, frameworks & tools", "y = σ(Wx + b)", FFN, "merge", "line"),
           ("03", "evaluation", "Evaluation", "GitHub activity", "eval(model, github)", NORM, "line", "line"),
           ("04", "output", "Output", "let's connect", "ŷ = softmax(z)", OUTC, "line", "line")]

CARD_H = 530  # model.svg and attention.svg sit side by side, so they share a height


# ------------------------------------------------------------------ helpers
def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def doc(w, h, title, body, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, {'"': '&quot;'})}">
<title>{escape(title)}</title>
<style>
text{{font-family:{SANS}}}
.mono{{font-family:{MONO};white-space:pre}}
.serif{{font-family:{SERIF}}}
.halo{{transform-box:fill-box;transform-origin:center}}
@keyframes pulse{{0%{{opacity:0;transform:scale(.5)}}12%{{opacity:1;transform:scale(1)}}45%,100%{{opacity:0;transform:scale(1.5)}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes flow{{to{{stroke-dashoffset:-28}}}}
@keyframes breathe{{50%{{opacity:.6}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.sig{{display:none}}}}
</style>
{body}
</svg>
"""


def card(w, h, rx=18):
    return (f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
            f'<circle cx="12" cy="12" r="1" fill="{LINE}"/></pattern>\n'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="{BG}"/>\n'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#dots)" opacity=".7"/>\n'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{LINE}"/>')


def radial(id_, color, a=0.9):
    return (f'<radialGradient id="{id_}"><stop offset="0" stop-color="{color}" stop-opacity="{a}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def mono(x, y, s, size, fill, anchor="start", extra=""):
    """Monospace text forced to exactly len(s) * CW * size wide."""
    return (f'<text class="mono" x="{n(x)}" y="{n(y)}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'textLength="{n(len(s) * CW * size)}" lengthAdjust="spacing" xml:space="preserve"{extra}>{escape(s)}</text>')


def signal(pts, T, t0, dt, color, trail=30):
    """Glowing dot + comet trail on polyline pts: at pts[k] when t = t0 + k*dt, repeating every T s."""
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    P, t1 = cum[-1], t0 + (len(pts) - 1) * dt
    assert 0 < t0 and t1 + 0.3 < T
    kt = [0, t0] + [t0 + k * dt for k in range(1, len(pts))] + [T]
    fr = [0, 0] + [c / P for c in cum[1:]] + [1]
    kts = ";".join(f"{t / T:.4f}" for t in kt)
    ot = ";".join(f"{t / T:.4f}" for t in [0, t0, t0 + 0.1, t1 - 0.05, t1 + 0.25, T])
    d = "M" + " L".join(f"{n(x)},{n(y)}" for x, y in pts)
    return f"""<g class="sig" opacity="0">
<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{ot}" dur="{T}s" repeatCount="indefinite"/>
<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" opacity=".8" stroke-dasharray="{trail} {P + trail + 10:.0f}" stroke-dashoffset="{trail}">
<animate attributeName="stroke-dashoffset" values="{';'.join(n(trail - f * P) for f in fr)}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/></path>
<g><circle r="8" fill="url(#sigglow)"/><circle r="2.4" fill="#F0FDFF"/>
<animateMotion path="{d}" keyPoints="{';'.join(f'{f:.4f}' for f in fr)}" keyTimes="{kts}" calcMode="linear" dur="{T}s" repeatCount="indefinite"/></g>
</g>"""


def halo(x, y, r, grad, delay, T, strength):
    return (f'<g opacity="{n(strength)}"><circle class="halo" cx="{n(x)}" cy="{n(y)}" r="{r}" fill="url(#{grad})" '
            f'opacity="0" style="animation:pulse {T}s ease-out {n(delay)}s infinite both"/></g>')


def column(x, count, spacing, cy):
    return [(x, cy + (j - (count - 1) / 2) * spacing) for j in range(count)]


def edges(layers, op=".55"):
    out = [f'<g stroke="{EDGE}" stroke-width=".9" opacity="{op}">']
    for a, b in zip(layers, layers[1:]):
        for (x1, y1) in a:
            for (x2, y2) in b:
                out.append(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"/>')
    out.append("</g>")
    return "\n".join(out)


def routes(rng, layers, count):
    return [[rng.choice(layer) for layer in layers] for _ in range(count)]


def typing_clip(id_, x, y, chars, cw, times, dur, height):
    """clipPath that reveals one character per entry in times (SMIL discrete steps, frozen at the end)."""
    widths = ";".join(["0"] + [n((j + 1) * cw + 1) for j in range(chars)])
    kts = ";".join(["0"] + [f"{t / dur:.4f}" for t in times])
    return (f'<clipPath id="{id_}"><rect x="{n(x - 1)}" y="{n(y - height + 4)}" width="{n(chars * cw + 4)}" height="{height}">'
            f'<animate attributeName="width" values="{widths}" keyTimes="{kts}" calcMode="discrete" dur="{n(dur)}s" fill="freeze"/>'
            '</rect></clipPath>')


# ------------------------------------------------------------------ header
def header():
    W, H, T, t0, dt, cy = 1000, 300, 4.0, 0.5, 0.5, 140
    rng = random.Random(7)
    colors = [CYAN, BLUE, VIOLET, PINK]
    xs = (128, 208, 288, 368)
    layers = [column(xs[0], 5, 40, cy), column(xs[1], 7, 28, cy), column(xs[2], 7, 28, cy), column(xs[3], 3, 44, cy)]
    defs = [radial("sigglow", CYAN), radial("bgc", CYAN, .12), radial("bgv", VIOLET, .12)]
    defs += [radial(f"h{i}", c, .85) for i, c in enumerate(colors)]
    defs.append('<linearGradient id="ng" x1="0" x2="1"><stop offset="0" stop-color="#22D3EE"/>'
                '<stop offset=".5" stop-color="#A78BFA"/><stop offset="1" stop-color="#F472B6"/></linearGradient>')
    defs.append('<filter id="blur" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>')
    b = ["<defs>" + "\n".join(defs) + "</defs>", card(W, H),
         f'<circle cx="230" cy="{cy}" r="190" fill="url(#bgc)"/><circle cx="700" cy="{cy}" r="280" fill="url(#bgv)"/>',
         edges(layers)]
    for x, cap in zip(xs, ("input", "hidden", "hidden", "output")):
        b.append(mono(x, 34, cap, 10.5, DIM, "middle"))
    for (x, y), word in zip(layers[0], HEADER_INPUTS):
        b.append(mono(x - 14, y + 4, word, 11.5, MUTED, "end"))
    for (x, y) in layers[3]:
        b.append(f'<path d="M{x},{n(y)} C388,{n(y)} 388,{cy} 404,{cy}" fill="none" stroke="{VIOLET}" stroke-width="1.4" opacity=".6"/>')
    b.append(f'<line x1="404" y1="{cy}" x2="420" y2="{cy}" stroke="{PINK}" stroke-width="1.6" opacity=".8"/>'
             f'<path d="M420,{cy - 6} L430,{cy} L420,{cy + 6} Z" fill="{PINK}"/>')
    for li, (layer, col) in enumerate(zip(layers, colors)):
        for (x, y) in layer:
            s = rng.uniform(.35, 1)
            b.append(halo(x, y, 14, f"h{li}", t0 + li * dt - .48 + rng.uniform(-.05, .05), T, s))
            b.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="6" fill="{BG}" stroke="{col}" stroke-width="1.5"/>'
                     f'<circle cx="{n(x)}" cy="{n(y)}" r="2.6" fill="{col}" opacity="{n(.35 + .65 * s)}"/>')
    for i, r in enumerate(routes(rng, layers, 8)):
        b.append(signal(r, T, t0 + rng.uniform(-.06, .06), dt, CYAN if i % 2 else VIOLET, trail=24))
    # the useful part: who this is
    tx = 446
    b.append(mono(tx, 92, "hi there, I'm", 16, MUTED))
    name = f'x="{tx - 4}" y="160" font-size="66" font-weight="800" letter-spacing="-1.5" fill="url(#ng)"'
    b.append(f'<text {name} filter="url(#blur)" opacity=".2" style="animation:nameglow {T}s ease-in-out infinite">Dhruv Gupta</text>')
    b.append(f'<text {name}>Dhruv Gupta</text>')
    b.append(mono(tx, 200, HEADER_ROLE, 15, SOFT))
    size, start, step, y = 15, 2.3, 0.04, 240
    cw, x0 = CW * size, tx + 2 * CW * size
    times = [start + k * step for k in range(len(HEADER_TAGLINE))]
    dur = times[-1] + 0.1
    b.append(typing_clip("type", x0, y, len(HEADER_TAGLINE), cw, times, dur, 22))
    b.append(mono(tx, y, ">", size, CYAN))
    b.append(f'<g clip-path="url(#type)">{mono(x0, y, HEADER_TAGLINE, size, TXT)}</g>')
    xs_cursor = ";".join([n(x0)] + [n(x0 + (k + 1) * cw) for k in range(len(times))])
    kts = ";".join(["0"] + [f"{t / dur:.4f}" for t in times])
    b.append(f'<rect x="{n(x0 + len(HEADER_TAGLINE) * cw + 1)}" y="{y - 13}" width="8" height="16" fill="{CYAN}" opacity=".85" '
             f'style="animation:blink 1.1s linear {n(dur)}s infinite">'
             f'<animate attributeName="x" values="{xs_cursor}" keyTimes="{kts}" calcMode="discrete" dur="{n(dur)}s" fill="freeze"/></rect>')
    b.append(f'<text class="serif" x="32" y="282" font-size="12.5" font-style="italic" fill="{DIM}">'
             'Fig. 1. Forward pass of a curious mind: inputs in, understanding out.</text>')
    status = "model.train()  # always learning"
    b.append(f'<circle cx="{n(968 - len(status) * CW * 11.5 - 12)}" cy="278" r="4" fill="{OUTC}" '
             'style="animation:breathe 2s ease-in-out infinite"/>')
    b.append(mono(968, 282, status, 11.5, DIM, "end"))
    css = "@keyframes nameglow{0%,40%{opacity:.15}54%{opacity:.85}75%,100%{opacity:.15}}"
    alt = (f"Dhruv Gupta: {HEADER_ROLE}. {HEADER_TAGLINE}. Beside the name, a small animated neural network "
           "passes signals from its inputs to the name.")
    return doc(W, H, alt, "\n".join(b), css)


# ------------------------------------------------------------------ code card (left half)
TOKEN = re.compile(r"\{(\w+):([^}]*)\}")


def plain(line):
    return TOKEN.sub(lambda m: m.group(2), line)


def code_card():
    src = "\n".join(plain(l) for l in CODE)
    ast.parse(src)  # the card must show valid Python
    W, H, size, lh, top = 500, CARD_H, 15, 24, 76
    cw, gx, cx0 = CW * size, 34, 50
    assert top + (len(CODE) - 1) * lh + 46 <= H, "code does not fit the card"
    assert max(cx0 + len(plain(l)) * cw for l in CODE) <= W - 16, "a code line is too wide"
    start, step, pause = 0.4, 0.011, 0.1
    t, events, band, clips, lines = start, [(0, cx0, top)], [], [], []
    for i, raw in enumerate(CODE):
        y = top + i * lh
        lines.append(mono(gx, y, str(i + 1), 12, DIM, "end"))
        if not raw:
            continue
        ind = len(raw) - len(raw.lstrip(" "))
        body, x = raw[ind:], cx0 + ind * cw
        k = len(plain(body))
        times = [t + j * step for j in range(k)]
        events.append((t - .05, x, y))
        events += [(tt, x + (j + 1) * cw, y) for j, tt in enumerate(times)]
        band.append((t - .05, y))
        clips.append((i, x, y, k, times))
        spans, pos = [], 0
        for m in TOKEN.finditer(body):
            spans.append(escape(body[pos:m.start()]))
            spans.append(f'<tspan class="{m.group(1)}">{escape(m.group(2))}</tspan>')
            pos = m.end()
        spans.append(escape(body[pos:]))
        lines.append(f'<g clip-path="url(#l{i})"><text class="mono" x="{n(x)}" y="{y}" font-size="{size}" fill="{TXT}" '
                     f'textLength="{n(k * cw)}" lengthAdjust="spacing" xml:space="preserve">{"".join(spans)}</text></g>')
        t = times[-1] + step + pause
    dur = t + .1
    kt = lambda tt: f"{tt / dur:.4f}"
    defs = [f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>']
    defs += [typing_clip(f"l{i}", x, y, k, cw, times, dur, lh) for i, x, y, k, times in clips]
    last_x, last_y = events[-1][1:]
    b = ["<defs>" + "\n".join(defs) + "</defs>",
         f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>',
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="44" fill="{PANEL}"/><line x1="0" y1="44.5" x2="{W}" y2="44.5" stroke="{LINE}"/>',
         f'<rect x="0" y="{band[-1][1] - 17}" width="{W}" height="{lh}" fill="#FFFFFF" opacity=".035">'
         f'<animate attributeName="y" values="{";".join(str(y - 17) for _, y in band)}" '
         f'keyTimes="{";".join(["0"] + [kt(tt) for tt, _ in band[1:]])}" calcMode="discrete" dur="{n(dur)}s" fill="freeze"/></rect>',
         f'<rect y="{H - 28}" width="{W}" height="28" fill="{PANEL}"/><line x1="0" y1="{H - 28.5}" x2="{W}" y2="{H - 28.5}" stroke="{LINE}"/>',
         "</g>",
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{LINE}"/>',
         '<circle cx="22" cy="22" r="5.5" fill="#FF5F57"/><circle cx="40" cy="22" r="5.5" fill="#FEBC2E"/><circle cx="58" cy="22" r="5.5" fill="#28C840"/>',
         f'<rect x="80" y="8" width="118" height="37" fill="{BG}"/><rect x="80" y="8" width="118" height="2" fill="{CYAN}"/>',
         f'<circle cx="96" cy="28" r="4" fill="{NORM}"/>', mono(108, 32, "dhruv.py", 13, TXT),
         mono(W - 18, 31, "PyTorch", 12, DIM, "end"),
         *lines,
         f'<rect x="{n(last_x)}" y="{last_y - 13}" width="2" height="17" fill="{CYAN}" style="animation:blink 1.1s linear {n(dur)}s infinite">'
         f'<animate attributeName="x" values="{";".join(n(x) for _, x, _ in events)}" keyTimes="{";".join(kt(tt) for tt, _, _ in events)}" calcMode="discrete" dur="{n(dur)}s" fill="freeze"/>'
         f'<animate attributeName="y" values="{";".join(str(y - 13) for _, _, y in events)}" keyTimes="{";".join(kt(tt) for tt, _, _ in events)}" calcMode="discrete" dur="{n(dur)}s" fill="freeze"/></rect>',
         f'<circle cx="20" cy="{H - 14}" r="4" fill="{OUTC}"/>', mono(30, H - 10, "main", 12, MUTED),
         mono(W - 18, H - 10, f"Ln {len(CODE)}, Col {len(plain(CODE[-1])) + 1}   UTF-8", 12, DIM, "end")]
    css = (".kw{fill:#F472B6}.cl{fill:#FDE68A}.fn{fill:#7DD3FC}.st{fill:#86EFAC}.dc{fill:#86EFAC;font-style:italic}"
           ".cm{fill:#64748B;font-style:italic}.sf{fill:#FDBA74}")
    return doc(W, H, "dhruv.py, a PyTorch module describing Dhruv:\n" + src, "\n".join(b), css)


# ------------------------------------------------------------------ focus card (right half)
def attention():
    assert abs(sum(w for *_, w in FOCUS) - 1) < 1e-9, "attention weights must sum to 1"
    W, H, pitch, y0 = 500, CARD_H, 84, 100
    assert y0 + (len(FOCUS) - 1) * pitch + 67 <= H - 20, "focus rows do not fit the card"
    b = ['<defs><linearGradient id="bar" x1="0" x2="1">'
         f'<stop offset="0" stop-color="{ATT}"/><stop offset="1" stop-color="{PINK}"/></linearGradient></defs>', card(W, H, 16),
         mono(26, 44, 'attn(q="dhruv", k=focus)', 14, ATT),
         mono(474, 44, "Σ = 1.00", 12, DIM, "end"),
         f'<text x="26" y="70" font-size="14" fill="{MUTED}">where my attention goes right now</text>']
    for r, (tag, col, label, w) in enumerate(FOCUS):
        y, d = y0 + r * pitch, .3 + r * .15
        b.append(f'<rect x="26" y="{y}" width="86" height="22" rx="11" fill="{col}" opacity=".15"/>')
        b.append(mono(69, y + 15, tag, 12, col, "middle"))
        b.append(mono(474, y + 17, f"{w:.2f}", 17, col, "end", f' style="animation:fade .6s ease {n(d + .6)}s both"'))
        b.append(f'<text x="26" y="{y + 48}" font-size="17" fill="{TXT}">{escape(label)}</text>')
        b.append(f'<rect x="26" y="{y + 60}" width="448" height="7" rx="3.5" fill="{LINE}"/>')
        b.append(f'<rect x="26" y="{y + 60}" width="{n(448 * w / .4)}" height="7" rx="3.5" fill="url(#bar)" '
                 f'style="transform-box:fill-box;transform-origin:left;animation:grow 1.2s cubic-bezier(.2,.8,.2,1) {n(d)}s both"/>')
    css = "@keyframes grow{from{transform:scaleX(0)}}@keyframes fade{from{opacity:0}}"
    alt = "What Dhruv is focused on, as attention weights: " + "; ".join(f"{t} {l} {w:.2f}" for t, _, l, w in FOCUS)
    return doc(W, H, alt, "\n".join(b), css)


# ------------------------------------------------------------------ tech stack (rows = layers, flowing down)
def logo(name):
    data = (LOGOS / f"{name}-original.svg").read_bytes()
    assert data.lstrip().startswith(b"<svg") and b"<script" not in data.lower() and b'href="http' not in data
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode()


def stack():
    W, H, T, t0, dt, pitch, grid0, gap = 1000, 352, 5.0, .4, .7, 82, 250, 148
    rng = random.Random(3)
    layers = []
    for r, (_, _, items) in enumerate(STACK):
        offset = (5 - len(items)) * gap / 2  # centre shorter rows on the 5-slot grid
        layers.append([(grid0 + offset + j * gap, 52 + r * pitch) for j in range(len(items))])
    for row, (_, _, items) in zip(layers, STACK):  # label must end before the next disc (or the card edge)
        for j, ((x, _), (_, label)) in enumerate(zip(row, items)):
            limit = W - 20 if j == len(row) - 1 else x + gap - 26
            assert x + 34 + len(label) * CW * 12.5 <= limit, label
    defs = [radial("sigglow", CYAN)] + [radial(f"h{i}", c, .6) for i, (_, c, _) in enumerate(STACK)]
    b = ["<defs>" + "\n".join(defs) + "</defs>", card(W, H), edges(layers, ".5")]
    for i, r in enumerate(routes(rng, layers, 7)):
        b.append(signal(r, T, t0 + rng.uniform(-.06, .06), dt, (CYAN, VIOLET, PINK)[i % 3]))
    for li, (row, (title, col, items)) in enumerate(zip(layers, STACK)):
        b.append(mono(36, row[0][1] + 5, title, 14, col))
        for (cx, cy), (key, label) in zip(row, items):
            b.append(halo(cx, cy, 40, f"h{li}", t0 + li * dt - .6 + rng.uniform(-.05, .05), T, rng.uniform(.5, 1)))
            b.append(f'<circle cx="{n(cx)}" cy="{cy}" r="26" fill="#F1F5F9" stroke="{col}" stroke-width="2.5"/>')
            b.append(f'<image x="{n(cx - 16)}" y="{cy - 16}" width="32" height="32" href="{logo(key)}"/>')
            b.append(mono(cx + 34, cy + 5, label, 12.5, SOFT, "start",
                          f' stroke="{BG}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'))
    alt = "Tech stack as layers of a network. " + " ".join(
        f"{title.capitalize()}: {', '.join(l for _, l in items)}." for title, _, items in STACK)
    return doc(W, H, alt, "\n".join(b))


# ------------------------------------------------------------------ section banners
def banner(num, title, sub, formula, col, top, bottom):
    W = 1000

    def seg(x1, y1, x2, y2):
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{EDGE}" stroke-width="2"/>'
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="2" stroke-dasharray="4 10" '
                'style="animation:flow 1.4s linear infinite"/>')

    def head(x, y):
        return f'<path d="M{x - 6},{y} L{x + 6},{y} L{x},{y + 8} Z" fill="{col}"/>'

    if top == "merge":  # two cards above join into this block
        b, bt = [seg(250, 0, 250, 10), seg(750, 0, 750, 10), seg(250, 10, 500, 10), seg(750, 10, 500, 10),
                 seg(500, 10, 500, 18), head(500, 18)], 30
    else:
        b, bt = [seg(500, 0, 500, 12), head(500, 12)], 24
    bb = bt + 50
    b += [f'<rect x="300" y="{bt}" width="400" height="50" rx="12" fill="{BG}"/>',  # solid: keeps contrast on light GitHub
          f'<rect x="300" y="{bt}" width="400" height="50" rx="12" fill="{col}" fill-opacity=".09" stroke="{col}" stroke-width="1.5"/>',
          f'<rect x="296" y="{bt - 4}" width="408" height="58" rx="15" fill="none" stroke="{col}" opacity="0" '
          'style="animation:breathe 3s ease-in-out infinite"/>',
          f'<text x="500" y="{bt + 22}" font-size="20" font-weight="700" fill="{col}" text-anchor="middle">{escape(title)}</text>',
          f'<text x="500" y="{bt + 40}" font-size="13.5" fill="{MUTED}" text-anchor="middle">{escape(sub)}</text>',
          mono(282, bt + 30, f"layer {num}", 14, DIM, "end"),
          f'<text class="mono" x="718" y="{bt + 30}" font-size="14" fill="{DIM}">{escape(formula)}</text>']
    if bottom == "fork":  # splits into the two side-by-side cards below
        b += [seg(500, bb, 500, bb + 10), seg(500, bb + 10, 250, bb + 10), seg(500, bb + 10, 750, bb + 10),
              seg(250, bb + 10, 250, bb + 24), seg(750, bb + 10, 750, bb + 24), head(250, bb + 24), head(750, bb + 24)]
        H = bb + 32
    else:
        b += [seg(500, bb, 500, bb + 12), head(500, bb + 12)]
        H = bb + 20
    return doc(W, H, f"Layer {num}, {title}: {sub}", "\n".join(b))


if __name__ == "__main__":
    files = {"header.svg": header(), "model.svg": code_card(), "attention.svg": attention(), "stack.svg": stack()}
    for num, slug, title, sub, formula, col, top, bottom in BANNERS:
        files[f"layer-{num}-{slug}.svg"] = banner(num, title, sub, formula, col, top, bottom)
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("layer-*.svg"):  # banner names change with BANNERS; drop stale ones
        if old.name not in files:
            old.unlink()
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"{name:26} {len(svg.encode()):>7} bytes")
