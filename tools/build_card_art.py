#!/usr/bin/env python3
"""Deterministic storybook card SVG illustrator for 36 occupations + 24 recipes."""

from __future__ import annotations

import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "life.json"
CARDS_DIR = ROOT / "book" / "assets" / "cards"

FONT = "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"

OCC_THEMES: dict[str, tuple[str, str, str, str]] = {
    "安全守护": ("#FEF2F2", "#FECACA", "#DC2626", "🛡️"),
    "文化成长": ("#EFF6FF", "#BFDBFE", "#2563EB", "📚"),
    "生活便利": ("#FFF7ED", "#FED7AA", "#EA580C", "🏠"),
    "交通出行": ("#ECFEFF", "#A5F3FC", "#0891B2", "🚆"),
    "自然休憩": ("#ECFDF5", "#A7F3D0", "#059669", "🌿"),
}

SEASON_THEMES: dict[str, tuple[str, str, str, str]] = {
    "春": ("#F0FDF4", "#BBF7D0", "#16A34A", "🌸 春季快手餐"),
    "夏": ("#FFFBEB", "#FDE68A", "#D97706", "☀️ 夏季清凉餐"),
    "秋": ("#FFF7ED", "#FED7AA", "#C2410C", "🍂 秋季丰收餐"),
    "冬": ("#EFF6FF", "#BFDBFE", "#1D4ED8", "❄️ 冬季暖胃餐"),
}


def render_occupation_svg(o: dict) -> str:
    bg, band, accent, badge_ico = OCC_THEMES.get(
        o["category"], ("#F0FDFA", "#CCFBF1", "#0891B2", "⭐")
    )
    name = escape(o["name"])
    cat = escape(o["category"])
    code = escape(o["code"])
    emoji = escape(o["emoji"])
    clue = escape(o["age3"][:26])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{name}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="{band}"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="18%" cy="16%" r="68%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="medalFine" cx="35%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#F7F1E3"/>
    </radialGradient>
  </defs>
  <rect x="3" y="3" width="434" height="244" rx="20" fill="url(#bg)" stroke="{accent}" stroke-width="1.8" stroke-opacity="0.48"/>
  <rect x="4" y="4" width="432" height="242" rx="19" fill="url(#sunGlow)"/>
  <rect x="10" y="10" width="420" height="230" rx="15" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity="0.65"/>
  <!-- Soft city skyline silhouette -->
  <path d="M18,178 L18,136 L58,136 L58,118 L94,118 L94,150 L132,150 L132,126 L168,126 L168,178 Z" fill="{accent}" opacity="0.1"/>
  <path d="M276,178 L276,132 L314,132 L314,114 L352,114 L352,144 L388,144 L388,124 L422,124 L422,178 Z" fill="{accent}" opacity="0.1"/>
  <!-- Top category & code badges -->
  <rect x="18" y="16" width="112" height="26" rx="13" fill="#FFFDF8" stroke="{accent}" stroke-width="1.3"/>
  <text x="74" y="33" text-anchor="middle" font-size="11.5" font-weight="700" fill="{accent}" font-family={FONT!r}>{badge_ico} {cat}</text>
  <rect x="358" y="16" width="64" height="26" rx="13" fill="{accent}"/>
  <text x="390" y="33" text-anchor="middle" font-size="11.5" font-weight="800" fill="#FFFDF8" font-family={FONT!r}>{code}</text>
  <!-- Center hero medallion -->
  <ellipse cx="220" cy="161" rx="44" ry="8" fill="{accent}" opacity="0.14"/>
  <circle cx="220" cy="108" r="52" fill="url(#medalFine)" stroke="{accent}" stroke-width="2.6"/>
  <circle cx="220" cy="108" r="44" fill="{bg}" stroke="{accent}" stroke-width="1.2" stroke-dasharray="4 3"/>
  <text x="220" y="126" text-anchor="middle" font-size="48" font-family={FONT!r}>{emoji}</text>
  <!-- Bottom plate -->
  <rect x="20" y="180" width="404" height="56" rx="13" fill="{accent}" opacity="0.1"/>
  <rect x="18" y="178" width="404" height="56" rx="13" fill="#FFFDF8" fill-opacity="0.96" stroke="{accent}" stroke-width="1.2" stroke-opacity="0.38"/>
  <text x="220" y="201" text-anchor="middle" font-size="17" font-weight="800" fill="#1F2937" font-family={FONT!r}>城市好朋友 · {name}</text>
  <text x="220" y="222" text-anchor="middle" font-size="11.5" font-weight="600" fill="#5D6475" font-family={FONT!r}>{clue}</text>
</svg>
'''


def render_recipe_svg(r: dict) -> str:
    bg, band, accent, season_tag = SEASON_THEMES.get(
        r["season"], ("#FFFBEB", "#FDE68A", "#D97706", "🍽️ 亲子食谱")
    )
    name = escape(r["name"])
    code = escape(r["code"])
    age = escape(str(r.get("age_label", "3+")))
    ings = [escape(x) for x in r.get("ingredients", [])[:4]]
    ing_pills = ""
    pill_colors = ["#EF4444", "#F59E0B", "#10B981", "#8B5CF6"]
    start_x = 220 - (len(ings) * 92) / 2
    for idx, ing in enumerate(ings):
        px = start_x + idx * 92 + 4
        pc = pill_colors[idx % len(pill_colors)]
        ing_pills += (
            f'<rect x="{px:.1f}" y="138" width="84" height="24" rx="12" fill="#FFFDF8" stroke="{pc}" stroke-width="1.4"/>'
            f'<text x="{px + 42:.1f}" y="154" text-anchor="middle" font-size="11" font-weight="700" fill="#374151" font-family={FONT!r}>{ing[:5]}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{name}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="{band}"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="18%" cy="16%" r="68%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="3" y="3" width="434" height="244" rx="20" fill="url(#bg)" stroke="{accent}" stroke-width="1.8" stroke-opacity="0.48"/>
  <rect x="4" y="4" width="432" height="242" rx="19" fill="url(#sunGlow)"/>
  <rect x="10" y="10" width="420" height="230" rx="15" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity="0.65"/>
  <!-- Top badges -->
  <rect x="18" y="16" width="128" height="26" rx="13" fill="#FFFDF8" stroke="{accent}" stroke-width="1.3"/>
  <text x="82" y="33" text-anchor="middle" font-size="11.5" font-weight="700" fill="{accent}" font-family={FONT!r}>{season_tag}</text>
  <rect x="292" y="16" width="130" height="26" rx="13" fill="{accent}"/>
  <text x="357" y="33" text-anchor="middle" font-size="11" font-weight="800" fill="#FFFDF8" font-family={FONT!r}>🛡️ 零明火 · {code} ({age})</text>
  <!-- Warm plate illustration -->
  <ellipse cx="220" cy="100" rx="94" ry="34" fill="{accent}" opacity="0.12"/>
  <ellipse cx="220" cy="94" rx="92" ry="34" fill="#FFFDF8" stroke="{accent}" stroke-width="2.4"/>
  <ellipse cx="220" cy="94" rx="70" ry="23" fill="{bg}" stroke="{accent}" stroke-width="1.2" stroke-dasharray="4 3"/>
  <text x="220" y="106" text-anchor="middle" font-size="36" font-family={FONT!r}>🥗</text>
  <!-- Ingredient pills -->
  {ing_pills}
  <!-- Bottom title -->
  <rect x="20" y="180" width="404" height="56" rx="13" fill="{accent}" opacity="0.1"/>
  <rect x="18" y="178" width="404" height="56" rx="13" fill="#FFFDF8" fill-opacity="0.96" stroke="{accent}" stroke-width="1.2" stroke-opacity="0.38"/>
  <text x="220" y="201" text-anchor="middle" font-size="17" font-weight="800" fill="#1F2937" font-family={FONT!r}>{name}</text>
  <text x="220" y="222" text-anchor="middle" font-size="11.5" font-weight="600" fill="#5D6475" font-family={FONT!r}>👨‍👩‍👧 大人切配掌勺 · 想想洗撕拌摆盘</text>
</svg>
'''


def build_all_cards(check: bool = False) -> list[str]:
    life = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[str, str]] = []
    for o in life["occupations"]:
        jobs.append((f"occ-{o['id']}.svg", render_occupation_svg(o)))
    for r in life["recipes"]:
        jobs.append((f"recipe-{r['id']}.svg", render_recipe_svg(r)))

    stale: list[str] = []
    for fname, svg in jobs:
        dest = CARDS_DIR / fname
        if check:
            if not dest.exists() or dest.read_text(encoding="utf-8") != svg:
                stale.append(fname)
        else:
            dest.write_text(svg, encoding="utf-8")
    return stale


if __name__ == "__main__":
    import argparse
    import sys

    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    bad = build_all_cards(check=args.check)
    if bad:
        print("CARD SVG STALE:", ", ".join(bad[:10]), file=sys.stderr)
        sys.exit(1)
    print("OK: 60 city-life card SVGs verified.")
