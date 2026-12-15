"""Render private-inclusive GitHub stat cards (numbers only) to assets/stats-{dark,light}.svg."""
import json, os, urllib.request

TOKEN = os.environ["STATS_TOKEN"]
Q = """{ viewer { login name
  contributionsCollection { contributionCalendar { totalContributions } }
  pullRequests { totalCount } issues { totalCount }
  repositories(ownerAffiliations: OWNER, first: 100, orderBy:{field:STARGAZERS,direction:DESC}) {
    totalCount nodes { stargazerCount isPrivate } } } }"""
req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": Q}).encode(),
    {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-stats"})
v = json.load(urllib.request.urlopen(req))["data"]["viewer"]
repos = v["repositories"]
rows = [
    ("Contributions (last year)", v["contributionsCollection"]["contributionCalendar"]["totalContributions"]),
    ("Pull requests", v["pullRequests"]["totalCount"]),
    ("Issues", v["issues"]["totalCount"]),
    ("Repositories", repos["totalCount"]),
    ("Stars earned", sum(n["stargazerCount"] for n in repos["nodes"])),
]
THEMES = {"dark": ("#4FA36A", "#c9d1d9"), "light": ("#14532d", "#24292f")}
for name, (accent, text) in THEMES.items():
    body = "".join(
        f'<text x="30" y="{82 + i*28}" class="l">{l}</text><text x="270" y="{82 + i*28}" class="n" text-anchor="end">{n:,}</text>'
        for i, (l, n) in enumerate(rows))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="{82 + len(rows)*28 + 4}" role="img" aria-label="GitHub stats including private work">
<style>text{{font-family:'Segoe UI',Ubuntu,Sans-Serif}}.t{{font:600 18px 'Segoe UI',Ubuntu,Sans-Serif;fill:{accent}}}.l{{font-size:14px;fill:{text}}}.n{{font-size:14px;font-weight:700;fill:{text}}}.s{{font-size:11px;fill:{text};opacity:.6}}</style>
<text x="30" y="34" class="t">{v["name"] or v["login"]}'s GitHub Stats</text>
<text x="30" y="54" class="s">Includes private work (counts only)</text>
{body}</svg>'''
    open(f"assets/stats-{name}.svg", "w").write(svg)
print(rows)
