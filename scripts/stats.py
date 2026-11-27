"""Writes stats.svg from the GitHub contribution counts of the last 12 months."""
import json
import os
import urllib.request

QUERY = """{ viewer { contributionsCollection {
  contributionCalendar { totalContributions }
  totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions
} } }"""

FONT = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY}).encode(),
        headers={"Authorization": f"bearer {os.environ['GH_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)["data"]["viewer"]["contributionsCollection"]
    return [
        (data["contributionCalendar"]["totalContributions"], "contributions"),
        (data["totalCommitContributions"], "commits"),
        (data["totalPullRequestContributions"], "pull requests"),
        (data["totalPullRequestReviewContributions"], "code reviews"),
    ]


def render(items):
    width, height = 880, 120
    column = width / len(items)
    cells = []
    for i, (value, label) in enumerate(items):
        x = column * i + column / 2
        cells.append(
            f'<g style="animation:in .5s ease-out {0.12 * i:.2f}s both">'
            f'<text x="{x}" y="58" font-size="30" font-weight="700" fill="#f0f6fc" text-anchor="middle">{value:,}</text>'
            f'<text x="{x}" y="84" font-size="13" fill="#9198a1" text-anchor="middle">{label}</text></g>'
        )
        if i < len(items) - 1:
            cells.append(f'<line x1="{column * (i + 1)}" y1="30" x2="{column * (i + 1)}" y2="88" stroke="#30363d"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f"<style>text{{font-family:{FONT}}} @keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}</style>"
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="10" fill="#0d1117" stroke="#30363d"/>'
        + "".join(cells)
        + f'<text x="{width / 2}" y="108" font-size="11" fill="#7d8590" text-anchor="middle">last 12 months, private work included</text>'
        "</svg>\n"
    )


LIGHT = {
    "#0d1117": "#ffffff",
    "#30363d": "#d1d9e0",
    "#f0f6fc": "#1f2328",
    "#9198a1": "#59636e",
    "#7d8590": "#59636e",
}


if __name__ == "__main__":
    dark = render(fetch())
    light = dark
    for old, new in LIGHT.items():
        light = light.replace(old, new)
    for name, svg in (("stats-dark.svg", dark), ("stats-light.svg", light)):
        with open(name, "w") as file:
            file.write(svg)
