"""Generate line-drawing research figures for lukas-kuhn.github.io.

Usage: python3 images/figures/generate.py .   (run from the repo root)
Writes images/figures/<name>.svg and swaps them inline into index.html.
"""
import math, random, re, sys, os

ROOT = sys.argv[1]
OUT = os.path.join(ROOT, "images", "figures")

W, H = 330, 190


# ── helpers ──────────────────────────────────────────────────────────────
def svg(name, title, body, extra_defs=""):
    return f'''<svg class="fig" viewBox="0 0 {W} {H}" role="img" aria-labelledby="{name}-fig-title">
  <title id="{name}-fig-title">{title}</title>
{body}
  <defs>
    <marker id="{name}-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M1 1 L9 5 L1 9" fill="none" stroke="currentColor" stroke-width="1.6"/>
    </marker>
    <pattern id="{name}-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="5" stroke="currentColor" stroke-width="1" opacity=".6"/>
    </pattern>{extra_defs}
  </defs>
</svg>'''


def arrows(name, *paths, cls="ink"):
    p = "\n    ".join(f'<path d="{d}"/>' for d in paths)
    return f'  <g class="{cls}" marker-end="url(#{name}-arrow)">\n    {p}\n  </g>'


def encoder(x, yc, w=46, hin=82, hout=46, label="f", sub="θ", hatch=None):
    pts = f"{x},{yc-hin/2} {x+w},{yc-hout/2} {x+w},{yc+hout/2} {x},{yc+hin/2}"
    fill = f' style="fill:url(#{hatch}-hatch)"' if hatch else ""
    poly = f'  <polygon class="ink bg" points="{pts}"/>\n'
    if hatch:
        poly += f'  <polygon class="ink" points="{pts}"{fill}/>\n'
    s = f'<tspan class="fig-sub" dx="1" dy="4">{sub}</tspan>' if sub else ""
    fs = "fig-math" if hin > 60 else "fig-math sm"
    return poly + f'  <text class="{fs}" x="{x+w/2}" y="{yc+ (7 if hin>60 else 5)}" text-anchor="middle">{label}{s}</text>'


def gaussian(cx, cy, radii=(22, 42, 60), n=34, seed=7, spread=21):
    rnd = random.Random(seed)
    pts = []
    lim = (max(radii) * 0.62 / spread) ** 2
    while len(pts) < n:
        x, y = rnd.gauss(0, 1), rnd.gauss(0, 1)
        if x * x + y * y > min(5.5, lim):
            continue
        pts.append((cx + x * spread, cy + y * spread))
    circ = "\n    ".join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for r in radii)
    dots = "\n    ".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2"/>' for x, y in pts)
    return (f'  <g class="ink thin dash">\n    {circ}\n  </g>\n'
            f'  <g class="cloud">\n    {dots}\n  </g>')


def emb(x, y, r=5, hollow=False):
    return f'  <circle class="{"emb hollow" if hollow else "emb"}" cx="{x}" cy="{y}" r="{r}"/>'


def photo(x, y, w, h, sun=(0.72, 0.28), sr=None):
    sr = sr or h * 0.11
    sx, sy = x + w * sun[0], y + h * sun[1]
    return (f'  <g class="ink">\n'
            f'    <rect class="bg" x="{x}" y="{y}" width="{w}" height="{h}"/>\n'
            f'    <path d="M{x} {y+h*.8:.1f} L{x+w*.22:.1f} {y+h*.52:.1f} L{x+w*.42:.1f} {y+h*.7:.1f} '
            f'L{x+w*.66:.1f} {y+h*.38:.1f} L{x+w} {y+h*.74:.1f}"/>\n'
            f'    <circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}"/>\n'
            f'  </g>')


def textbox(x, y, w, h, lines=(0.85, 0.65, 0.78)):
    step = h / (len(lines) + 1)
    ls = "\n    ".join(
        f'<path d="M{x+8} {y+step*(i+1):.1f} H{x+8+(w-16)*f:.1f}"/>' for i, f in enumerate(lines))
    return (f'  <g class="ink">\n    <rect class="bg" x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>\n'
            f'  </g>\n  <g class="ink textline">\n    {ls}\n  </g>')


def label(x, y, s, cls="fig-label", anchor="middle"):
    return f'  <text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>'


def box(x, y, w, h, text, rx=6, cls="fig-sc"):
    return (f'  <rect class="ink bg" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>\n'
            + label(x + w / 2, y + h / 2 + 4.5, text, cls))


# ── figures ──────────────────────────────────────────────────────────────
FIGS = {}


def fig(name, img, title):
    def deco(fn):
        FIGS[name] = (img, title, fn)
        return fn
    return deco


@fig("levjepa", "images/levjepa.png",
     "Two clips cropped from a video pass through one shared encoder; their embeddings are pulled together inside an isotropic Gaussian.")
def levjepa(n):
    def strip(x, y, ball_r, ball_y, x0, step):
        Ws, Hs, fw, fh, gap = 96, 50, 26, 30, 4
        fy = y + 10
        s = [f'<rect class="bg" x="{x}" y="{y}" width="{Ws}" height="{Hs}"/>']
        for i in range(8):
            hx = x + 5 + i * 11.6
            s.append(f'<rect class="hole" x="{hx:.1f}" y="{y+3}" width="5" height="4" rx="1"/>')
            s.append(f'<rect class="hole" x="{hx:.1f}" y="{y+Hs-7}" width="5" height="4" rx="1"/>')
        for k in range(3):
            fx = x + 5 + k * (fw + gap)
            s.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}"/>')
            s.append(f'<path d="M{fx} {fy+fh-6} H{fx+fw}"/>')
            bx = fx + x0 + k * step
            if k:
                s.append(f'<circle class="ghost" cx="{bx-step:.1f}" cy="{fy+ball_y}" r="{ball_r}"/>')
            s.append(f'<circle class="solid" cx="{bx:.1f}" cy="{fy+ball_y}" r="{ball_r}"/>')
        return "\n    ".join(s)

    cx, cy = 258, 92
    return "\n".join([
        f'  <g class="ink">\n    {strip(4, 26, 4, 18, 7, 6)}\n    {strip(4, 112, 6, 16, 6, 7)}\n  </g>',
        arrows(n, "M10 176 H96", cls="ink thin-solid"),
        label(104, 180, "t", anchor="start"),
        arrows(n, "M102 51 C 116 51, 120 70, 130 76", "M102 137 C 116 137, 120 120, 130 114"),
        encoder(134, 95),
        gaussian(cx, cy),
        arrows(n, "M182 86 C 212 80, 227 78, 244 82", "M182 106 C 212 110, 232 108, 260 101"),
        f'  <path class="ink pull" d="M251 83 L 265 99"/>',
        emb(249, 81), emb(267, 101),
        label(cx, 180, "𝒩(0, I)"),
    ])


@fig("levljepa", "images/levljepa.png",
     "An image and a caption are encoded separately; each embedding predicts the other modality across a stop-gradient, and each modality is regularised towards its own Gaussian.")
def levljepa(n):
    return "\n".join([
        photo(6, 20, 76, 56),
        textbox(6, 114, 76, 56),
        arrows(n, "M86 48 H104", "M86 142 H104"),
        encoder(108, 48, w=40, hin=60, hout=36, sub="v"),
        encoder(108, 142, w=40, hin=60, hout=36, sub="t"),
        gaussian(200, 48, radii=(14, 28), n=16, seed=3, spread=11),
        gaussian(200, 142, radii=(14, 28), n=16, seed=5, spread=11),
        arrows(n, "M150 48 C 165 48, 175 44, 188 44", "M150 142 C 165 142, 175 146, 188 146"),
        arrows(n, "M204 44 C 300 48, 300 142, 206 146", "M204 140 C 254 132, 254 58, 206 50", cls="ink pred"),
        emb(196, 44), emb(196, 146),
        '  <circle class="ink bg" cx="276" cy="95" r="11"/>',
        label(276, 101, "p", cls="fig-label"),
        '  <circle class="ink bg" cx="240" cy="95" r="11"/>',
        label(240, 101, "p", cls="fig-label"),
    ])


@fig("nova", "images/nova.png",
     "Two augmented views of an image are encoded and predict the embedding of a frozen text encoder, inside an isotropic Gaussian.")
def nova(n):
    return "\n".join([
        photo(6, 14, 64, 44),
        photo(6, 70, 64, 44, sun=(0.5, 0.35), sr=8),
        textbox(6, 134, 64, 40),
        arrows(n, "M74 36 C 86 36, 90 50, 98 54", "M74 92 C 86 92, 90 78, 98 74", "M74 154 H98"),
        encoder(102, 64, w=42, hin=70, hout=40),
        encoder(102, 154, w=42, hin=40, hout=26, label="g", sub="", hatch=n),
        gaussian(250, 98, radii=(22, 40, 56), seed=11),
        arrows(n, "M148 58 C 190 50, 214 72, 232 82", "M148 70 C 190 70, 214 104, 238 112",
               "M148 154 C 200 154, 240 130, 258 106"),
        '  <path class="ink pull" d="M240 86 L 255 98 M245 110 L 256 103"/>',
        emb(237, 84), emb(242, 113), emb(261, 100, r=6, hollow=True),
        label(250, 182, "𝒩(0, I)"),
    ])


@fig("lvlmva", "images/lvlmva.png",
     "A domain expert's knowledge is translated by a large vision-language model into feedback that moves a small task model's attention off a spurious feature.")
def lvlmva(n):
    return "\n".join([
        # expert
        '  <g class="ink">\n    <circle class="bg" cx="34" cy="96" r="11"/>\n'
        '    <path class="bg" d="M14 136 C 14 116, 54 116, 54 136 Z"/>\n  </g>',
        # speech bubble
        '  <g class="ink">\n    <path class="bg" d="M20 26 H92 Q98 26 98 32 V58 Q98 64 92 64 H46 L36 76 L38 64 H20 Q14 64 14 58 V32 Q14 26 20 26 Z"/>\n  </g>',
        '  <g class="ink textline">\n    <path d="M24 38 H86 M24 47 H76 M24 56 H64"/>\n  </g>',
        arrows(n, "M102 46 C 114 46, 120 62, 122 74"),
        box(112, 76, 64, 40, "LVLM", rx=8),
        arrows(n, "M180 96 H250"),
        label(214, 88, "feedback", cls="fig-sc sm"),
        encoder(256, 96, w=38, hin=54, hout=32, label="f", sub=""),
        # input image with object and spurious tag
        '  <g class="ink">\n    <rect class="bg" x="228" y="136" width="92" height="50"/>\n'
        "    <path d=\"M246 176 C 252 158, 274 154, 284 166 L 296 162 L 290 172 C 280 182, 258 184, 246 176 Z\"/>\n"
        '    <circle cx="282" cy="163" r="1.6" class="solid"/>\n'
        '    <rect x="298" y="141" width="16" height="12" style="fill:url(#lvlmva-hatch)"/>\n'
        '    <path class="cross" d="M294 138 L 318 156 M318 138 L 294 156"/>\n'
        '    <ellipse class="dash" cx="268" cy="169" rx="30" ry="15"/>\n  </g>',
        arrows(n, "M275 132 V114"),
    ])


@fig("asm", "images/asm.png",
     "Shortcut tokens in a vision transformer are found without supervision, named by a multimodal LLM, and masked out.")
def asm(n):
    def grid(x0, y0, masked):
        c = 22
        s = [f'<rect class="bg" x="{x0}" y="{y0}" width="{4*c}" height="{4*c}"/>']
        for i in range(1, 4):
            s.append(f'<path class="thin" d="M{x0+i*c} {y0} V{y0+4*c} M{x0} {y0+i*c} H{x0+4*c}"/>')
        # object (bird-ish)
        s.append(f'<path d="M{x0+20} {y0+58} C {x0+26} {y0+36}, {x0+52} {y0+32}, {x0+62} {y0+48} '
                 f'L {x0+74} {y0+44} L {x0+68} {y0+54} C {x0+58} {y0+66}, {x0+32} {y0+70}, {x0+20} {y0+58} Z"/>')
        s.append(f'<circle class="solid" cx="{x0+60}" cy="{y0+45}" r="1.6"/>')
        tx, ty = x0 + 3 * c, y0
        if masked:
            s.append(f'<rect class="solid faint" x="{tx}" y="{ty}" width="{c}" height="{c}"/>')
        else:
            s.append(f'<rect x="{tx+4}" y="{ty+5}" width="{c-8}" height="{c-10}" style="fill:url(#asm-hatch)"/>')
            s.append(f'<circle class="dash" cx="{tx+c/2}" cy="{ty+c/2}" r="17"/>')
        return "\n    ".join(s)

    return "\n".join([
        f'  <g class="ink">\n    {grid(8, 50, False)}\n  </g>',
        arrows(n, "M110 94 H130"),
        box(132, 74, 66, 40, "MLLM", rx=8),
        arrows(n, "M200 94 H222"),
        f'  <g class="ink">\n    {grid(232, 50, True)}\n  </g>',
        label(52, 166, "detect", cls="fig-sc"),
        label(276, 166, "mitigate", cls="fig-sc"),
    ])


@fig("nas", "images/realignmethod.png",
     "Evolutionary architecture search for brain alignment yields networks whose layers map onto the visual hierarchy V1, V2, V4, IT.")
def nas(n):
    # evolution tree
    gens = [[(14, 100)], [(40, 68), (40, 100), (40, 132)],
            [(66, 52), (66, 80), (66, 112), (66, 144)]]
    edges = [((14, 100), (40, 68)), ((14, 100), (40, 100)), ((14, 100), (40, 132)),
             ((40, 68), (66, 52)), ((40, 68), (66, 80)), ((40, 132), (66, 112)), ((40, 132), (66, 144))]
    best = [((14, 100), (40, 68)), ((40, 68), (66, 80))]
    e = "\n    ".join(f'<path class="{"" if (a,b) in best else "thin"}" d="M{a[0]} {a[1]} L{b[0]} {b[1]}"/>'
                      for a, b in edges)
    nodes = "\n    ".join(
        f'<circle class="{"solid" if (x,y) in [(14,100),(40,68),(66,80)] else "bg"}" cx="{x}" cy="{y}" r="4"/>'
        for g in gens for (x, y) in g)
    layers, areas = [], ["V1", "V2", "V4", "IT"]
    ys = [150, 116, 82, 48]
    for i, y in enumerate(ys):
        w = 66 - i * 10
        x = 136 - w / 2 + 20
        layers.append(f'<path class="bg" d="M{x} {y} h{w} l8 -8 h-{w} z"/>'
                      f'<rect class="bg" x="{x}" y="{y}" width="{w}" height="14"/>'
                      f'<path class="bg" d="M{x+w} {y} l8 -8 v14 l-8 8 z"/>')
    links = "\n    ".join(f'<path d="M{136 + (66 - i*10)/2 + 20 + 12:.0f} {y+6} H250"/>' for i, y in enumerate(ys))
    return "\n".join([
        f'  <g class="ink">\n    {e}\n    {nodes}\n  </g>',
        arrows(n, "M78 80 C 96 80, 100 96, 112 100"),
        f'  <g class="ink">\n    ' + "\n    ".join(layers) + '\n  </g>',
        f'  <g class="ink thin dash">\n    {links}\n  </g>',
        "\n".join(label(262, y + 11, a, cls="fig-sc", anchor="start") for a, y in zip(areas, ys)),
        arrows(n, "M310 164 V40", cls="ink thin-solid"),
    ])


@fig("auditor", "images/modelauditorworkflow.png",
     "A team of agents probes a clinical image model and writes a report on how its performance is likely to degrade in deployment.")
def auditor(n):
    ribs = "\n    ".join(
        f'<path d="M40 {y} C {30} {y-4}, {20} {y+2}, {16} {y+10}"/><path d="M44 {y} C {54} {y-4}, {64} {y+2}, {68} {y+10}"/>'
        for y in (66, 82, 98, 114))
    return "\n".join([
        f'  <g class="ink">\n    <rect class="bg" x="6" y="48" width="76" height="92" rx="4"/>\n'
        f'    <path d="M42 54 V134"/>\n  </g>',
        f'  <g class="ink thin">\n    {ribs}\n  </g>',
        arrows(n, "M86 94 H100"),
        encoder(104, 94, w=36, hin=56, hout=34, label="f", sub=""),
        arrows(n, "M144 94 H160"),
        # agents
        '  <g class="ink">\n    <path class="thin" d="M180 76 L 212 76 L 196 116 Z"/>\n'
        '    <rect class="bg" x="169" y="67" width="22" height="18" rx="4"/><path d="M180 67 V62"/><circle class="solid" cx="180" cy="61" r="2"/><circle class="solid" cx="175.5" cy="75" r="2"/><circle class="solid" cx="184.5" cy="75" r="2"/>\n'
        '    <rect class="bg" x="201" y="67" width="22" height="18" rx="4"/><path d="M212 67 V62"/><circle class="solid" cx="212" cy="61" r="2"/><circle class="solid" cx="207.5" cy="75" r="2"/><circle class="solid" cx="216.5" cy="75" r="2"/>\n'
        '    <rect class="bg" x="185" y="107" width="22" height="18" rx="4"/><path d="M196 107 V102"/><circle class="solid" cx="196" cy="101" r="2"/><circle class="solid" cx="191.5" cy="115" r="2"/><circle class="solid" cx="200.5" cy="115" r="2"/>\n'
        '  </g>',
        arrows(n, "M226 94 H240"),
        # report
        '  <g class="ink">\n    <path class="bg" d="M244 30 H302 L 320 48 V162 H244 Z"/>\n'
        '    <path d="M302 30 V48 H320"/>\n  </g>',
        '  <g class="ink textline">\n    <path class="bold" d="M252 44 H290"/>\n'
        '    <path d="M252 56 H312 M252 66 H306"/>\n    <path d="M252 142 H312 M252 152 H296"/>\n  </g>',
        '  <g class="ink">\n    <path class="thin-solid" d="M254 80 V128 H312"/>\n'
        '    <path d="M258 88 L 272 92 L 286 106 L 304 120"/>\n'
        '    <circle class="solid" cx="258" cy="88" r="2"/><circle class="solid" cx="272" cy="92" r="2"/>\n'
        '    <circle class="solid" cx="286" cy="106" r="2"/><circle class="solid" cx="304" cy="120" r="2"/>\n  </g>',
    ])


@fig("entropy", "images/entropycalibrated.png",
     "A language model samples several answers; their entropy is calibrated into a confidence, which becomes a reinforcement-learning reward.")
def entropy(n):
    samples = [(40, "A"), (70, "A"), (100, "B"), (130, "A")]
    toks = "\n".join(box(90, y - 11, 22, 22, s, rx=4, cls="fig-label") for y, s in samples)
    t = 1 / (1 + math.exp(0))
    sig = " ".join(f"{'M' if i==0 else 'L'}{210+i*2:.1f} {140 - 96/(1+math.exp(-(i*2-50)/9)):.1f}" for i in range(51))
    return "\n".join([
        box(6, 68, 46, 44, "LLM", rx=8),
        arrows(n, *[f"M54 90 C 70 90, 72 {y}, 86 {y}" for y, _ in samples]),
        toks,
        arrows(n, "M118 85 H134"),
        # histogram
        '  <g class="ink">\n    <path class="thin-solid" d="M138 140 H190"/>\n'
        '    <rect class="bg" x="144" y="80" width="16" height="60" style="fill:url(#entropy-hatch)"/>\n'
        '    <rect class="bg" x="168" y="120" width="16" height="20" style="fill:url(#entropy-hatch)"/>\n  </g>',
        label(152, 156, "A", cls="fig-label"), label(176, 156, "B", cls="fig-label"),
        label(164, 66, "H", cls="fig-math sm"),
        arrows(n, "M192 100 H204"),
        # calibration curve
        '  <g class="ink">\n    <path class="thin-solid" d="M210 36 V140 H316"/>\n  </g>',
        f'  <path class="ink" d="{sig}"/>',
        emb(254, 140 - 96 / (1 + math.exp(-(44 - 50) / 9)), r=4),
        label(300, 52, "p", cls="fig-math sm"),
        # reward loop
        arrows(n, "M262 150 C 262 186, 40 186, 30 116", cls="ink dash"),
        label(146, 182, "reward", cls="fig-sc sm"),
    ])


@fig("calibration", "images/beyondcalibration.png",
     "Reliability diagrams: foundation models are underconfident in distribution (accuracy above the diagonal) but well calibrated under distribution shift.")
def calibration(n):
    def panel(x0, y0, accs):
        s, size, k = [], 110, len(accs)
        bw = size / k
        s.append(f'<path class="thin dash" d="M{x0} {y0+size} L{x0+size} {y0}"/>')
        for i, a in enumerate(accs):
            h = a * size
            s.append(f'<rect class="bg" x="{x0+i*bw:.1f}" y="{y0+size-h:.1f}" width="{bw:.1f}" height="{h:.1f}" '
                     f'style="fill:url(#calibration-hatch)"/>')
        s.append(f'<path class="thin-solid" d="M{x0} {y0-4} V{y0+size} H{x0+size+4}"/>')
        return "\n    ".join(s)

    under = [0.32, 0.55, 0.72, 0.86, 0.95, 0.99]
    shift = [0.10, 0.27, 0.43, 0.60, 0.76, 0.93]
    return "\n".join([
        f'  <g class="ink">\n    {panel(16, 34, under)}\n    {panel(200, 34, shift)}\n  </g>',
        arrows(n, "M138 90 C 156 80, 172 80, 188 90"),
        label(71, 170, "in-dist.", cls="fig-sc"),
        label(255, 170, "shift", cls="fig-sc"),
    ])


@fig("scaling", "images/scaling.png",
     "Loss curves of LeVJEPA encoders of increasing size against compute on log axes; their lower envelope forms the compute-optimal power-law frontier above an irreducible loss floor.")
def scaling(n):
    X0, X1, Y0, Y1 = 40, 312, 164, 22          # plot box (y grows downward)
    X = lambda x: X0 + x * (X1 - X0)
    Y = lambda y: Y0 - y * (Y0 - Y1)
    floor = 0.10
    sizes = 5
    curves, env = [], {}
    xs = [i / 200 for i in range(201)]
    for k in range(sizes):
        start, plateau = 0.02 + 0.13 * k, 0.56 - 0.095 * k
        pts = []
        for x in xs:
            if x < start:
                continue
            y = plateau - 0.06 * (x - start) + (0.95 - plateau) * math.exp(-(x - start) / 0.16)
            pts.append((x, y))
            env[x] = min(env.get(x, 9), y)
        curves.append(pts)
    path = lambda pts: " ".join(f"{'M' if i == 0 else 'L'}{X(x):.1f} {Y(y):.1f}" for i, (x, y) in enumerate(pts))
    env_pts = sorted(env.items())
    # tangent points: where each curve is the envelope and about to be overtaken
    marks = []
    for k in range(sizes - 1):
        nxt = curves[k + 1]
        for (x, y) in curves[k]:
            yn = next((yy for xx, yy in nxt if xx == x), None)
            if yn is not None and yn < y:
                marks.append((x, y))
                break
    curve_svg = "\n    ".join(f'<path class="{"" if k == sizes - 1 else "thin-solid"}" d="{path(c)}"/>'
                               for k, c in enumerate(curves))
    dots = "\n".join(emb(f"{X(x):.1f}", f"{Y(y):.1f}", r=3.6) for x, y in marks)
    return "\n".join([
        f'  <g class="ink thin dash">\n    <path d="M{X0} {Y(floor):.1f} H{X1}"/>\n  </g>',
        f'  <g class="ink">\n    {curve_svg}\n  </g>',
        f'  <path class="ink pull" d="{path(env_pts)}"/>',
        dots,
        arrows(n, f"M{X0} {Y0+4} V{Y1-6}", f"M{X0-4} {Y0} H{X1+8}", cls="ink thin-solid"),
        label(X0 - 10, Y1 + 4, "ℓ", cls="fig-math sm"),
        label(X1 + 4, Y0 + 20, "C", cls="fig-label"),
        label(X1 - 4, Y(floor) - 6, "floor", cls="fig-sc sm", anchor="end"),
        label(X(1.0) + 6, Y(0.40), "N", cls="fig-label", anchor="start"),
        
    ])


# ── build ────────────────────────────────────────────────────────────────
os.makedirs(OUT, exist_ok=True)
index_path = os.path.join(ROOT, "index.html")
html = open(index_path).read()

for name, (img, title, fn) in FIGS.items():
    s = svg(name, title, fn(name))
    open(os.path.join(OUT, f"{name}.svg"), "w").write(s)
    inline = "\n".join("          " + l for l in s.splitlines())
    block = '<div class="paper-thumb">\n' + inline + '\n        </div>'
    old_img = f'<div class="paper-thumb"><img src="{img}" alt=""></div>'
    pat = re.compile(r'<div class="paper-thumb">\s*<svg class="fig"[^>]*aria-labelledby="'
                     + name + r'-fig-title">.*?</svg>\s*</div>', re.S)
    if old_img in html:
        html = html.replace(old_img, block)
    elif pat.search(html):
        html = pat.sub(lambda m: block, html)
    else:
        print("!! no slot for", name)

open(index_path, "w").write(html)
print("wrote", ", ".join(FIGS))
