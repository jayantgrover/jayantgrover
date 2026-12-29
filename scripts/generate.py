#!/usr/bin/env python3
"""
Zero-dependency GitHub Profile generator.

Reads `profile.config.json` and generates:
  - assets/*-dark.svg and assets/*-light.svg (GitHub dark/light theme aware)
  - README.md (clean, portfolio-grade GitHub profile README with no invented stats)
  - preview.html (local browser preview with Dark / Light mode toggle)

Usage:
  python scripts/generate.py
"""

from __future__ import annotations

import html
import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "profile.config.json"
ASSETS_DIR = ROOT / "assets"
README_PATH = ROOT / "README.md"
PREVIEW_PATH = ROOT / "preview.html"

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def est_text_width(text: str, font_size: float = 12.0, mono: bool = False) -> float:
    """Approximate pixel width for pill sizing (slightly generous to prevent clipping)."""
    factor = 0.62 if mono else 0.56
    return len(text) * font_size * factor


def svg_wrap(width: int, height: int, body: str, defs: str = "", extra_style: str = "", title: str = "") -> str:
    title_el = f"<title>{esc(title)}</title>" if title else ""
    style_el = f"<style>{extra_style}</style>" if extra_style else ""
    defs_el = f"<defs>{defs}</defs>" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none" role="img">\n'
        f"  {title_el}\n"
        f"  {defs_el}\n"
        f"  {style_el}\n"
        f"{body}\n"
        f"</svg>\n"
    )


def build_hero_svg(cfg: dict, mode: str) -> str:
    t = cfg["theme"][mode]
    w, h = 920, 290
    opacity_glow = "0.24" if mode == "dark" else "0.13"
    contour_op = "0.16" if mode == "dark" else "0.14"
    grid_op = "0.38" if mode == "dark" else "0.55"

    defs = f"""
    <linearGradient id="bg-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['surface']}" />
      <stop offset="55%" stop-color="{t['surface_card']}" />
      <stop offset="100%" stop-color="{t['surface_alt']}" />
    </linearGradient>
    <linearGradient id="accent-line-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_1']}" />
      <stop offset="50%" stop-color="{t['accent_2']}" />
      <stop offset="100%" stop-color="{t['accent_3']}" />
    </linearGradient>
    <linearGradient id="name-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_1']}" />
      <stop offset="55%" stop-color="{t['accent_2']}" />
      <stop offset="100%" stop-color="{t['accent_3']}" />
    </linearGradient>
    <radialGradient id="glow-a-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['glow_1']}" stop-opacity="{opacity_glow}" />
      <stop offset="100%" stop-color="{t['glow_1']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="glow-b-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['glow_2']}" stop-opacity="{opacity_glow}" />
      <stop offset="100%" stop-color="{t['glow_2']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="glow-c-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['glow_3']}" stop-opacity="0.16" />
      <stop offset="100%" stop-color="{t['glow_3']}" stop-opacity="0" />
    </radialGradient>
    <pattern id="grid-{mode}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="{t['grid_line']}" stroke-width="0.7" stroke-opacity="{grid_op}" />
    </pattern>
    <clipPath id="clip-hero-{mode}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" />
    </clipPath>
    <linearGradient id="scan-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_2']}" stop-opacity="0" />
      <stop offset="50%" stop-color="{t['accent_2']}" stop-opacity="0.7" />
      <stop offset="100%" stop-color="{t['accent_2']}" stop-opacity="0" />
    </linearGradient>
    """

    style = f"""
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @keyframes drift {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50% {{ transform: translate(16px, -10px); }}
    }}
    @keyframes sweep {{
      0% {{ transform: translateX(-360px); opacity: 0; }}
      15% {{ opacity: 0.9; }}
      85% {{ opacity: 0.9; }}
      100% {{ transform: translateX(960px); opacity: 0; }}
    }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
    .drift {{ animation: drift 9s ease-in-out infinite; }}
    .sweep {{ animation: sweep 7s ease-in-out infinite; }}
    """

    # Badges row
    badge_els = []
    bx = 44
    for badge in cfg.get("badges", [])[:4]:
        bw = int(est_text_width(badge, 11.5) + 34)
        badge_els.append(
            f'    <g transform="translate({bx}, 206)">'
            f'<rect width="{bw}" height="28" rx="14" fill="{t["chip_bg"]}" stroke="{t["border"]}" stroke-width="1" />'
            f'<circle cx="14" cy="14" r="3" fill="{t["accent_2"]}" />'
            f'<text x="24" y="18" class="sans" font-size="11.5" font-weight="500" fill="{t["text_primary"]}">{esc(badge)}</text>'
            f"</g>"
        )
        bx += bw + 10

    status_text = cfg["status"]
    status_w = int(est_text_width(status_text, 11) + 40)

    # Subtle topographic contour lines inspired by GIS / spatial engineering
    contours = f"""
    <g opacity="{contour_op}" stroke="{t['contour']}" stroke-width="1.2" fill="none">
      <path d="M 590 300 C 640 220, 690 190, 760 175 C 830 160, 875 110, 935 60" />
      <path d="M 625 300 C 675 235, 720 212, 785 198 C 850 184, 895 140, 935 98" />
      <path d="M 665 300 C 710 250, 750 232, 810 218 C 865 205, 905 168, 935 135" />
      <path d="M 555 240 C 605 170, 670 155, 735 130 C 805 103, 845 55, 895 -10" stroke-dasharray="4 6" />
      <path d="M 695 95 C 735 60, 795 72, 822 108 C 848 144, 812 182, 768 170 C 724 158, 665 122, 695 95 Z" />
      <path d="M 718 104 C 745 80, 786 88, 804 112 C 822 136, 798 160, 769 152 C 740 144, 698 122, 718 104 Z" />
      <circle cx="766" cy="126" r="3" fill="{t['accent_2']}" stroke="none" />
      <circle cx="766" cy="126" r="9" stroke="{t['accent_2']}" stroke-opacity="0.6" stroke-width="1" />
    </g>
    """

    # Crosshair coordinates ornament on right side
    topo_marker = f"""
    <g transform="translate(808, 44)" opacity="0.85">
      <line x1="-22" y1="0" x2="22" y2="0" stroke="{t['border']}" stroke-width="1" />
      <line x1="0" y1="-22" x2="0" y2="22" stroke="{t['border']}" stroke-width="1" />
      <circle cx="0" cy="0" r="28" stroke="{t['border']}" stroke-width="1" stroke-dasharray="3 4" fill="none" />
      <circle cx="0" cy="0" r="18" stroke="url(#accent-line-{mode})" stroke-width="1.4" fill="{t['surface']}" fill-opacity="0.75" />
      <text x="0" y="4.5" text-anchor="middle" class="sans" font-size="12.5" font-weight="700" letter-spacing="0.5" fill="{t['text_primary']}">{esc(cfg.get('initials', 'J'))}</text>
    </g>
    """

    tagline_lines = textwrap.wrap(cfg["tagline"], width=68)[:2]
    tagline_svg = ""
    for i, line in enumerate(tagline_lines):
        tagline_svg += (
            f'  <text x="44" y="{158 + i * 21}" class="sans" font-size="14.5" '
            f'fill="{t["text_secondary"]}">{esc(line)}</text>\n'
        )

    body = f"""
  <g clip-path="url(#clip-hero-{mode})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bg-{mode})" />
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#grid-{mode})" />
    <ellipse cx="160" cy="40" rx="280" ry="180" fill="url(#glow-a-{mode})" class="drift" />
    <ellipse cx="760" cy="140" rx="290" ry="200" fill="url(#glow-b-{mode})" />
    <ellipse cx="520" cy="280" rx="240" ry="110" fill="url(#glow-c-{mode})" />
    {contours}
    <rect x="0" y="0" width="{w}" height="3" fill="url(#accent-line-{mode})" />
    <rect class="sweep" x="0" y="253" width="320" height="1.5" fill="url(#scan-{mode})" />
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" stroke="{t['border']}" stroke-width="1.2" />

  <!-- Top Status Pill -->
  <g transform="translate(44, 32)">
    <rect width="{status_w}" height="28" rx="14" fill="{t['status_bg']}" stroke="{t['status_border']}" stroke-width="1" />
    <circle cx="15" cy="14" r="3.8" fill="{t['accent_3']}" class="pulse" />
    <text x="27" y="18" class="mono" font-size="10.8" font-weight="500" fill="{t['status_text']}">{esc(status_text)}</text>
  </g>

  {topo_marker}

  <!-- Name & Role -->
  <text x="44" y="108" class="sans" font-size="40" font-weight="800" letter-spacing="-0.8" fill="{t['text_primary']}">
    {esc(cfg['display_name'])}<tspan fill="url(#name-grad-{mode})">.</tspan>
  </text>
  <text x="44" y="133" class="mono" font-size="12.5" font-weight="600" letter-spacing="0.8" fill="{t['accent_2']}">
    {esc(cfg['role'].upper())}
  </text>

  <!-- Tagline -->
{tagline_svg}
  <!-- Focus Pills -->
{chr(10).join(badge_els)}

  <!-- Bottom Meta Bar -->
  <line x1="44" y1="254" x2="{w - 44}" y2="254" stroke="{t['border_soft']}" stroke-width="1" />
  <text x="44" y="274" class="mono" font-size="10.2" letter-spacing="0.9" fill="{t['text_muted']}">{esc(cfg['focus_line'])}</text>
  <text x="{w - 44}" y="274" text-anchor="end" class="mono" font-size="10.2" fill="{t['text_muted']}">SYS // {esc(mode.upper())}</text>
"""
    return svg_wrap(w, h, body, defs=defs, extra_style=style, title=f"{cfg['display_name']} — {cfg['role']}")


def build_about_svg(cfg: dict, mode: str) -> str:
    t = cfg["theme"][mode]
    w, h = 920, 232
    defs = f"""
    <linearGradient id="ab-bar-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_1']}" />
      <stop offset="100%" stop-color="{t['accent_2']}" />
    </linearGradient>
    """
    style = f"""
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    """

    pillars_svg = []
    py = 42
    for p in cfg["focus_pillars"]:
        detail_lines = textwrap.wrap(p["detail"], width=52)[:2]
        detail_el = ""
        for idx, line in enumerate(detail_lines):
            detail_el += (
                f'<text x="58" y="{py + 30 + idx * 16}" class="sans" font-size="12" '
                f'fill="{t["text_secondary"]}">{esc(line)}</text>'
            )
        pillars_svg.append(
            f'  <g>\n'
            f'    <rect x="24" y="{py}" width="26" height="22" rx="6" fill="{t["chip_bg"]}" stroke="{t["border"]}" stroke-width="1" />\n'
            f'    <text x="37" y="{py + 15}" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="{t["accent_2"]}">{esc(p["code"])}</text>\n'
            f'    <text x="58" y="{py + 15}" class="sans" font-size="13.5" font-weight="700" fill="{t["text_primary"]}">{esc(p["title"])}</text>\n'
            f'    {detail_el}\n'
            f'  </g>'
        )
        py += 60

    # Right side code window
    spec = cfg["engineering_spec"]
    code_lines = []
    cy = 84
    entries = spec["entries"]
    for i, (key, val) in enumerate(entries):
        comma = "," if i < len(entries) - 1 else ""
        # Keep lines cleanly inside the 452px editor card (font-size 10.6 mono)
        display_val = val if len(val) <= 44 else val[:43] + "…"
        code_lines.append(
            f'  <text x="468" y="{cy}" class="mono" font-size="10.4">'
            f'<tspan fill="{t["code_key"]}">"{esc(key)}"</tspan>'
            f'<tspan fill="{t["code_punct"]}">: </tspan>'
            f'<tspan fill="{t["code_str"]}">"{esc(display_val)}"</tspan>'
            f'<tspan fill="{t["code_punct"]}">{comma}</tspan>'
            f"</text>"
        )
        cy += 22

    body = f"""
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="{t['surface_card']}" stroke="{t['border']}" stroke-width="1.2" />
  <text x="24" y="25" class="mono" font-size="10.2" font-weight="600" letter-spacing="1.2" fill="{t['accent_1']}">// CORE ENGINEERING FOCUS</text>
  <line x1="24" y1="32" x2="428" y2="32" stroke="{t['border_soft']}" stroke-width="1" />

{chr(10).join(pillars_svg)}

  <!-- Faux Editor Card -->
  <rect x="444" y="18" width="454" height="196" rx="12" fill="{t['surface_alt']}" stroke="{t['border']}" stroke-width="1" />
  <rect x="444" y="18" width="454" height="32" rx="12" fill="{t['chip_bg']}" />
  <rect x="444" y="38" width="454" height="12" fill="{t['chip_bg']}" />
  <line x1="444" y1="50" x2="898" y2="50" stroke="{t['border_soft']}" stroke-width="1" />
  <circle cx="464" cy="34" r="4.5" fill="#ef4444" fill-opacity="0.85" />
  <circle cx="479" cy="34" r="4.5" fill="#f59e0b" fill-opacity="0.85" />
  <circle cx="494" cy="34" r="4.5" fill="#10b981" fill-opacity="0.85" />
  <text x="671" y="38" text-anchor="middle" class="mono" font-size="11" fill="{t['text_secondary']}">{esc(spec['filename'])}</text>

  <text x="458" y="64" class="mono" font-size="10.4" fill="{t['code_punct']}">{{</text>
{chr(10).join(code_lines)}
  <text x="458" y="{cy}" class="mono" font-size="10.4" fill="{t['code_punct']}">}}</text>
  <rect x="444" y="18" width="120" height="2" rx="1" fill="url(#ab-bar-{mode})" />
"""
    return svg_wrap(w, h, body, defs=defs, extra_style=style, title="Core Engineering Focus")


def build_tech_stack_svg(cfg: dict, mode: str) -> str:
    t = cfg["theme"][mode]
    w = 920
    style = f"""
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    """

    cw = 434
    pad = 18
    gap = 16
    row_gap = 16

    groups = cfg["tech_stack"][:4]

    def layout_chips(group: dict) -> tuple[list[tuple[int, int, int, dict]], int]:
        placed = []
        cx = 16
        cy = 46
        max_row = 0
        for item in group["items"]:
            pw = int(est_text_width(item["name"], 11.3) + 32)
            if cx > 16 and cx + pw > cw - 14:
                cx = 16
                cy += 36
                max_row += 1
            placed.append((cx, cy, pw, item))
            cx += pw + 8
        card_h = 46 + (max_row + 1) * 28 + max_row * 8 + 18
        return placed, max(92, card_h)

    laid_out = [layout_chips(g) for g in groups]
    row1_h = max(laid_out[0][1], laid_out[1][1]) if len(laid_out) >= 2 else laid_out[0][1]
    row2_h = max(laid_out[2][1], laid_out[3][1]) if len(laid_out) >= 4 else (laid_out[2][1] if len(laid_out) == 3 else 0)
    h = pad + row1_h + (row_gap + row2_h if row2_h else 0) + pad

    positions = [
        (pad, pad, row1_h),
        (pad + cw + gap, pad, row1_h),
        (pad, pad + row1_h + row_gap, row2_h),
        (pad + cw + gap, pad + row1_h + row_gap, row2_h),
    ]

    cards_svg = []
    for idx, group in enumerate(groups):
        gx, gy, ch = positions[idx]
        accent = group["accent"]
        placed, _ = laid_out[idx]
        chips = []
        for ox, oy, pw, item in placed:
            chips.append(
                f'    <g transform="translate({gx + ox}, {gy + oy})">\n'
                f'      <rect width="{pw}" height="28" rx="8" fill="{t["chip_bg"]}" stroke="{t["border"]}" stroke-width="1" />\n'
                f'      <circle cx="13" cy="14" r="3.6" fill="{item["color"]}" />\n'
                f'      <text x="23" y="18" class="sans" font-size="11.3" font-weight="600" fill="{t["text_primary"]}">{esc(item["name"])}</text>\n'
                f"    </g>"
            )

        cards_svg.append(
            f'  <g>\n'
            f'    <rect x="{gx}" y="{gy}" width="{cw}" height="{ch}" rx="12" fill="{t["surface_alt"]}" stroke="{t["border"]}" stroke-width="1" />\n'
            f'    <rect x="{gx}" y="{gy + 16}" width="3" height="18" rx="1.5" fill="{accent}" />\n'
            f'    <text x="{gx + 16}" y="{gy + 30}" class="mono" font-size="11.2" font-weight="700" letter-spacing="0.8" fill="{t["text_primary"]}">{esc(group["category"].upper())}</text>\n'
            f'{chr(10).join(chips)}\n'
            f"  </g>"
        )

    body = f"""
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="{t['surface_card']}" stroke="{t['border']}" stroke-width="1.2" />
{chr(10).join(cards_svg)}
"""
    return svg_wrap(w, h, body, extra_style=style, title="Technical Stack Matrix")


def build_project_card_svg(project: dict, cfg: dict, mode: str) -> str:
    t = cfg["theme"][mode]
    w, h = 448, 200
    accent = project["accent"]
    defs = f"""
    <linearGradient id="pg-{project['id']}-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.95" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.15" />
    </linearGradient>
    """
    style = f"""
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    """

    desc_lines = textwrap.wrap(project["description"], width=52)[:2]
    desc_svg = "\n".join(
        f'  <text x="22" y="{95 + i * 19}" class="sans" font-size="12.5" fill="{t["text_secondary"]}">{esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    )

    chips = []
    tx = 22
    for tag in project.get("stack", [])[:4]:
        tw = int(est_text_width(tag, 10.6, mono=True) + 20)
        chips.append(
            f'  <rect x="{tx}" y="128" width="{tw}" height="23" rx="6" fill="{t["chip_bg"]}" stroke="{t["border_soft"]}" stroke-width="1" />'
            f'<text x="{tx + tw / 2:.1f}" y="143" text-anchor="middle" class="mono" font-size="10.4" fill="{t["text_primary"]}">{esc(tag)}</text>'
        )
        tx += tw + 7

    status_label = project.get("status", "Repository")
    sw = int(est_text_width(status_label, 9.5, mono=True) + 18)

    body = f"""
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t['surface_card']}" stroke="{t['border']}" stroke-width="1.2" />
  <rect x="18" y="0" width="160" height="2.5" rx="1.2" fill="url(#pg-{project['id']}-{mode})" />

  <!-- Top Tag & Arrow -->
  <text x="22" y="34" class="mono" font-size="10" font-weight="700" letter-spacing="1" fill="{accent}">{esc(project['slot_label'])}</text>
  <rect x="{w - 22 - sw - 26}" y="20" width="{sw}" height="20" rx="10" fill="{t['chip_bg']}" stroke="{t['border_soft']}" stroke-width="1" />
  <text x="{w - 22 - sw / 2 - 26:.1f}" y="33.5" text-anchor="middle" class="mono" font-size="9.3" fill="{t['text_muted']}">{esc(status_label)}</text>
  <text x="{w - 24}" y="35" text-anchor="end" class="sans" font-size="16" fill="{t['text_muted']}">↗</text>

  <!-- Title & Description -->
  <text x="22" y="68" class="sans" font-size="17" font-weight="700" fill="{t['text_primary']}">{esc(project['name'])}</text>
{desc_svg}

  <!-- Stack Pills -->
{chr(10).join(chips)}

  <!-- Footer Metadata -->
  <line x1="22" y1="164" x2="{w - 22}" y2="164" stroke="{t['border_soft']}" stroke-width="1" />
  <circle cx="28" cy="181" r="4.2" fill="{project['primary_color']}" />
  <text x="39" y="185" class="mono" font-size="11" fill="{t['text_secondary']}">{esc(project['primary_tech'])}</text>
  <text x="{w - 22}" y="185" text-anchor="end" class="mono" font-size="10.5" fill="{accent}">View Repository →</text>
"""
    return svg_wrap(w, h, body, defs=defs, extra_style=style, title=project["name"])


def build_social_pill_svg(social: dict, cfg: dict, mode: str) -> str:
    t = cfg["theme"][mode]
    label = social["label"]
    w = max(136, int(est_text_width(label, 12.5) + 64))
    h = 40
    style = f".sans {{ font-family: {FONT_SANS}; }} .mono {{ font-family: {FONT_MONO}; }}"
    body = f"""
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" fill="{t['surface_card']}" stroke="{t['border']}" stroke-width="1.2" />
  <circle cx="22" cy="20" r="5" fill="{social['color']}" />
  <text x="36" y="24.5" class="sans" font-size="12.8" font-weight="600" fill="{t['text_primary']}">{esc(label)}</text>
  <text x="{w - 16}" y="24" text-anchor="end" class="mono" font-size="11" fill="{t['text_muted']}">↗</text>
"""
    return svg_wrap(w, h, body, extra_style=style, title=label)


def build_divider_svg(cfg: dict, mode: str) -> str:
    t = cfg["theme"][mode]
    w, h = 920, 18
    defs = f"""
    <linearGradient id="div-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_1']}" stop-opacity="0" />
      <stop offset="30%" stop-color="{t['accent_1']}" stop-opacity="0.7" />
      <stop offset="50%" stop-color="{t['accent_2']}" stop-opacity="0.95" />
      <stop offset="70%" stop-color="{t['accent_3']}" stop-opacity="0.7" />
      <stop offset="100%" stop-color="{t['accent_3']}" stop-opacity="0" />
    </linearGradient>
    """
    body = f"""
  <rect x="0" y="8" width="{w}" height="1.5" rx="0.75" fill="url(#div-{mode})" />
  <circle cx="{w // 2}" cy="8.75" r="3" fill="{t['accent_2']}" />
"""
    return svg_wrap(w, h, body, defs=defs, title="Divider")


def build_footer_svg(cfg: dict, mode: str) -> str:
    t = cfg["theme"][mode]
    w, h = 920, 68
    defs = f"""
    <linearGradient id="ft-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent_1']}" stop-opacity="0" />
      <stop offset="50%" stop-color="{t['accent_2']}" stop-opacity="0.85" />
      <stop offset="100%" stop-color="{t['accent_3']}" stop-opacity="0" />
    </linearGradient>
    """
    style = f".mono {{ font-family: {FONT_MONO}; }} .sans {{ font-family: {FONT_SANS}; }}"
    body = f"""
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="{t['surface_card']}" stroke="{t['border_soft']}" stroke-width="1" />
  <rect x="180" y="0" width="560" height="1.8" fill="url(#ft-{mode})" />
  <text x="{w // 2}" y="31" text-anchor="middle" class="mono" font-size="11.2" font-weight="600" letter-spacing="0.8" fill="{t['text_primary']}">{esc(cfg['features']['footer_text'])}</text>
  <text x="{w // 2}" y="50" text-anchor="middle" class="sans" font-size="11" fill="{t['text_muted']}">Open to meaningful engineering conversations, architecture reviews, and collaborative builds.</text>
"""
    return svg_wrap(w, h, body, defs=defs, extra_style=style, title="Footer")


def picture_tag(base_name: str, alt: str, width: str | None = None) -> str:
    width_attr = f' width="{width}"' if width else ""
    return (
        f"<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="./assets/{base_name}-dark.svg">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="./assets/{base_name}-light.svg">\n'
        f'  <img alt="{esc(alt)}" src="./assets/{base_name}-dark.svg"{width_attr}>\n'
        f"</picture>"
    )


def build_readme(cfg: dict) -> str:
    u = cfg["username"]
    badges = cfg["readme_badges"]

    def badge_line(urls: list[str]) -> str:
        return " ".join(f"![]({url})" for url in urls)

    # Social pills row
    social_links = "\n".join(
        f'  <a href="{esc(s["url"])}">'
        f'<picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="./assets/social-{esc(s["id"])}-dark.svg">'
        f'<source media="(prefers-color-scheme: light)" srcset="./assets/social-{esc(s["id"])}-light.svg">'
        f'<img alt="{esc(s["label"])}" src="./assets/social-{esc(s["id"])}-dark.svg">'
        f"</picture>"
        f"</a>"
        for s in cfg["socials"]
    )

    # Project 2x2 table
    projects = cfg["projects"]
    project_rows = []
    for i in range(0, len(projects), 2):
        pair = projects[i : i + 2]
        cells = []
        for p in pair:
            cells.append(
                f'    <td width="50%" align="center">\n'
                f'      <a href="{esc(p["repo"])}">\n'
                f'        <picture>\n'
                f'          <source media="(prefers-color-scheme: dark)" srcset="./assets/{esc(p["id"])}-dark.svg">\n'
                f'          <source media="(prefers-color-scheme: light)" srcset="./assets/{esc(p["id"])}-light.svg">\n'
                f'          <img alt="{esc(p["name"])}" src="./assets/{esc(p["id"])}-dark.svg" width="100%">\n'
                f"        </picture>\n"
                f"      </a>\n"
                f"    </td>"
            )
        project_rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")

    # Project summary table below cards for clean scannability and GitHub mobile fallback
    project_bullets = "\n".join(
        f"| **{p['name']}** | {p['slot_label']} | `{'`, `'.join(p['stack'])}` | [Repository]({p['repo']}) |"
        for p in projects
    )

    contact_rows = "\n".join(
        f'| **{s["label"]}** | [{s["handle"]}]({s["url"]}) |'
        for s in cfg["socials"]
    )

    projects_section_inner = f"""## Featured Projects

<table width="100%" align="center">
{chr(10).join(project_rows)}
</table>

| Project | Domain | Stack | Link |
| :--- | :--- | :--- | :--- |
{project_bullets}

<br />

<div align="center">
{picture_tag("divider", "Section Divider", width="100%")}
</div>"""

    if cfg["features"].get("show_projects", True):
        projects_block = f"\n{projects_section_inner}\n"
    else:
        # Escape any accidental '--' inside commented markup for valid HTML comments
        safe_inner = projects_section_inner.replace("--", "- -")
        projects_block = (
            "\n<!-- Featured Projects (hidden until projects are pushed — set \"show_projects\": true in profile.config.json or uncomment below)\n"
            f"{safe_inner}\n"
            "-->\n"
        )
    trophies_block = ""
    if cfg["features"].get("show_trophies", True):
        trophies_block = f"""
<p align="center">
  <img src="https://github-profile-trophy.vercel.app/?username={u}&theme=tokyonight&no-frame=true&no-bg=true&margin-w=10&margin-h=8&row=1&column=6" alt="GitHub Trophies" />
</p>
"""

    activity_block = ""
    if cfg["features"].get("show_activity_graph", True):
        activity_block = f"""
<p align="center">
  <img width="100%" src="https://github-readme-activity-graph.vercel.app/graph?username={u}&bg_color=0d1117&color=94a3b8&line=22d3ee&point=818cf8&area=true&area_color=1e293b&hide_border=true&custom_title=Contribution%20Activity%20Graph" alt="Contribution Activity Graph" />
</p>
"""

    return f"""<!-- Auto-generated by scripts/generate.py from profile.config.json -->
<!-- Update profile.config.json, then run: python scripts/generate.py -->

<div align="center">
{picture_tag("hero", f"{cfg['display_name']} — {cfg['role']}", width="100%")}
</div>

<br />

<p align="center">
{social_links}
</p>

<div align="center">
{picture_tag("divider", "Section Divider", width="100%")}
</div>

## About Me

{cfg['about_summary']}

- **Desktop & GIS Engineering** — Designing responsive PyQt6 / PyQt applications and custom QGIS plugins tailored to real operational workflows.
- **Database & Spatial Data Systems** — Building PostgreSQL / PostGIS schemas, writing optimized SQL, and tuning queries for reliability and scale.
- **Application Architecture & Integration** — Developing .NET / C# and Flask applications with clean API integration and maintainable software architecture.

<div align="center">
{picture_tag("about", "Core Engineering Focus", width="100%")}
</div>

<br />

<div align="center">
{picture_tag("divider", "Section Divider", width="100%")}
</div>

## Technical Stack

<div align="center">
{picture_tag("tech-stack", "Technical Stack Matrix", width="100%")}
</div>

<br />

| Category | Technologies |
| :--- | :--- |
| **Programming Languages** | {badge_line(badges['languages'])} |
| **Frameworks & UI** | {badge_line(badges['frameworks'])} |
| **Databases & Optimization** | {badge_line(badges['databases'])} |
| **GIS & Geospatial Tools** | {badge_line(badges['gis_tools'])} |
| **Development & Architecture** | {badge_line(badges['dev_tools'])} |

<br />

<div align="center">
{picture_tag("divider", "Section Divider", width="100%")}
</div>
{projects_block}
## GitHub Statistics

<p align="center">
  <img height="170" src="https://github-readme-stats.vercel.app/api?username={u}&show_icons=true&hide_border=true&bg_color=0d1117&title_color=22d3ee&icon_color=818cf8&text_color=cbd5e1&ring_color=34d399&include_all_commits=true" alt="GitHub Stats" />
  &nbsp;
  <img height="170" src="https://github-readme-stats.vercel.app/api/top-langs/?username={u}&layout=compact&langs_count=8&hide_border=true&bg_color=0d1117&title_color=22d3ee&text_color=cbd5e1" alt="Top Languages" />
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com/?user={u}&theme=dark&hide_border=true&background=0d1117&ring=22d3ee&fire=34d399&currStreakLabel=22d3ee&sideLabels=cbd5e1&dates=64748b&currStreakNum=f8fafc&sideNums=f8fafc" alt="GitHub Streak Stats" />
</p>

<br />

<div align="center">
{picture_tag("divider", "Section Divider", width="100%")}
</div>

## Developer Activity
{activity_block}
{trophies_block}
<br />

<div align="center">
{picture_tag("divider", "Section Divider", width="100%")}
</div>

## Connect

I'm always glad to connect around desktop software engineering, GIS & spatial application development, database design, and enterprise architecture.

| Channel | Link |
| :--- | :--- |
{contact_rows}

<br />

<div align="center">
{picture_tag("footer", "Profile Footer", width="100%")}
</div>
"""


def build_preview_html(cfg: dict) -> str:
    """Create a standalone local preview page with GitHub Dark / Light toggle."""
    project_cards_html = "\n".join(
        f'<a class="proj" href="{esc(p["repo"])}" target="_blank" rel="noreferrer">'
        f'<img data-dark="./assets/{esc(p["id"])}-dark.svg" data-light="./assets/{esc(p["id"])}-light.svg" '
        f'src="./assets/{esc(p["id"])}-dark.svg" alt="{esc(p["name"])}" /></a>'
        for p in cfg["projects"]
    )
    socials_html = "\n".join(
        f'<a href="{esc(s["url"])}" target="_blank" rel="noreferrer">'
        f'<img data-dark="./assets/social-{esc(s["id"])}-dark.svg" data-light="./assets/social-{esc(s["id"])}-light.svg" '
        f'src="./assets/social-{esc(s["id"])}-dark.svg" alt="{esc(s["label"])}" /></a>'
        for s in cfg["socials"]
    )

    preview_projects_inner = f"""    <h2>Featured Projects</h2>
    <div class="note">
      Template slots &mdash; update project names, descriptions, and repository URLs in <code>profile.config.json</code>. No fake stats or invented repositories are included.
    </div>
    <div class="projects">
      {project_cards_html}
    </div>

    <div class="divider">
      <img data-dark="./assets/divider-dark.svg" data-light="./assets/divider-light.svg" src="./assets/divider-dark.svg" alt="Divider" />
    </div>"""
    if cfg["features"].get("show_projects", True):
        preview_projects_block = preview_projects_inner
    else:
        preview_projects_block = (
            '    <!-- Featured Projects (hidden — set "show_projects": true in profile.config.json and re-run generate.py to show)\n'
            f"{preview_projects_inner}\n"
            "    -->"
        )

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(cfg['display_name'])} — GitHub Profile Preview</title>
  <style>
    :root[data-theme="dark"] {{
      --bg: #010409;
      --paper: #0d1117;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --btn: #21262d;
      --btn-hover: #30363d;
      --accent: #22d3ee;
    }}
    :root[data-theme="light"] {{
      --bg: #f6f8fa;
      --paper: #ffffff;
      --border: #d0d7de;
      --text: #1f2328;
      --muted: #656d76;
      --btn: #f6f8fa;
      --btn-hover: #eaeef2;
      --accent: #0284c7;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 28px 16px 64px;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      transition: background 0.2s ease, color 0.2s ease;
    }}
    .topbar {{
      max-width: 960px;
      margin: 0 auto 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      font-size: 13px;
      color: var(--muted);
    }}
    .topbar code {{
      color: var(--accent);
      background: var(--paper);
      padding: 3px 8px;
      border: 1px solid var(--border);
      border-radius: 6px;
    }}
    button {{
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--btn);
      color: var(--text);
      padding: 7px 14px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
    }}
    button:hover {{ background: var(--btn-hover); }}
    .frame {{
      max-width: 960px;
      margin: 0 auto;
      background: var(--paper);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 32px;
    }}
    .frame img {{
      max-width: 100%;
      height: auto;
      display: block;
    }}
    h2 {{
      font-size: 20px;
      margin: 26px 0 12px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }}
    p {{ line-height: 1.65; color: var(--text); }}
    ul {{ line-height: 1.75; padding-left: 22px; }}
    .socials {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 10px;
      margin: 18px 0 22px;
    }}
    .projects {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
      margin-top: 14px;
    }}
    @media (max-width: 720px) {{
      .frame {{ padding: 18px; }}
      .projects {{ grid-template-columns: 1fr; }}
    }}
    .divider {{ margin: 22px 0; }}
    .note {{
      font-size: 13px;
      color: var(--muted);
      border-left: 3px solid var(--accent);
      padding: 8px 14px;
      margin: 14px 0 18px;
      background: rgba(34, 211, 238, 0.05);
      border-radius: 0 6px 6px 0;
    }}
  </style>
</head>
<body>
  <div class="topbar">
    <span>Local Preview &middot; Edit <code>profile.config.json</code> &amp; run <code>python scripts/generate.py</code></span>
    <button id="toggle" type="button">Switch to Light Mode</button>
  </div>
  <main class="frame">
    <img data-dark="./assets/hero-dark.svg" data-light="./assets/hero-light.svg" src="./assets/hero-dark.svg" alt="Hero Banner" />

    <div class="socials">
      {socials_html}
    </div>

    <div class="divider">
      <img data-dark="./assets/divider-dark.svg" data-light="./assets/divider-light.svg" src="./assets/divider-dark.svg" alt="Divider" />
    </div>

    <h2>About Me</h2>
    <p>{esc(cfg['about_summary'])}</p>
    <ul>
      <li><strong>Desktop &amp; GIS Engineering</strong> &mdash; Designing responsive PyQt6 / PyQt applications and custom QGIS plugins tailored to real operational workflows.</li>
      <li><strong>Database &amp; Spatial Data Systems</strong> &mdash; Building PostgreSQL / PostGIS schemas, writing optimized SQL, and tuning queries for reliability and scale.</li>
      <li><strong>Application Architecture &amp; Integration</strong> &mdash; Developing .NET / C# and Flask applications with clean API integration and maintainable software architecture.</li>
    </ul>
    <img data-dark="./assets/about-dark.svg" data-light="./assets/about-light.svg" src="./assets/about-dark.svg" alt="About Card" />

    <div class="divider">
      <img data-dark="./assets/divider-dark.svg" data-light="./assets/divider-light.svg" src="./assets/divider-dark.svg" alt="Divider" />
    </div>

    <h2>Technical Stack</h2>
    <img data-dark="./assets/tech-stack-dark.svg" data-light="./assets/tech-stack-light.svg" src="./assets/tech-stack-dark.svg" alt="Tech Stack Matrix" />

    <div class="divider">
      <img data-dark="./assets/divider-dark.svg" data-light="./assets/divider-light.svg" src="./assets/divider-dark.svg" alt="Divider" />
    </div>

{preview_projects_block}

    <h2>GitHub Statistics &amp; Activity</h2>
    <div class="note">
      In <code>README.md</code>, live stats, top languages, streak, activity graph, and trophies automatically pull from GitHub for <code>{esc(cfg['username'])}</code>.
    </div>

    <div class="divider">
      <img data-dark="./assets/divider-dark.svg" data-light="./assets/divider-light.svg" src="./assets/divider-dark.svg" alt="Divider" />
    </div>

    <img data-dark="./assets/footer-dark.svg" data-light="./assets/footer-light.svg" src="./assets/footer-dark.svg" alt="Footer" />
  </main>

  <script>
    const root = document.documentElement;
    const btn = document.getElementById("toggle");
    btn.addEventListener("click", () => {{
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      btn.textContent = next === "dark" ? "Switch to Light Mode" : "Switch to Dark Mode";
      document.querySelectorAll("img[data-dark]").forEach((img) => {{
        img.src = img.getAttribute(next === "dark" ? "data-dark" : "data-light");
      }});
    }});
  </script>
</body>
</html>
"""


def main() -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for mode in ("dark", "light"):
        outputs = {
            f"hero-{mode}.svg": build_hero_svg(cfg, mode),
            f"about-{mode}.svg": build_about_svg(cfg, mode),
            f"tech-stack-{mode}.svg": build_tech_stack_svg(cfg, mode),
            f"divider-{mode}.svg": build_divider_svg(cfg, mode),
            f"footer-{mode}.svg": build_footer_svg(cfg, mode),
        }
        for project in cfg["projects"]:
            outputs[f"{project['id']}-{mode}.svg"] = build_project_card_svg(project, cfg, mode)
        for social in cfg["socials"]:
            outputs[f"social-{social['id']}-{mode}.svg"] = build_social_pill_svg(social, cfg, mode)

        for filename, content in outputs.items():
            target = ASSETS_DIR / filename
            target.write_text(content, encoding="utf-8")
            written.append(target)

    README_PATH.write_text(build_readme(cfg), encoding="utf-8")
    PREVIEW_PATH.write_text(build_preview_html(cfg), encoding="utf-8")

    print(f"Generated {len(written)} SVG assets in {ASSETS_DIR.relative_to(ROOT)}")
    print(f"Generated {README_PATH.name}")
    print(f"Generated {PREVIEW_PATH.name}")


if __name__ == "__main__":
    main()
