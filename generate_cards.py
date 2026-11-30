"""
generate_cards.py
=================
Builds the animated SVG cards shown on github.com/jatavajay:

  assets/contribution-animation.svg  real contribution calendar, diagonal glow reveal
  assets/terminal-card.svg           GitHub avatar rendered as animated ASCII art
  assets/info-card.svg               neofetch-style profile card

Run locally or from .github/workflows/update-cards.yml:
    pip install Pillow
    python generate_cards.py
"""

import html
import os
import re
from io import BytesIO
from urllib.request import Request, urlopen

from PIL import Image, ImageEnhance, ImageOps

USERNAME = "jatavajay"
LEETCODE_USER = "AjayJatav"
USER_ID = 181382298
DISPLAY_NAME = "Ajay Jatav"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "assets")

BG = "#0d1117"
BORDER = "#30363d"
MUTED = "#8b949e"
TEXT = "#c9d1d9"
GREEN = "#39d353"
ACCENT = "#58a6ff"
ORANGE = "#ffa657"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def esc(s):
    return html.escape(str(s), quote=True)


def fetch(url):
    req = Request(url, headers={"User-Agent": "profile-card-generator"})
    with urlopen(req, timeout=60) as r:
        return r.read()


def write(name, svg):
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("wrote", name)


def window_chrome(w, title):
    """macOS-style terminal title bar."""
    return (
        f'<rect width="{w}" height="34" rx="12" fill="#161b22"/>'
        f'<rect y="22" width="{w}" height="12" fill="#161b22"/>'
        f'<circle cx="20" cy="17" r="6" fill="#ff5f56"/>'
        f'<circle cx="40" cy="17" r="6" fill="#ffbd2e"/>'
        f'<circle cx="60" cy="17" r="6" fill="#27c93f"/>'
        f'<text x="{w / 2}" y="21" text-anchor="middle" fill="{MUTED}" font-size="12" '
        f'font-family="{FONT}">{esc(title)}</text>'
    )


# ---------------------------------------------------------------------------
# 1. Contribution calendar animation (real data)
# ---------------------------------------------------------------------------
LEVEL_COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
LEVEL_GLOW = ["#21262d", "#3dffa0", "#57ffb0", "#8dffcc", "#c8ffe8"]


def build_contribution():
    page = fetch(f"https://github.com/users/{USERNAME}/contributions").decode("utf-8")
    cells = {}
    for m in re.finditer(r"<td[^>]*data-date=\"([\d-]+)\"[^>]*id=\"contribution-day-component-(\d+)-(\d+)\"[^>]*data-level=\"(\d)\"", page):
        _, row, col, lvl = m.groups()
        cells[(int(col), int(row))] = int(lvl)
    total = re.search(r"([\d,]+)\s+contributions\s+in the last year", page)
    total = total.group(1) if total else ""

    weeks = max(c for c, _ in cells) + 1
    sq, step, gx, gy = 11, 14, 36, 34
    w = gx + weeks * step + 16
    h = gy + 7 * step + 34
    reveal, hold = 4.5, 3.0
    period = reveal + hold
    max_diag = (weeks - 1) + 6 * 0.6

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "<style>",
        f".c{{opacity:0;animation:pop {period}s ease-out infinite}}",
        "@keyframes pop{0%{opacity:0;transform:scale(.3)}6%{opacity:1;transform:scale(1.15)}"
        "10%{transform:scale(1)}85%{opacity:1}100%{opacity:0}}",
        f".g{{opacity:0;animation:glow {period}s ease-out infinite}}",
        "@keyframes glow{0%{opacity:0}5%{opacity:1}14%{opacity:0}100%{opacity:0}}",
        "</style>",
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG}" stroke="{BORDER}"/>',
        f'<text x="{gx}" y="22" fill="{TEXT}" font-size="12" font-family="{FONT}">'
        f'<tspan fill="{GREEN}">{esc(total)}</tspan> contributions in the last year</text>',
    ]
    for i, lbl in enumerate(["", "Mon", "", "Wed", "", "Fri", ""]):
        if lbl:
            out.append(f'<text x="8" y="{gy + i * step + 9}" fill="{MUTED}" font-size="9" font-family="{FONT}">{lbl}</text>')
    for (col, row), lvl in sorted(cells.items()):
        x, y = gx + col * step, gy + row * step
        delay = ((col + row * 0.6) / max_diag) * reveal
        origin = f"transform-origin:{x + sq / 2}px {y + sq / 2}px"
        out.append(f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" rx="2" fill="{LEVEL_COLORS[0]}"/>')
        out.append(
            f'<rect class="c" style="animation-delay:{delay:.2f}s;{origin}" x="{x}" y="{y}" '
            f'width="{sq}" height="{sq}" rx="2" fill="{LEVEL_COLORS[lvl]}"/>'
        )
        if lvl >= 2:
            out.append(
                f'<rect class="g" style="animation-delay:{delay:.2f}s" x="{x - 1}" y="{y - 1}" '
                f'width="{sq + 2}" height="{sq + 2}" rx="3" fill="{LEVEL_GLOW[lvl]}" opacity="0"/>'
            )
    lx = w - 16 - 5 * step - 70
    ly = h - 14
    out.append(f'<text x="{lx}" y="{ly + 9}" fill="{MUTED}" font-size="9" font-family="{FONT}">Less</text>')
    for i, c in enumerate(LEVEL_COLORS):
        out.append(f'<rect x="{lx + 30 + i * step}" y="{ly}" width="{sq}" height="{sq}" rx="2" fill="{c}"/>')
    out.append(f'<text x="{lx + 34 + 5 * step}" y="{ly + 9}" fill="{MUTED}" font-size="9" font-family="{FONT}">More</text>')
    out.append("</svg>")
    write("contribution-animation.svg", "\n".join(out))


# ---------------------------------------------------------------------------
# 2. ASCII portrait terminal card
# ---------------------------------------------------------------------------
RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def build_terminal():
    # assets/portrait.png is the GitHub avatar with its background removed (made once with OpenCV
    # grabCut); fall back to the live avatar if it is missing.
    path = os.path.join(OUT_DIR, "portrait.png")
    if os.path.exists(path):
        img = Image.open(path).convert("L")
    else:
        img = Image.open(BytesIO(fetch(f"https://avatars.githubusercontent.com/u/{USER_ID}?s=460"))).convert("L")
    w0, h0 = img.size
    img = img.crop((int(w0 * 0.08), 0, int(w0 * 0.92), h0))
    mask = img.point(lambda v: 255 if v >= 10 else 0)
    img = ImageOps.equalize(img, mask=mask)  # bring out facial detail inside the cut-out
    img.paste(0, mask=ImageOps.invert(mask))
    cols, rows = 100, 58
    img = img.resize((cols, rows), Image.LANCZOS)
    px = img.load()
    lines = []
    for y in range(rows):
        line = ""
        for x in range(cols):
            v = px[x, y]
            if v < 10:
                line += " "  # removed background
            else:
                line += RAMP[max(2, int(((v / 255) ** 0.9) * (len(RAMP) - 1)))]
        lines.append(line)

    fs, lh, cw = 7, 8.2, 4.2
    pad_top = 52
    w = int(cols * cw + 40)
    h = int(pad_top + rows * lh + 52)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "<style>",
        ".r{opacity:0;animation:in .5s ease-out forwards}",
        "@keyframes in{from{opacity:0;transform:translateX(-12px)}to{opacity:1;transform:none}}",
        ".cur{animation:blink 1s step-end infinite}",
        "@keyframes blink{50%{opacity:0}}",
        "</style>",
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        window_chrome(w, f"{USERNAME}@github: ~$ ./portrait.sh"),
    ]
    for i, line in enumerate(lines):
        y = pad_top + i * lh
        out.append(
            f'<text class="r" style="animation-delay:{i * 0.04:.2f}s" x="20" y="{y:.1f}" fill="{TEXT}" '
            f'font-size="{fs}" font-family="{FONT}" xml:space="preserve" textLength="{cols * cw:.0f}">{esc(line)}</text>'
        )
    fy = h - 20
    done = len(lines) * 0.04 + 0.3
    out.append(
        f'<text class="r" style="animation-delay:{done:.2f}s" x="20" y="{fy}" font-size="13" font-family="{FONT}">'
        f'<tspan fill="{GREEN}">{USERNAME}@github</tspan><tspan fill="{TEXT}">:~$ whoami </tspan>'
        f'<tspan fill="{ORANGE}">{esc(DISPLAY_NAME)}</tspan></text>'
    )
    out.append(f'<rect class="cur" x="{20 + 34 * 7.8:.0f}" y="{fy - 11}" width="8" height="14" fill="{TEXT}"/>')
    out.append("</svg>")
    write("terminal-card.svg", "\n".join(out))


# ---------------------------------------------------------------------------
# 3. neofetch-style info card
# ---------------------------------------------------------------------------
INFO = [
    ("head", f"{USERNAME}@github"),
    ("rule", ""),
    ("kv", "Name", "Ajay Jatav"),
    ("kv", "Role", "Full Stack Developer"),
    ("kv", "College", "Sitare University (SRMU, Lucknow)"),
    ("kv", "Degree", "B.Tech CS · 2024 - May 2027"),
    ("kv", "Portfolio", "ajay-jatav.netlify.app"),
    ("gap", ""),
    ("sec", "Stack"),
    ("kv", "Languages", "Python, JavaScript, Java, C, SQL"),
    ("kv", "Frontend", "React, HTML5, CSS3, Tailwind"),
    ("kv", "Backend", "Flask, Node.js, REST APIs, JWT"),
    ("kv", "Data", "MySQL, SQLite, SQLAlchemy, MongoDB"),
    ("kv", "AI / ML", "PyTorch, Scikit-learn, Pandas"),
    ("kv", "Deploy", "Vercel, Render, Netlify, Docker"),
    ("gap", ""),
    ("sec", "Highlights"),
    ("li", "100% merit scholarship · Sitare Foundation"),
    ("li", "{lc_total}+ LeetCode problems solved"),
    ("li", "6+ full-stack & ML projects shipped"),
    ("li", "5 certifications (GenAI, Python, SQL...)"),
]


def build_info(stats):
    w, lh, top = 470, 21, 62
    h = top + len(INFO) * lh + 40
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "<style>",
        ".l{opacity:0;animation:up .45s ease-out forwards}",
        "@keyframes up{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}",
        ".cur{animation:blink 1s step-end infinite}@keyframes blink{50%{opacity:0}}",
        "</style>",
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        window_chrome(w, f"{USERNAME}@github: ~$ neofetch"),
    ]
    for i, item in enumerate(INFO):
        y = top + i * lh
        d = f'class="l" style="animation-delay:{0.2 + i * 0.12:.2f}s"'
        kind = item[0]
        if kind == "head":
            out.append(f'<text {d} x="22" y="{y}" fill="{GREEN}" font-size="15" font-weight="bold" font-family="{FONT}">{esc(item[1])}</text>')
        elif kind == "rule":
            out.append(f'<text {d} x="22" y="{y - 6}" fill="{MUTED}" font-size="13" font-family="{FONT}">{"-" * 46}</text>')
        elif kind == "kv":
            out.append(
                f'<text {d} x="22" y="{y}" font-size="13" font-family="{FONT}" xml:space="preserve">'
                f'<tspan fill="{ORANGE}">{esc(item[1])}</tspan><tspan x="122" fill="{TEXT}">{esc(item[2])}</tspan></text>'
            )
        elif kind == "sec":
            out.append(f'<text {d} x="22" y="{y}" fill="{ACCENT}" font-size="13" font-weight="bold" font-family="{FONT}">— {esc(item[1])}</text>')
        elif kind == "li":
            item = (kind, item[1].format(**stats))
            out.append(
                f'<text {d} x="22" y="{y}" font-size="13" font-family="{FONT}">'
                f'<tspan fill="{GREEN}">▸ </tspan><tspan fill="{TEXT}">{esc(item[1])}</tspan></text>'
            )
    y = top + len(INFO) * lh + 8
    end = 0.2 + len(INFO) * 0.12
    out.append(
        f'<text class="l" style="animation-delay:{end:.2f}s" x="22" y="{y}" font-size="13" font-family="{FONT}">'
        f'<tspan fill="{GREEN}">{USERNAME}@github</tspan><tspan fill="{TEXT}">:~$ </tspan></text>'
    )
    out.append(f'<rect class="cur" x="{22 + 20 * 7.8:.0f}" y="{y - 11}" width="8" height="14" fill="{TEXT}"/>')
    for i, c in enumerate(LEVEL_COLORS[1:] + [ACCENT, ORANGE, "#ff7b72"]):
        out.append(f'<rect class="l" style="animation-delay:{end:.2f}s" x="{w - 22 - (8 - i) * 18}" y="{y - 11}" width="16" height="14" rx="2" fill="{c}"/>')
    out.append("</svg>")
    write("info-card.svg", "\n".join(out))


# ---------------------------------------------------------------------------
# 4. Live LeetCode stats -> README badges
# ---------------------------------------------------------------------------
def fetch_leetcode():
    import json
    query = ('{matchedUser(username:"%s"){submitStats{acSubmissionNum{difficulty count}}}}' % LEETCODE_USER)
    req = Request(
        "https://leetcode.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "profile-card-generator",
                 "Referer": "https://leetcode.com"},
    )
    with urlopen(req, timeout=60) as r:
        data = json.load(r)
    counts = {d["difficulty"]: d["count"] for d in data["data"]["matchedUser"]["submitStats"]["acSubmissionNum"]}
    return {"lc_total": counts["All"], "lc_easy": counts["Easy"], "lc_medium": counts["Medium"], "lc_hard": counts["Hard"]}


def update_readme(stats):
    path = os.path.join(ROOT, "README.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    badges = "\n".join([
        "<!--LC_BADGES:START-->",
        f"[![LeetCode](https://img.shields.io/badge/LeetCode-{stats['lc_total']}+%20Solved-FFA116?style=for-the-badge&logo=leetcode&logoColor=white)](https://leetcode.com/u/{LEETCODE_USER}/)",
        f"![Easy](https://img.shields.io/badge/Easy-{stats['lc_easy']}-00B8A3?style=for-the-badge)",
        f"![Medium](https://img.shields.io/badge/Medium-{stats['lc_medium']}-FFC01E?style=for-the-badge)",
        f"![Hard](https://img.shields.io/badge/Hard-{stats['lc_hard']}-EF4743?style=for-the-badge)",
        "<!--LC_BADGES:END-->",
    ])
    text = re.sub(r"<!--LC_BADGES:START-->.*?<!--LC_BADGES:END-->", lambda _: badges, text, flags=re.S)
    text = re.sub(r"<!--LC_TOTAL_TEXT-->.*?<!--/LC_TOTAL_TEXT-->",
                  lambda _: f"<!--LC_TOTAL_TEXT-->**{stats['lc_total']}+ LeetCode**<!--/LC_TOTAL_TEXT-->", text)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("updated README.md with", stats)


if __name__ == "__main__":
    try:
        stats = fetch_leetcode()
    except Exception as exc:  # keep the last known numbers if LeetCode is unreachable
        print("LeetCode fetch failed:", exc)
        stats = None
    build_contribution()
    build_terminal()
    if not stats:
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            last = re.search(r"LeetCode-(\d+)\+%20Solved", f.read())
        stats_for_card = {"lc_total": last.group(1) if last else "200"}
    build_info(stats or stats_for_card)
    if stats:
        update_readme(stats)
