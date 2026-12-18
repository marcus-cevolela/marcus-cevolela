"""Baixa as fontes da identidade cevolela.dev para profile/fonts/ (não ficam no repositório).

Todas são SIL Open Font License 1.1, servidas pelo Fontsource via jsDelivr.
"""
import urllib.request
from pathlib import Path

DEST = Path(__file__).resolve().parents[1] / "fonts"
BASE = "https://cdn.jsdelivr.net/npm/@fontsource/{pkg}@5.3.1/files/{file}"
FONTS = {
    "SpaceGrotesk-Bold.woff2": ("space-grotesk", "space-grotesk-latin-700-normal.woff2"),
    "DMSans-Regular.woff2": ("dm-sans", "dm-sans-latin-400-normal.woff2"),
    "DMSans-Medium.woff2": ("dm-sans", "dm-sans-latin-500-normal.woff2"),
    "JetBrainsMono-Medium.woff2": ("jetbrains-mono", "jetbrains-mono-latin-500-normal.woff2"),
    "JetBrainsMono-Bold.woff2": ("jetbrains-mono", "jetbrains-mono-latin-700-normal.woff2"),
    "Silkscreen-Regular.woff2": ("silkscreen", "silkscreen-latin-400-normal.woff2"),
}

if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    for name, (pkg, file) in FONTS.items():
        out = DEST / name
        if not out.exists():
            urllib.request.urlretrieve(BASE.format(pkg=pkg, file=file), out)
    print("fontes ok")
