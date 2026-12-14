import os

OUT = r"E:\CTF\writeup-preview\source\img\cover"
os.makedirs(OUT, exist_ok=True)

COVERS = [
    ("week1", "Week 1", "Web · Pwn · Reverse · Misc · Crypto", "#1e3a8a", "#4338ca", "#0f172a"),
    ("week2", "Week 2", "Web · Pwn", "#0f766e", "#1d4ed8", "#0b1320"),
    ("week3", "Week 3", "Web · Pwn", "#6d28d9", "#be185d", "#120a24"),
    ("week4", "Week 4", "Web", "#b45309", "#be123c", "#1a0d12"),
]

STARS = [
    (60, 50, 1.6), (140, 120, 1.1), (230, 60, 1.8), (310, 150, 1.2), (400, 40, 1.5),
    (520, 110, 1.0), (610, 55, 1.7), (700, 140, 1.2), (90, 200, 1.3), (180, 250, 1.0),
    (270, 210, 1.6), (360, 260, 1.1), (460, 190, 1.4), (560, 250, 1.0), (660, 215, 1.5),
    (740, 60, 1.1), (30, 130, 1.2), (480, 290, 1.3), (640, 300, 1.0), (120, 300, 1.4),
]

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="800" height="360" viewBox="0 0 800 360">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{c1}"/>
      <stop offset="0.55" stop-color="{c2}"/>
      <stop offset="1" stop-color="{c3}"/>
    </linearGradient>
    <radialGradient id="glow">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.22"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="800" height="360" fill="url(#bg)"/>
  <ellipse cx="620" cy="90" rx="260" ry="170" fill="url(#glow)"/>
  <g fill="#ffffff">
{stars}
  </g>
  <text x="56" y="196" font-family="'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"
        font-size="68" font-weight="700" fill="#ffffff" letter-spacing="1">{title}</text>
  <text x="58" y="246" font-family="'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"
        font-size="24" font-weight="500" fill="#ffffff" opacity="0.82">{sub}</text>
  <rect x="58" y="276" width="72" height="4" rx="2" fill="#ffffff" opacity="0.85"/>
</svg>
"""

for key, title, sub, c1, c2, c3 in COVERS:
    stars = "\n".join(
        '    <circle cx="%d" cy="%d" r="%.1f" opacity="%.2f"/>' % (x, y, r, 0.35 + (r / 1.8) * 0.45)
        for x, y, r in STARS
    )
    svg = TEMPLATE.format(c1=c1, c2=c2, c3=c3, stars=stars, title=title, sub=sub)
    path = os.path.join(OUT, key + ".svg")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("cover:", path)
