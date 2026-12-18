"""Gera o banner e o rodapé do perfil (o resto do README é Markdown).

Para mudar um texto, edite as funções abaixo e rode:  python profile/scripts/build_cards.py
"""
from brand import C, Svg, backdrop, logo, measure, sticker, terminal_prompt

W = 880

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
    footer()
    print("ok")
