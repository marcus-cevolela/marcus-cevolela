"""Desenha os SVGs de atividade a partir de profile/data/stats.json."""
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


README = Path(__file__).resolve().parents[2] / "README.md"
START, END = "<!-- STATS:START -->", "<!-- STATS:END -->"


def barra(p, n=16):
    cheio = round(p * n)
    return "█" * cheio + "░" * (n - cheio)


def markdown():
    """Escreve números e linguagens como Markdown no README, entre os marcadores."""
    items = list(DATA["languages"].items())
    total = sum(v for _, v in items)
    top = items[:6]
    rest = total - sum(v for _, v in top)
    if rest > 0:
        top.append(("Outras", rest))
    upd = DATA["updated"][:10].split("-")
    linhas = [
        START,
        "| Contribuições no último ano | Sequência atual | Maior sequência | Repositórios públicos |",
        "|:---:|:---:|:---:|:---:|",
        f"| **{fmt(DATA['total'])}** | **{DATA['current_streak']}** {'dia' if DATA['current_streak'] == 1 else 'dias'} "
        f"| **{DATA['longest_streak']}** {'dia' if DATA['longest_streak'] == 1 else 'dias'} | **{DATA['public_repos']}** |",
        "",
        "**Linguagens mais usadas** nos repositórios públicos, por volume de código:",
        "",
        "| Linguagem | | % |",
        "|:---|:---|---:|",
    ]
    maior = top[0][1]
    for k, v in top:
        p = v / total
        linhas.append(f"| {k} | `{barra(v / maior)}` | {p * 100:.1f}%".replace(".", ",") + " |")
    linhas += ["", f"<sub>Atualizado automaticamente em {upd[2]}/{upd[1]}/{upd[0]} pelo GitHub Actions.</sub>", END]
    texto = README.read_text(encoding="utf-8")
    if START not in texto or END not in texto:
        print("README sem os marcadores STATS; números não atualizados")
        return
    a, b = texto.index(START), texto.index(END) + len(END)
    README.write_text(texto[:a] + "\n".join(linhas) + texto[b:], encoding="utf-8")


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
    markdown()
    heatmap()
    heatmap_3d()
    print("ok")
