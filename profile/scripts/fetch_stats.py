"""Baixa os dados públicos do GitHub e salva em profile/data/stats.json.

Só usa a biblioteca padrão do Python. Fontes dos dados:
- calendário de contribuições: a página pública github.com/users/<usuario>/contributions
  (inclui contribuições privadas se "Private contributions" estiver ligado no perfil);
- repositórios e linguagens: API REST do GitHub (usa GITHUB_TOKEN se existir).
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "marcus-cevolela")
OUT = Path(__file__).resolve().parents[1] / "data" / "stats.json"


def get(url, api=False):
    headers = {"User-Agent": "cevolela-profile-stats"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode("utf-8")


def contributions(html):
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        txt = m.group(2).strip()
        n = re.match(r"(\d[\d,]*) contribution", txt)
        tips[m.group(1)] = int(n.group(1).replace(",", "")) if n else 0
    days = []
    for m in re.finditer(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        td = m.group(0)
        d = re.search(r'data-date="([\d-]+)"', td)
        lv = re.search(r'data-level="(\d)"', td)
        i = re.search(r'\bid="([^"]+)"', td)
        if d and lv and i:
            days.append({"date": d.group(1), "level": int(lv.group(1)), "count": tips.get(i.group(1), 0)})
    days.sort(key=lambda x: x["date"])
    if not days:
        sys.exit("calendário de contribuições não encontrado")
    return days


def streaks(days):
    today = days[-1]["date"]
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
    cur = 0
    seq = list(reversed(days))
    if seq and seq[0]["date"] == today and seq[0]["count"] == 0:
        seq = seq[1:]  # hoje ainda pode ganhar contribuições
    for d in seq:
        if not d["count"]:
            break
        cur += 1
    return cur, longest


def main():
    days = contributions(get(f"https://github.com/users/{USER}/contributions"))
    repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner", api=True))
    langs = {}
    for r in repos:
        if r["fork"] or r["name"].lower() == USER.lower():
            continue
        for k, v in json.loads(get(r["languages_url"], api=True)).items():
            langs[k] = langs.get(k, 0) + v
    cur, longest = streaks(days)
    total = sum(d["count"] for d in days)
    active = sum(1 for d in days if d["count"])
    data = {
        "user": USER,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "total": total,
        "active_days": active,
        "current_streak": cur,
        "longest_streak": longest,
        "public_repos": len(repos),
        "languages": dict(sorted(langs.items(), key=lambda kv: -kv[1])),
        "days": days,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{total} contribuições, {len(repos)} repositórios, {len(langs)} linguagens")


if __name__ == "__main__":
    main()
