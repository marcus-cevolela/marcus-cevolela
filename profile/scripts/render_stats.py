"""Desenha os SVGs de atividade (números, linguagens, heatmap 2D e 3D) a partir de profile/data/stats.json."""
import json
import math
from datetime import date
from pathlib import Path

from brand import C, Svg, backdrop, measure

DATA = json.loads((Path(__file__).resolve().parents[1] / "data" / "stats.json").read_text(encoding="utf-8"))
W = 880
LEVEL = ["#121A2E", "#16408F", "#0A52E0", "#3D7DFF", "#9CC8FF"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def fmt(n):
    return f"{n:,}".replace(",", ".")


def head(s, x, y, label, right=None):
    s.text(x, y, label, "pixel", 11, C["neon"])
    if right:
        s.text(W - x, y, right, "mono", 11.5, C["ink_subtle"], anchor="end")


LANG_COLOR = {  # cores do tema de código da identidade
    "TypeScript": C["c_function"], "JavaScript": C["c_keyword"], "HTML": C["c_number"],
    "CSS": C["c_type"], "Python": C["c_storage"], "C#": C["c_string"], "Java": C["c_variable"],
    "C": C["c_param"],
}


def dias(n):
    return "dia seguido" if n == 1 else "dias seguidos"


def stats():
    tiles = [
        (fmt(DATA["total"]), "CONTRIBUIÇÕES", "no último ano", C["brand_bright"]),
        (str(DATA["current_streak"]), "SEQUÊNCIA ATUAL", dias(DATA["current_streak"]), C["tip"]),
        (str(DATA["longest_streak"]), "MAIOR SEQUÊNCIA", dias(DATA["longest_streak"]), C["ok"]),
        (str(DATA["public_repos"]), "REPOSITÓRIOS", "públicos", C["c_storage"]),
    ]
    s = Svg(W, 150, "Atividade: " + "; ".join(f"{v} {a.lower()} {b}" for v, a, b, _ in tiles))
    gap = 14
    tw = (W - gap * 3) / 4
    for i, (v, a, b, col) in enumerate(tiles):
        x = i * (tw + gap)
        backdrop(s, x=x, y=0, w=tw, h=150, r=16, halo=["tl", "tr", "bl", "br"][i], grid=False, fill=C["surface"])
        s.add(f'<rect x="{x + 20:g}" y="22" width="22" height="4" rx="2" fill="{col}"/>')
        s.text(x + 20, 84, v, "display", 46, C["ink"], spacing=-1)
        s.text(x + 20, 112, a, "pixel", 10.5, col)
        s.text(x + 20, 132, b, "mono", 11.5, C["ink_subtle"])
    s.save("stats.svg")


def langs():
    items = list(DATA["languages"].items())
    total = sum(v for _, v in items)
    top = items[:7]
    rest = total - sum(v for _, v in top)
    if rest > 0:
        top.append(("Outras", rest))
    rows = math.ceil(len(top) / 4)
    h = 108 + rows * 30
    s = Svg(W, h, "Linguagens mais usadas: " + ", ".join(f"{k} {v / total:.1%}" for k, v in top))
    backdrop(s, halo="tl", r=16, fill=C["surface"], grid=False)
    head(s, 24, 36, "LINGUAGENS MAIS USADAS", "repositórios públicos · por volume de código")
    x0, bw = 24, W - 48
    clip = s.uid("bar")
    s.defs.append(f'<clipPath id="{clip}"><rect x="{x0}" y="56" width="{bw}" height="12" rx="6"/></clipPath>')
    s.add(f'<g clip-path="url(#{clip})">')
    x = x0
    for k, v in top:
        w = bw * v / total
        s.add(f'<rect x="{x:g}" y="56" width="{w + .5:g}" height="12" fill="{LANG_COLOR.get(k, C["ink_subtle"])}"/>')
        x += w
    s.add("</g>")
    colw = bw / 4
    for i, (k, v) in enumerate(top):
        cx = x0 + (i % 4) * colw
        cy = 102 + (i // 4) * 30
        s.add(f'<circle cx="{cx + 5:g}" cy="{cy - 4}" r="5" fill="{LANG_COLOR.get(k, C["ink_subtle"])}"/>')
        s.text(cx + 18, cy, k, "sans_md", 14, C["ink"])
        s.text(cx + colw - 22, cy, f"{v / total * 100:.1f}%".replace(".", ","), "mono", 12, C["ink_subtle"], anchor="end")
    s.save("langs.svg")


def weeks():
    """Agrupa os dias em semanas (domingo a sábado), como no GitHub."""
    days = DATA["days"]
    first = date.fromisoformat(days[0]["date"])
    out = {}
    for d in days:
        dt = date.fromisoformat(d["date"])
        wk = ((dt - first).days + (first.weekday() + 1) % 7) // 7
        out.setdefault(wk, {})[(dt.weekday() + 1) % 7] = (d, dt)
    return [out[k] for k in sorted(out)]


def heatmap():
    wks = weeks()
    cell, gapc = 12, 3
    step = cell + gapc
    x0, y0 = 58, 74
    h = y0 + 7 * step + 46
    s = Svg(W, h, f"Contribuições no último ano: {DATA['total']} no total, em {DATA['active_days']} dias")
    backdrop(s, halo="br", r=16, fill=C["surface"], grid=False)
    head(s, 24, 36, "CONTRIBUIÇÕES NO ÚLTIMO ANO")
    s.text(W - 24, 36, f"{fmt(DATA['total'])} contribuições", "mono", 12, C["ink_muted"], anchor="end")
    for i, lab in ((1, "seg"), (3, "qua"), (5, "sex")):
        s.text(24, y0 + i * step + 10, lab, "mono", 10.5, C["ink_subtle"])
    last_month = None
    for wi, wk in enumerate(wks):
        x = x0 + wi * step
        firstday = min(wk.values(), key=lambda t: t[1])[1]
        if firstday.month != last_month and firstday.day <= 7 and wi < len(wks) - 1:
            s.text(x, y0 - 12, MESES[firstday.month - 1], "mono", 10.5, C["ink_subtle"])
            last_month = firstday.month
        for di, (d, dt) in wk.items():
            lv = d["level"]
            stroke = f' stroke="{C["line"]}"' if lv == 0 else ""
            s.add(f'<rect x="{x}" y="{y0 + di * step}" width="{cell}" height="{cell}" rx="3" fill="{LEVEL[lv]}"{stroke}>'
                  f'<title>{d["count"]} em {dt.strftime("%d/%m/%Y")}</title></rect>')
    ly = y0 + 7 * step + 26
    lx = W - 24 - 5 * step - measure("mais", "mono", 10.5) - 8
    s.text(lx - 8, ly + 10, "menos", "mono", 10.5, C["ink_subtle"], anchor="end")
    for i, c in enumerate(LEVEL):
        stroke = f' stroke="{C["line"]}"' if i == 0 else ""
        s.add(f'<rect x="{lx + i * step:g}" y="{ly}" width="{cell}" height="{cell}" rx="3" fill="{c}"{stroke}/>')
    s.text(lx + 5 * step + 6, ly + 10, "mais", "mono", 10.5, C["ink_subtle"])
    s.text(24, ly + 10, f"atualizado em {DATA['updated'][:10].split('-')[2]}/{DATA['updated'][5:7]}/{DATA['updated'][:4]}",
           "mono", 10.5, C["ink_subtle"])
    s.save("heatmap.svg")


def shade(hexc, f):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def heatmap_3d():
    wks = weeks()
    days = DATA["days"]
    maxc = max(d["count"] for d in days) or 1
    active = DATA["active_days"]
    avg = DATA["total"] / active if active else 0
    h = 478
    s = Svg(W, h, f"Contribuições do último ano em 3D: {active} dias ativos, maior sequência de "
                  f"{DATA['longest_streak']} dias, média de {avg:.1f} por dia ativo")
    backdrop(s, halo="c", r=16, grid=False)
    head(s, 24, 36, "CONTRIBUIÇÕES EM 3D")
    stats = [(str(active), "dias ativos", C["brand_bright"]),
             (f"{DATA['longest_streak']} dias", "maior sequência", C["ok"]),
             (f"{avg:.1f}".replace(".", ","), "média por dia ativo", C["tip"])]
    for i, (v, lab, col) in enumerate(stats):
        x = 24 + i * 150
        s.add(f'<rect x="{x}" y="56" width="18" height="3" rx="1.5" fill="{col}"/>')
        s.text(x, 90, v, "display", 26, C["ink"])
        s.text(x, 108, lab, "mono", 11, C["ink_subtle"])
    s.text(W - 24, 36, "altura = contribuições do dia", "mono", 11, C["ink_subtle"], anchor="end")

    wv, dv = (13.4, 4.1), (-8.6, 5.0)   # vetor de uma semana e de um dia na tela
    ox = (W - (53 * wv[0] - 7 * dv[0])) / 2 - 7 * dv[0]
    oy = 196

    def iso(wi, di):
        return ox + wi * wv[0] + di * dv[0], oy + wi * wv[1] + di * dv[1]

    pts = lambda arr: " ".join(f"{x:.1f},{y:.1f}" for x, y in arr)
    corners = [iso(0, 0), iso(len(wks), 0), iso(len(wks), 7), iso(0, 7)]
    s.add(f'<polygon points="{pts(corners)}" fill="{C["surface"]}" stroke="{C["line"]}"/>')
    cells = []
    for wi, wk in enumerate(wks):
        for di, (d, dt) in wk.items():
            cells.append((wi * wv[1] + di * dv[1], wi, di, d))
    cells.sort()
    for _, wi, di, d in cells:
        z = 1.5 + (math.sqrt(d["count"] / maxc) * 96 if d["count"] else 0)
        base = LEVEL[d["level"]] if d["count"] else "#16203A"
        p = [iso(wi + .08, di + .08), iso(wi + .92, di + .08), iso(wi + .92, di + .92), iso(wi + .08, di + .92)]
        top = [(x, y - z) for x, y in p]
        s.add(f'<polygon points="{pts([p[1], p[2], top[2], top[1]])}" fill="{shade(base, .62)}"/>')
        s.add(f'<polygon points="{pts([p[3], p[2], top[2], top[3]])}" fill="{shade(base, .42)}"/>')
        s.add(f'<polygon points="{pts(top)}" fill="{shade(base, 1.15) if d["count"] else base}"/>')
    last = None
    for wi, wk in enumerate(wks):
        firstday = min(wk.values(), key=lambda t: t[1])[1]
        if firstday.month != last and firstday.day <= 7 and 0 < wi < len(wks) - 1:
            x, y = iso(wi, 7)
            s.text(x - 6, y + 18, MESES[firstday.month - 1], "mono", 10, C["ink_subtle"])
            last = firstday.month
    s.save("heatmap-3d.svg")


if __name__ == "__main__":
    stats()
    langs()
    heatmap()
    heatmap_3d()
    print("ok")
