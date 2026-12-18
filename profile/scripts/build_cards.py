"""Gera os SVGs fixos do perfil: banner, títulos, sobre, projetos, stack e rodapé.

Para mudar um texto, edite os dados abaixo e rode:  python profile/scripts/build_cards.py
"""
from brand import (C, Svg, arrow_ne, backdrop, check, dot, logo, measure,
                   sticker, terminal_prompt, wrap)

W = 880

SECTIONS = [  # arquivo, número, rótulo, comando
    ("title-about.svg", "01", "SOBRE", "cat sobre.ts"),
    ("title-projects.svg", "02", "PROJETOS", "ls projetos/ --destaque"),
    ("title-building.svg", "03", "EM CONSTRUÇÃO", "git status"),
    ("title-stack.svg", "04", "TECNOLOGIAS", "cat stack.json"),
    ("title-stats.svg", "05", "ATIVIDADE", "npm run stats"),
    ("title-contact.svg", "06", "CONTATO", "./bora-conversar.sh"),
]

PROJECTS = [  # arquivo, categoria, título, descrição, stack, halo
    ("project-spiderverse.svg", "API · BACKEND", "SpiderVerse API",
     "API REST sobre o universo do Homem-Aranha, construída com FastAPI e banco relacional.",
     ["Python", "FastAPI", "SQLAlchemy", "PostgreSQL"], "tr"),
    ("project-rio-explorer.svg", "WEB · TURISMO", "Rio Explorer",
     "Guia turístico interativo da cidade do Rio de Janeiro.",
     ["JavaScript", "HTML", "CSS"], "tl"),
    ("project-flamengo.svg", "WEB · RESPONSIVO", "Site Flamengo",
     "Site sobre o Flamengo com foco em responsividade, organização de layout e experiência do usuário.",
     ["HTML5", "CSS3", "JavaScript"], "br"),
    ("project-sabor.svg", "WEB · EM EQUIPE", "Sabor do Bairro",
     "Projeto em grupo da disciplina de Desenvolvimento de Aplicações Web, na UVA.",
     ["HTML", "CSS", "JavaScript"], "bl"),
]

BUILDING = [  # arquivo, categoria, título, descrição, stack, rodapé, halo
    ("building-portfolio.svg", "WEB · PORTFÓLIO", "Portfólio",
     "Meu portfólio pessoal com React, cenas 3D e versão em mais de um idioma.",
     ["React", "TypeScript", "Vite", "Tailwind", "Three.js"], "abrir repositório", "tl"),
    ("building-cashback.svg", "WEB · FIDELIZAÇÃO", "Sistema de Cashback",
     "Cashback para farmácia: 3% automático em cada compra, créditos com validade de 30 dias e histórico por cliente.",
     ["React", "Python", "FastAPI", "SQLAlchemy", "PostgreSQL"], "em breve", "tr"),
]

STACK = [
    ("LINGUAGENS", ["Python", "Java", "C", "JavaScript", "TypeScript", "HTML5", "CSS3"]),
    ("FRONT-END", ["React", "Vite", "Tailwind CSS"]),
    ("BACK-END", ["Python", "FastAPI", "SQLAlchemy"]),
    ("BANCO DE DADOS", ["PostgreSQL", "SQLite"]),
    ("FERRAMENTAS", ["Git", "GitHub", "Postman", "VS Code"]),
]

def header():
    s = Svg(W, 320, "Marcus Cevolela — Ciência da Computação na UVA, dev full stack em formação")
    backdrop(s, halo="tr", r=22)
    # barra de terminal
    s.add(f'<rect x="24" y="22" width="{W - 48}" height="42" rx="10" fill="{C["surface"]}" stroke="{C["line"]}"/>')
    for i, c in enumerate((C["error"], C["tip"], C["ok"])):
        s.add(f'<circle cx="{44 + i * 16}" cy="43" r="5" fill="{c}" opacity=".85"/>')
    terminal_prompt(s, 100, 48, "whoami", 14)
    s.text(W - 44, 48, "@cevolela.dev", "mono", 13, C["ink_subtle"], anchor="end")
    # nome
    s.text(38, 148, "MARCUS", "display", 70, C["ink"], spacing=-2)
    bw = measure("CEVOLELA", "display", 70, -2)
    f = s.uid("band")
    s.defs.append(f'<filter id="{f}" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="10"/></filter>')
    s.add(f'<rect x="30" y="160" width="{bw + 18:g}" height="72" rx="8" fill="{C["brand"]}" opacity=".7" filter="url(#{f})"/>')
    s.add(f'<rect x="30" y="160" width="{bw + 18:g}" height="72" rx="8" fill="{C["brand"]}"/>')
    s.text(38, 220, "CEVOLELA", "display", 70, C["ink"], spacing=-2)
    s.text(40, 270, "Ciência da Computação na UVA · 3º período", "sans_md", 19, C["ink_muted"])
    s.spans(40, 296, [("> ", C["brand_bright"]), ("dev full stack em formação · Rio de Janeiro", C["neon"])], "mono", 13)
    # logo e adesivo
    logo(s, 560, 92, 280)
    sticker(s, 600, 252, "BUSCANDO ESTÁGIO", bg=C["tip"], fg=C["bg"], size=14, tilt=-4)
    s.save("header.svg")


def section_title(fname, num, label, cmd):
    s = Svg(W, 58, f"{num} / {label.capitalize()}")
    s.add(f'<rect x=".5" y=".5" width="{W - 1}" height="57" rx="12" fill="{C["surface"]}" stroke="{C["line"]}"/>')
    s.add(f'<rect x="0" y="14" width="3" height="30" rx="1.5" fill="{C["brand"]}"/>')
    terminal_prompt(s, 22, 34, cmd, 14)
    lw = measure(label, "pixel", 12)
    s.text(W - 22, 34, label, "pixel", 12, C["ink_muted"], anchor="end")
    s.text(W - 30 - lw, 34, num, "pixel", 12, C["neon"], anchor="end")
    s.save(fname)


def code_window(s, x, y, w, tab, lines, line_h=26, size=14.5):
    """Janela de código no tema Bearded Vivid Black. lines = [[(texto, cor), ...], ...]"""
    h = 44 + len(lines) * line_h + 22
    g = s.uid("cg")
    s.defs.append(f'<filter id="{g}" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="14"/></filter>')
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{C["brand"]}" opacity=".35" filter="url(#{g})"/>')
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{C["code_bg"]}" stroke="{C["code_border"]}"/>')
    s.add(f'<path d="M{x} {y + 16}a16 16 0 0 1 16 -16H{x + w - 16}a16 16 0 0 1 16 16V{y + 38}H{x}Z" fill="{C["code_bar"]}"/>')
    for i, c in enumerate((C["error"], C["tip"], C["ok"])):
        s.add(f'<circle cx="{x + 20 + i * 15}" cy="{y + 19}" r="4.5" fill="{c}" opacity=".85"/>')
    tw = measure(tab, "mono", 12) + 28
    s.add(f'<rect x="{x + 76}" y="{y + 6}" width="{tw:g}" height="32" rx="6" fill="{C["code_bg"]}" stroke="{C["code_border"]}"/>')
    s.text(x + 90, y + 27, tab, "mono", 12, C["code_fg"])
    for i, parts in enumerate(lines):
        ly = y + 44 + 22 + i * line_h
        s.text(x + 22, ly, str(i + 1), "mono", 12, "#4A4A52", anchor="end")
        s.spans(x + 40, ly, parts, "mono", size)
    return h


def about():
    K, S, P, V, F, ST, N = C["c_keyword"], C["c_string"], C["c_punct"], C["c_variable"], C["code_fg"], C["c_storage"], C["c_number"]

    def kv(key, val, last=False):
        return [("  " + key, F), (": ", P), (f'"{val}"', S), ("" if last else ",", P)]

    lines = [
        [("export ", K), ("const ", ST), ("marcus", V), (" = ", K), ("{", P)],
        kv("curso", "Ciência da Computação · UVA"),
        [("  periodo", F), (": ", P), ("3", N), (",", P)],
        kv("formacao", "Técnico em Automação Industrial · SENAI"),
        [("  foco", F), (": ", P), ("[", P), ('"web"', S), (", ", P), ('"APIs"', S), (", ", P), ('"full stack"', S), ("]", P), (",", P)],
        kv("base", "Rio de Janeiro, RJ"),
        kv("status", "buscando estágio", last=True),
        [("};", P)],
    ]
    intro = ("Estudante de Ciência da Computação e dev full stack em formação, apaixonado por "
             "tecnologia e desenvolvimento web. Transformo ideias em projetos práticos.")
    rows = wrap(intro, "sans", 17, W - 64)
    top = 40 + len(rows) * 26
    h = top + 44 + len(lines) * 26 + 22 + 30
    s = Svg(W, h, "Sobre: " + intro)
    backdrop(s, halo="bl", r=20)
    for i, r in enumerate(rows):
        s.text(32, 46 + i * 26, r, "sans", 17, C["ink"])
    code_window(s, 32, top, W - 64, "sobre.ts", lines)
    sy = top + 44 + 22 + 6 * 26
    sx = 32 + 40 + measure('  status: "buscando estágio"', "mono", 14.5) + 18
    dot(s, sx, sy - 5, 5, C["tip"], pulse=True)
    s.save("about-card.svg")


def stack_parts(items):
    parts = [("[", C["c_punct"])]
    for i, it in enumerate(items):
        parts.append((f'"{it}"', C["c_string"]))
        if i < len(items) - 1:
            parts.append((", ", C["c_punct"]))
    parts.append(("]", C["c_punct"]))
    return parts


def card(fname, cat, title, desc, items, foot, halo, building=False):
    w, h = 430, 236
    s = Svg(w, h, f"{title}: {desc}")
    backdrop(s, halo=halo, r=18)
    sticker(s, 22, 20, cat, bg=C["neon"], fg=C["neon"], size=10, tilt=0, outline=True)
    if building:
        lab = "EM CONSTRUÇÃO"
        s.text(w - 22, 38, lab, "pixel", 10, C["tip"], anchor="end")
        dot(s, w - 30 - measure(lab, "pixel", 10), 34.5, 4, C["tip"], pulse=True)
    else:
        lab = "PÚBLICO"
        s.text(w - 22, 38, lab, "pixel", 10, C["ok"], anchor="end")
        check(s, w - 40 - measure(lab, "pixel", 10), 39, 12)
    s.text(22, 92, title, "display", 27, C["ink"], spacing=-.5)
    for i, ln in enumerate(wrap(desc, "sans", 14.5, w - 44)[:3]):
        s.text(22, 120 + i * 21, ln, "sans", 14.5, C["ink_muted"])
    if items:
        size = 12.5
        parts = stack_parts(items)
        while measure("".join(p for p, _ in parts), "mono", size) > w - 44 and size > 10:
            size -= .5
        s.spans(22, 196, parts, "mono", size)
    s.add(f'<path d="M22 208H{w - 22}" stroke="{C["line"]}"/>')
    link = foot != "em breve"
    s.text(22, 226, foot, "mono", 11.5, C["brand_bright"] if link else C["ink_subtle"])
    if link:
        arrow_ne(s, 28 + measure(foot, "mono", 11.5), 225, 8)
    s.save(fname)


def stack():
    row_h, top = 46, 30
    h = top + len(STACK) * row_h + 14
    s = Svg(W, h, "Tecnologias: " + "; ".join(f"{k}: {', '.join(v)}" for k, v in STACK))
    backdrop(s, halo="tr", r=20)
    for i, (label, items) in enumerate(STACK):
        y = top + i * row_h + 22
        if i:
            s.add(f'<path d="M28 {y - 30}H{W - 28}" stroke="{C["line"]}" stroke-dasharray="3 5"/>')
        s.text(30, y, label, "pixel", 12, C["neon"])
        x = 220
        for it in items:
            tw = measure(it, "mono", 14)
            s.add(f'<rect x="{x - 8:g}" y="{y - 18}" width="{tw + 16:g}" height="26" rx="6" fill="{C["surface"]}" stroke="{C["line"]}"/>')
            s.text(x, y, it, "mono", 14, C["ink"])
            x += tw + 26
    s.save("stack.svg")


def footer():
    s = Svg(W, 168, "Obrigado pela visita — bora construir algo junto?")
    backdrop(s, halo="c", r=20)
    logo(s, 36, 40, 160)
    t1 = "Bora construir algo "
    x = 230
    s.text(x, 84, t1, "display", 32, C["ink"], spacing=-.6)
    bx = x + measure(t1, "display", 32, -.6)
    bw = measure("junto?", "display", 32, -.6)
    s.add(f'<rect x="{bx - 6:g}" y="56" width="{bw + 14:g}" height="40" rx="6" fill="{C["brand"]}"/>')
    s.text(bx, 84, "junto?", "display", 32, C["ink"], spacing=-.6)
    s.text(x, 116, "Aberto a estágio, projetos e boas conversas sobre tecnologia.", "sans", 16, C["ink_muted"])
    terminal_prompt(s, x, 146, "exit 0  # obrigado pela visita", 12.5)
    s.save("footer.svg")


if __name__ == "__main__":
    header()
    for sec in SECTIONS:
        section_title(*sec)
    about()
    for f, cat, t, d, it, halo in PROJECTS:
        card(f, cat, t, d, it, "abrir repositório", halo)
    for f, cat, t, d, it, foot, halo in BUILDING:
        card(f, cat, t, d, it, foot, halo, building=True)
    stack()
    footer()
    print("ok")
