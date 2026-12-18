"""Identidade visual cevolela.dev aplicada aos SVGs do perfil do GitHub.

Cores, fontes e medidas vêm do design system "cevolela.dev — Posts e Reels".
As fontes são embutidas em cada SVG (só os caracteres usados), porque o GitHub
mostra os SVGs como <img> e não carrega fontes externas.
"""
from __future__ import annotations

import base64
import io
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]          # pasta profile/
FONT_DIR = ROOT / "fonts"

# ---- tokens --------------------------------------------------------------
C = {
    "bg": "#060812", "bg_deep": "#03050C", "surface": "#0D1220", "line": "#1C2540",
    "ink": "#F2F5FF", "ink_muted": "#A9B4D0", "ink_subtle": "#7F8BAA",
    "brand": "#015AFC", "brand_bright": "#5C8DFF", "neon": "#7DB7FF",
    "ok": "#3DDC84", "error": "#FF5A5F", "tip": "#FFD23F",
    # Bearded Theme Vivid Black (código)
    "code_bg": "#141417", "code_bar": "#0F0F11", "code_border": "#202025", "code_fg": "#C5C5CB",
    "c_storage": "#14E5D4", "c_keyword": "#FFB638", "c_function": "#28A9FF", "c_string": "#42DD76",
    "c_number": "#FF7135", "c_variable": "#FF478D", "c_param": "#E66DFF", "c_type": "#A95EFF",
    "c_punct": "#7C7C82",
}

FONTS = {
    "display": ("Space Grotesk", "SpaceGrotesk-Bold.woff2", 700),
    "sans": ("DM Sans", "DMSans-Regular.woff2", 400),
    "sans_md": ("DM Sans", "DMSans-Medium.woff2", 500),
    "mono": ("JetBrains Mono", "JetBrainsMono-Medium.woff2", 500),
    "mono_bd": ("JetBrains Mono", "JetBrainsMono-Bold.woff2", 700),
    "pixel": ("Silkscreen", "Silkscreen-Regular.woff2", 400),
}

_metrics: dict[str, tuple[dict, dict, int]] = {}


def _font(key: str):
    if key not in _metrics:
        f = TTFont(FONT_DIR / FONTS[key][1])
        _metrics[key] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    return _metrics[key]


def measure(text: str, key: str, size: float, spacing: float = 0) -> float:
    cmap, hmtx, upm = _font(key)
    w = 0
    for ch in text:
        g = cmap.get(ord(ch))
        w += hmtx[g][0] if g else upm * 0.5
    return w * size / upm + spacing * max(len(text) - 1, 0)


def wrap(text: str, key: str, size: float, max_w: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, key, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


# ---- documento SVG --------------------------------------------------------
class Svg:
    """Monta um SVG e registra o texto usado por fonte para embutir só o necessário."""

    def __init__(self, w: int, h: int, title: str):
        self.w, self.h, self.title = w, h, title
        self.defs: list[str] = []
        self.body: list[str] = []
        self.css: list[str] = []
        self.used: dict[str, set[str]] = {}
        self._id = 0

    def uid(self, prefix: str) -> str:
        self._id += 1
        return f"{prefix}{self._id}"

    def add(self, s: str):
        self.body.append(s)

    def text(self, x, y, s, key, size, fill, anchor="start", spacing=0, extra=""):
        self.used.setdefault(key, set()).update(s)
        fam, _, wt = FONTS[key]
        ls = f' letter-spacing="{spacing}"' if spacing else ""
        an = f' text-anchor="{anchor}"' if anchor != "start" else ""
        self.add(f'<text x="{x:g}" y="{y:g}" font-family="{fam}" font-weight="{wt}" '
                 f'font-size="{size}" fill="{fill}"{ls}{an} {extra}>{escape(s)}</text>')

    def spans(self, x, y, parts, key, size, extra=""):
        """Uma linha com trechos de cores diferentes: parts = [(texto, cor), ...]."""
        fam, _, wt = FONTS[key]
        out = []
        for s, color in parts:
            self.used.setdefault(key, set()).update(s)
            out.append(f'<tspan fill="{color}">{escape(s)}</tspan>')
        self.add(f'<text x="{x:g}" y="{y:g}" font-family="{fam}" font-weight="{wt}" '
                 f'font-size="{size}" xml:space="preserve" {extra}>{"".join(out)}</text>')

    def _font_faces(self) -> str:
        faces = []
        for key, chars in self.used.items():
            fam, file, wt = FONTS[key]
            opts = subset.Options()
            opts.flavor = "woff2"
            opts.layout_features = ["kern", "liga"]
            opts.name_IDs = []
            opts.notdef_outline = True
            font = subset.load_font(str(FONT_DIR / file), opts)
            sub = subset.Subsetter(opts)
            sub.populate(text="".join(sorted(chars | {" "})))
            sub.subset(font)
            buf = io.BytesIO()
            subset.save_font(font, buf, opts)
            b64 = base64.b64encode(buf.getvalue()).decode()
            faces.append(f"@font-face{{font-family:'{fam}';font-weight:{wt};font-display:swap;"
                         f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
        return "".join(faces)

    def render(self) -> str:
        style = self._font_faces() + "".join(self.css)
        style += "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title)}">'
                f"<title>{escape(self.title)}</title>"
                f"<defs><style>{style}</style>{''.join(self.defs)}</defs>"
                f"{''.join(self.body)}</svg>\n")

    def save(self, name: str):
        (ROOT / name).write_text(self.render(), encoding="utf-8")


# ---- peças da identidade ---------------------------------------------------
def backdrop(svg: Svg, x=0, y=0, w=None, h=None, r=20, halo="tr", grid=True, fill=None):
    """Fundo vivo: cor de fundo, grade discreta, halo azul num canto e borda."""
    w = w or svg.w
    h = h or svg.h
    clip, grad, pat = svg.uid("clip"), svg.uid("halo"), svg.uid("grid")
    cx = {"tl": 0.08, "tr": 0.92, "bl": 0.08, "br": 0.92, "c": 0.5}[halo]
    cy = {"tl": 0.05, "tr": 0.05, "bl": 0.95, "br": 0.95, "c": 0.5}[halo]
    svg.defs.append(
        f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
        f'<radialGradient id="{grad}" cx="{cx}" cy="{cy}" r="0.75">'
        f'<stop offset="0" stop-color="{C["brand"]}" stop-opacity=".42"/>'
        f'<stop offset=".45" stop-color="{C["brand"]}" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="{C["brand"]}" stop-opacity="0"/></radialGradient>'
        f'<pattern id="{pat}" width="32" height="32" patternUnits="userSpaceOnUse" x="{x}" y="{y}">'
        f'<path d="M32 0H0V32" fill="none" stroke="{C["line"]}" stroke-width="1"/></pattern>')
    svg.add(f'<g clip-path="url(#{clip})">')
    svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or C["bg"]}"/>')
    if grid:
        svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{pat})" opacity=".55"/>')
    svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{grad})"/>')
    svg.add("</g>")
    svg.add(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r}" '
            f'fill="none" stroke="{C["line"]}"/>')


def cursor(svg: Svg, x, y, h=18, w=9):
    svg.css.append("@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1.1s steps(1) infinite}")
    svg.add(f'<rect class="cur" x="{x:g}" y="{y - h + 3:g}" width="{w}" height="{h}" fill="{C["neon"]}"/>')


def check(svg: Svg, x, y, s=12, color=None):
    """✓ desenhado (a fonte não tem o glifo)."""
    c = color or C["ok"]
    svg.add(f'<path d="M{x:g} {y - s * .45:g} l{s * .35:g} {s * .38:g} l{s * .62:g} {-s * .72:g}" '
            f'fill="none" stroke="{c}" stroke-width="{s * .17:g}" stroke-linecap="round" stroke-linejoin="round"/>')


def dot(svg: Svg, x, y, r=4, color=None, pulse=False):
    cls = ""
    if pulse:
        svg.css.append("@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}.pulse{animation:pulse 1.8s ease-in-out infinite}")
        cls = ' class="pulse"'
    svg.add(f'<circle{cls} cx="{x:g}" cy="{y:g}" r="{r}" fill="{color or C["tip"]}"/>')


def arrow_ne(svg: Svg, x, y, s=10, color=None):
    """↗ desenhado."""
    c = color or C["brand_bright"]
    svg.add(f'<path d="M{x:g} {y:g} L{x + s:g} {y - s:g} M{x + s * .3:g} {y - s:g} H{x + s:g} V{y - s * .7:g}" '
            f'fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')


def sticker(svg: Svg, x, y, label, bg=None, fg=None, size=13, tilt=-3, outline=False):
    """Adesivo pixelado inclinado com sombra dura."""
    pad_x, h = 12, size + 16
    w = measure(label, "pixel", size) + pad_x * 2
    bg = bg or C["brand"]
    fg = fg or C["ink"]
    svg.add(f'<g transform="rotate({tilt} {x + w / 2:g} {y + h / 2:g})">')
    svg.add(f'<rect x="{x + 4:g}" y="{y + 4:g}" width="{w:g}" height="{h}" rx="4" fill="{C["bg_deep"]}"/>')
    if outline:
        svg.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h}" rx="4" fill="{C["bg"]}" stroke="{bg}" stroke-width="2"/>')
    else:
        svg.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h}" rx="4" fill="{bg}"/>')
    svg.text(x + pad_x, y + h / 2 + size * .36, label, "pixel", size, fg)
    svg.add("</g>")
    return w


LOGO_M = (
    '<path fill="#ECEEF4" d="M197.9 12.8L340.1 106.2Q346.0 110.0 351.7 114.1L497.3 217.9Q503.0 222.0 508.9 218.3L649.1 130.7Q655.0 127.0 660.6 131.2L661.4 131.8Q667.0 136.0 667.0 143.0L667.0 441.1Q667.0 446.0 662.5 448.0L662.5 448.0Q658.0 450.0 653.7 447.6L596.1 415.4Q590.0 412.0 589.9 405.0L588.1 275.0Q588.0 268.0 582.2 271.9L508.8 322.1Q503.0 326.0 497.3 322.0L277.7 167.0Q272.0 163.0 272.0 170.0L272.0 510.0Q272.0 517.0 265.0 517.0L197.0 517.0Q190.0 517.0 190.0 510.0L192.0 16.0Q192.0 9.0 197.9 12.8Z"/>'
    '<path fill="#015AFC" d="M450.6 122.1L624.4 10.9Q632.0 6.0 640.9 5.0L651.1 4.0Q660.0 3.0 668.8 5.1L689.2 9.9Q698.0 12.0 705.8 16.5L832.4 88.8Q838.0 92.0 840.5 98.0L840.5 98.0Q843.0 104.0 842.9 110.5L842.1 161.3Q842.0 168.0 837.0 172.5L837.0 172.5Q832.0 177.0 826.2 173.6L697.8 98.5Q690.0 94.0 682.0 90.0L668.0 83.0Q660.0 79.0 652.4 83.8L511.6 172.2Q504.0 177.0 497.0 171.3L450.0 132.7Q443.0 127.0 450.6 122.1ZM407.5 309.0L407.5 309.0Q412.0 308.0 415.6 310.8L471.4 354.4Q476.0 358.0 479.0 363.0L479.0 363.0Q482.0 368.0 482.0 373.8L482.0 383.0Q482.0 392.0 486.4 399.9L487.6 402.1Q492.0 410.0 500.0 414.0L504.0 416.0Q512.0 420.0 520.0 424.2L634.0 483.8Q642.0 488.0 651.0 488.0L653.0 488.0Q662.0 488.0 669.4 482.9L827.0 375.4Q832.0 372.0 836.5 376.0L836.5 376.0Q841.0 380.0 841.0 386.0L841.0 438.5Q841.0 446.0 836.5 452.0L836.5 452.0Q832.0 458.0 825.7 462.0L663.6 564.2Q656.0 569.0 647.0 569.0L639.0 569.0Q630.0 569.0 622.1 564.7L421.9 454.3Q414.0 450.0 410.0 442.0L407.0 436.0Q403.0 428.0 403.0 419.0L403.0 314.6Q403.0 310.0 407.5 309.0Z"/>'
    '<path fill="#5C8DFF" d="M84.7 202.8L10.3 262.7Q1.7 269.6 10.1 276.8L84.6 340.6Q92.9 347.8 100.1 339.4L105.9 332.6Q113.1 324.2 104.7 317.1L58.6 277.5Q50.3 270.4 58.8 263.5L104.2 227.0Q112.7 220.1 105.8 211.5L100.2 204.5Q93.3 195.9 84.7 202.8ZM920.5 200.2L858.6 341.8Q854.5 351.0 863.7 355.0L868.3 357.0Q877.5 361.0 881.5 351.8L943.4 210.2Q947.5 201.0 938.3 197.0L933.7 195.0Q924.5 191.0 920.5 200.2ZM962.9 248.4L988.9 271.4Q996.4 278.0 988.9 284.6L962.9 307.6Q955.4 314.3 962.0 321.8L966.0 326.2Q972.6 333.7 980.1 327.1L1028.1 284.6Q1035.6 278.0 1028.1 271.4L980.1 228.9Q972.6 222.3 966.0 229.8L962.0 234.2Q955.4 241.7 962.9 248.4Z"/>'
)


def logo(svg: Svg, x, y, width, glow=True):
    s = width / 1040
    if glow:
        f = svg.uid("glow")
        svg.defs.append(f'<filter id="{f}" x="-30%" y="-30%" width="160%" height="160%">'
                        f'<feGaussianBlur stdDeviation="{18 / s * s:g}"/></filter>')
        svg.add(f'<g transform="translate({x:g} {y:g}) scale({s:.5f})" opacity=".55" filter="url(#{f})">{LOGO_M}</g>')
    svg.add(f'<g transform="translate({x:g} {y:g}) scale({s:.5f})">{LOGO_M}</g>')
    return 575 * s


def terminal_prompt(svg: Svg, x, y, cmd, size=14):
    """~/cevolela.dev $ comando  (com cursor)."""
    parts = [("~/", C["ink_subtle"]), ("cevolela.dev", C["brand_bright"]), (" $ ", C["ink_subtle"]), (cmd, C["ink"])]
    svg.spans(x, y, parts, "mono", size)
    end = x + measure("".join(p for p, _ in parts), "mono", size) + 4
    cursor(svg, end, y, h=size + 2, w=size * .6)
