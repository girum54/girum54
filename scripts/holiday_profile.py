#!/usr/bin/env python3
"""Generate girum54 profile README.md and light/dark SVG banners for the active Ethiopian/seasonal holiday.

Usage:
  python3 scripts/holiday_profile.py                    # uses today in EAT (UTC+3)
  python3 scripts/holiday_profile.py --date 2027-01-07  # preview a specific date
  python3 scripts/holiday_profile.py --theme enkutatash # force a specific theme
"""
from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EAT = dt.timezone(dt.timedelta(hours=3))


def fasika_date(year: int) -> dt.date:
    """Ethiopian Orthodox Easter (Fasika) via Meeus Julian algorithm (+13d for 1900-2099)."""
    a = year % 4
    b = year % 7
    c = year % 19
    d = (19 * c + 15) % 30
    e = (2 * a + 4 * b - d + 34) % 7
    month = (d + e + 114) // 31
    day = ((d + e + 114) % 31) + 1
    return dt.date(year, month, day) + dt.timedelta(days=13)


def holiday_windows(year: int) -> list[tuple[str, dt.date, dt.date]]:
    eth_shift = 1 if year % 4 == 3 else 0
    timket_day = 20 if year % 4 == 0 else 19
    fasika = fasika_date(year)
    enkutatash = dt.date(year, 9, 11 + eth_shift)
    meskel = dt.date(year, 9, 27 + eth_shift)
    return [
        ("christmas", dt.date(year, 1, 1), dt.date(year, 1, 2)),
        ("genna", dt.date(year, 1, 4), dt.date(year, 1, 10)),
        ("timket", dt.date(year, 1, timket_day - 2), dt.date(year, 1, timket_day + 2)),
        ("fasika", fasika - dt.timedelta(days=2), fasika + dt.timedelta(days=3)),
        ("enkutatash", enkutatash - dt.timedelta(days=3), enkutatash + dt.timedelta(days=3)),
        ("meskel", meskel - dt.timedelta(days=2), meskel + dt.timedelta(days=2)),
        ("christmas", dt.date(year, 12, 20), dt.date(year, 12, 31)),
    ]


def resolve_theme(today: dt.date) -> str:
    for theme_id, start, end in holiday_windows(today.year):
        if start <= today <= end:
            return theme_id
    return "default"


THEMES: dict[str, dict] = {
    "default": {
        "greeting": "",
        "direction": "none",
        "light_bulbs": [],
        "dark_bulbs": [],
        "light_particle": "#94a3b8",
        "dark_particle": "#f4f4f5",
        "light_spark": "#71717a",
        "dark_spark": "#e4e4e7",
        "icon_light": "",
        "icon_dark": "",
    },
    "christmas": {
        "greeting": "Happy Holidays",
        "direction": "down",
        "light_bulbs": ["#c22828", "#ca8a04", "#15803d", "#93c5fd"],
        "dark_bulbs": ["#f87171", "#facc15", "#4ade80", "#e0f2fe"],
        "light_particle": "#94a3b8",
        "dark_particle": "#f4f4f5",
        "light_spark": "#ca8a04",
        "dark_spark": "#fde047",
        "icon_light": '<path d="M10 10C7.5 6.8 4.2 6.2 2.5 8.5c2.2 1.2 4.1 2.4 7.5 1.5z" fill="#15803d"/><path d="M10 10c2.5-3.2 5.8-3.8 7.5-1.5-2.2 1.2-4.1 2.4-7.5 1.5z" fill="#15803d" opacity="0.85"/><circle cx="10" cy="11.5" r="2.1" fill="#c22828"/><circle cx="8" cy="9.2" r="1.7" fill="#c22828"/><circle cx="12" cy="9.2" r="1.7" fill="#c22828"/><circle cx="10" cy="3.8" r="1.2" fill="#ca8a04"/>',
        "icon_dark": '<path d="M10 10C7.5 6.8 4.2 6.2 2.5 8.5c2.2 1.2 4.1 2.4 7.5 1.5z" fill="#4ade80"/><path d="M10 10c2.5-3.2 5.8-3.8 7.5-1.5-2.2 1.2-4.1 2.4-7.5 1.5z" fill="#4ade80" opacity="0.85"/><circle cx="10" cy="11.5" r="2.1" fill="#f87171"/><circle cx="8" cy="9.2" r="1.7" fill="#f87171"/><circle cx="12" cy="9.2" r="1.7" fill="#f87171"/><circle cx="10" cy="3.8" r="1.2" fill="#facc15"/>',
    },
    "genna": {
        "greeting": "Melkam Genna",
        "direction": "down",
        "light_bulbs": ["#b45309", "#15803d", "#ca8a04", "#b91c1c"],
        "dark_bulbs": ["#facc15", "#4ade80", "#fde68a", "#f87171"],
        "light_particle": "#d97706",
        "dark_particle": "#fef3c7",
        "light_spark": "#b45309",
        "dark_spark": "#facc15",
        "icon_light": '<path d="M10 1.8l1.6 5.6L17.2 9l-5.6 1.6L10 16.2l-1.6-5.6L2.8 9l5.6-1.6z" fill="#15803d"/><circle cx="10" cy="9" r="1.9" fill="#b45309"/>',
        "icon_dark": '<path d="M10 1.8l1.6 5.6L17.2 9l-5.6 1.6L10 16.2l-1.6-5.6L2.8 9l5.6-1.6z" fill="#facc15"/><circle cx="10" cy="9" r="1.9" fill="#f87171"/>',
    },
    "timket": {
        "greeting": "Melkam Timket",
        "direction": "down",
        "light_bulbs": ["#0284c7", "#ca8a04", "#15803d", "#b91c1c"],
        "dark_bulbs": ["#38bdf8", "#facc15", "#4ade80", "#f87171"],
        "light_particle": "#0ea5e9",
        "dark_particle": "#7dd3fc",
        "light_spark": "#ca8a04",
        "dark_spark": "#fde047",
        "icon_light": '<path d="M10 2.5C10 2.5 4.8 8.6 4.8 12.2a5.2 5.2 0 0 0 10.4 0C15.2 8.6 10 2.5 10 2.5z" fill="#0284c7"/><circle cx="14.8" cy="5.2" r="1.3" fill="#ca8a04"/>',
        "icon_dark": '<path d="M10 2.5C10 2.5 4.8 8.6 4.8 12.2a5.2 5.2 0 0 0 10.4 0C15.2 8.6 10 2.5 10 2.5z" fill="#38bdf8"/><circle cx="14.8" cy="5.2" r="1.3" fill="#facc15"/>',
    },
    "fasika": {
        "greeting": "Melkam Fasika",
        "direction": "up",
        "light_bulbs": ["#ca8a04", "#15803d", "#b91c1c", "#d97706"],
        "dark_bulbs": ["#fde047", "#4ade80", "#f87171", "#fef08a"],
        "light_particle": "#d97706",
        "dark_particle": "#fde68a",
        "light_spark": "#b45309",
        "dark_spark": "#fef08a",
        "icon_light": '<path d="M10 2.2v15.6M4.2 8.2h11.6" stroke="#15803d" stroke-width="2.1" stroke-linecap="round"/><circle cx="10" cy="8.2" r="2.2" fill="#ca8a04"/>',
        "icon_dark": '<path d="M10 2.2v15.6M4.2 8.2h11.6" stroke="#facc15" stroke-width="2.1" stroke-linecap="round"/><circle cx="10" cy="8.2" r="2.2" fill="#f87171"/>',
    },
    "enkutatash": {
        "greeting": "Melkam Addis Amet",
        "direction": "down",
        "light_bulbs": ["#ca8a04", "#eab308", "#15803d", "#d97706"],
        "dark_bulbs": ["#facc15", "#fde047", "#4ade80", "#fef08a"],
        "light_particle": "#eab308",
        "dark_particle": "#facc15",
        "light_spark": "#15803d",
        "dark_spark": "#4ade80",
        "icon_light": '<ellipse cx="10" cy="4.8" rx="1.9" ry="3.2" fill="#eab308"/><ellipse cx="10" cy="15.2" rx="1.9" ry="3.2" fill="#eab308"/><ellipse cx="4.8" cy="10" rx="3.2" ry="1.9" fill="#eab308"/><ellipse cx="15.2" cy="10" rx="3.2" ry="1.9" fill="#eab308"/><circle cx="6.4" cy="6.4" r="1.9" fill="#eab308" opacity="0.9"/><circle cx="13.6" cy="6.4" r="1.9" fill="#eab308" opacity="0.9"/><circle cx="6.4" cy="13.6" r="1.9" fill="#eab308" opacity="0.9"/><circle cx="13.6" cy="13.6" r="1.9" fill="#eab308" opacity="0.9"/><circle cx="10" cy="10" r="2.6" fill="#78350f"/>',
        "icon_dark": '<ellipse cx="10" cy="4.8" rx="1.9" ry="3.2" fill="#facc15"/><ellipse cx="10" cy="15.2" rx="1.9" ry="3.2" fill="#facc15"/><ellipse cx="4.8" cy="10" rx="3.2" ry="1.9" fill="#facc15"/><ellipse cx="15.2" cy="10" rx="3.2" ry="1.9" fill="#facc15"/><circle cx="6.4" cy="6.4" r="1.9" fill="#facc15" opacity="0.9"/><circle cx="13.6" cy="6.4" r="1.9" fill="#facc15" opacity="0.9"/><circle cx="6.4" cy="13.6" r="1.9" fill="#facc15" opacity="0.9"/><circle cx="13.6" cy="13.6" r="1.9" fill="#facc15" opacity="0.9"/><circle cx="10" cy="10" r="2.6" fill="#78350f"/>',
    },
    "meskel": {
        "greeting": "Melkam Meskel",
        "direction": "up",
        "light_bulbs": ["#ea580c", "#ca8a04", "#b91c1c", "#15803d"],
        "dark_bulbs": ["#fb923c", "#facc15", "#f87171", "#4ade80"],
        "light_particle": "#ea580c",
        "dark_particle": "#fb923c",
        "light_spark": "#b91c1c",
        "dark_spark": "#fde047",
        "icon_light": '<path d="M10 2.4c.5 3 4.6 4.8 4.6 9.1a4.6 4.6 0 0 1-9.2 0c0-2.6 1.5-4.3 2.5-5.6.1 1.4.8 2.2 1.4 2.4-.2-2 .2-4.2.7-5.9z" fill="#ea580c"/><circle cx="10" cy="12.6" r="1.8" fill="#facc15"/>',
        "icon_dark": '<path d="M10 2.4c.5 3 4.6 4.8 4.6 9.1a4.6 4.6 0 0 1-9.2 0c0-2.6 1.5-4.3 2.5-5.6.1 1.4.8 2.2 1.4 2.4-.2-2 .2-4.2.7-5.9z" fill="#fb923c"/><circle cx="10" cy="12.6" r="1.8" fill="#fef08a"/>',
    },
}


def render_banner(theme_id: str, mode: str) -> str:
    t = THEMES[theme_id]
    dark = mode == "dark"
    festive = theme_id != "default"
    bg = "#0a0a0c" if dark else "#fafafa"
    stroke = "#222226" if dark else "#e4e4e7"
    title_c = "#f4f4f5" if dark else "#111113"
    sub_c = "#a1a1aa" if dark else "#52525b"
    role_c = "#71717a"
    wire_c = "#f4f4f5" if dark else "#18181b"
    wire_op = "0.22" if dark else "0.2"
    bulbs = t["dark_bulbs"] if dark else t["light_bulbs"]
    particle_c = t["dark_particle"] if dark else t["light_particle"]
    spark_c = t["dark_spark"] if dark else t["light_spark"]
    icon = t["icon_dark"] if dark else t["icon_light"]

    defs = ""
    glow_attr = ""
    if dark and festive:
        defs = (
            '  <defs>\n'
            '    <filter id="glow" x="-80%" y="-80%" width="260%" height="260%">\n'
            '      <feGaussianBlur stdDeviation="2.6" result="blur"/>\n'
            '      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>\n'
            '    </filter>\n'
            '  </defs>\n'
        )
        glow_attr = ' filter="url(#glow)"'

    drift_kf = (
        "0% { transform: translateY(250px); opacity: 0; } 15% { opacity: 0.78; } 85% { opacity: 0.78; } 100% { transform: translateY(-10px); opacity: 0; }"
        if t["direction"] == "up"
        else "0% { transform: translateY(-10px); opacity: 0; } 15% { opacity: 0.72; } 85% { opacity: 0.72; } 100% { transform: translateY(250px); opacity: 0; }"
    )

    lights_svg = ""
    particles_svg = ""
    if festive:
        coords = [
            (55, 23, 3.4, "t1"), (110, 17, 3.2, "t2"), (165, 23, 3.4, "t3"), (220, 16, 3.2, "t4"),
            (275, 23, 3.4, "t2"), (330, 17, 3.2, "t3"), (385, 23, 3.4, "t4"), (440, 16, 3.2, "t1"),
            (495, 23, 3.4, "t3"), (550, 17, 3.2, "t1"), (605, 23, 3.4, "t2"), (660, 16, 3.2, "t4"),
            (715, 23, 3.4, "t1"), (770, 17, 3.2, "t4"), (825, 23, 3.4, "t3"),
        ]
        bulbs_markup = "\n    ".join(
            f'<rect class="cap" x="{x-2}" y="{y-7}" width="4" height="3" rx="0.8"/>'
            f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}" fill="{bulbs[i % len(bulbs)]}"/>'
            for i, (x, y, r, cls) in enumerate(coords)
        )
        lights_svg = (
            '  <path class="wire" d="M0,10 Q55,26 110,12 Q165,26 220,11 Q275,26 330,12 Q385,26 440,11 Q495,26 550,12 Q605,26 660,11 Q715,26 770,12 Q825,26 880,10"/>\n'
            f'  <g{glow_attr}>\n    {bulbs_markup}\n  </g>\n'
        )
        particles_svg = (
            '  <g>\n'
            '    <circle class="pt s1" cx="72" cy="0" r="2.2"/>\n'
            '    <circle class="pt s2" cx="185" cy="0" r="1.6"/>\n'
            '    <circle class="pt s3" cx="340" cy="0" r="2.4"/>\n'
            '    <circle class="pt s4" cx="515" cy="0" r="1.8"/>\n'
            '    <circle class="pt s5" cx="645" cy="0" r="2.1"/>\n'
            '    <circle class="pt s6" cx="760" cy="0" r="2.5"/>\n'
            '    <circle class="pt s3" cx="825" cy="0" r="1.5"/>\n'
            '    <circle class="pt s2" cx="430" cy="0" r="2.0"/>\n'
            '    <circle class="pt s5" cx="265" cy="0" r="1.4"/>\n'
            '    <circle class="pt s1" cx="705" cy="0" r="1.7"/>\n'
            '  </g>\n'
            f'  <path class="spark"{glow_attr} d="M748 84l1.8 5.2 5.2 1.8-5.2 1.8-1.8 5.2-1.8-5.2-5.2-1.8 5.2-1.8z"/>\n'
            f'  <path class="spark g2"{glow_attr} d="M806 150l1.4 4.1 4.1 1.4-4.1 1.4-1.4 4.1-1.4-4.1-4.1-1.4 4.1-1.4z"/>\n'
            '  <path class="spark g3" d="M688 168l1.2 3.4 3.4 1.2-3.4 1.2-1.2 3.4-1.2-3.4-3.4-1.2 3.4-1.2z"/>\n'
        )

    icon_svg = f'  <g transform="translate(248, 84)">{icon}</g>\n' if icon else ""
    left_footer = t["greeting"] if festive else "Software Engineering"

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 260" width="880" height="260" role="img" aria-label="Girum Tilahun — Software Engineer">\n'
        f'{defs}'
        '  <style>\n'
        f'    .bg {{ fill: {bg}; stroke: {stroke}; stroke-width: 1; }}\n'
        f'    .wire {{ fill: none; stroke: {wire_c}; stroke-opacity: {wire_op}; stroke-width: 1.3; }}\n'
        '    .cap { fill: #71717a; opacity: 0.72; }\n'
        f'    .title {{ font: 600 28px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {title_c}; letter-spacing: -0.02em; }}\n'
        f'    .sub {{ font: 400 15px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {sub_c}; }}\n'
        f'    .role {{ font: 400 14px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {role_c}; }}\n'
        f'    .meta {{ font: 400 12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: {role_c}; }}\n'
        f'    .url {{ font: 500 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {title_c}; }}\n'
        f'    .divider {{ stroke: {stroke}; stroke-width: 1; }}\n'
        '    @keyframes twinkle { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }\n'
        f'    @keyframes drift {{ {drift_kf} }}\n'
        '    @keyframes sparkle { 0%, 100% { opacity: 0.25; } 50% { opacity: 0.95; } }\n'
        '    .t1 { animation: twinkle 2.6s ease-in-out infinite; }\n'
        '    .t2 { animation: twinkle 3.1s ease-in-out 0.7s infinite; }\n'
        '    .t3 { animation: twinkle 2.4s ease-in-out 1.3s infinite; }\n'
        '    .t4 { animation: twinkle 3.4s ease-in-out 1.9s infinite; }\n'
        f'    .pt {{ fill: {particle_c}; }}\n'
        '    .s1 { animation: drift 9s linear infinite; }\n'
        '    .s2 { animation: drift 11s linear -3s infinite; }\n'
        '    .s3 { animation: drift 8.5s linear -5s infinite; }\n'
        '    .s4 { animation: drift 12s linear -7s infinite; }\n'
        '    .s5 { animation: drift 10s linear -1.5s infinite; }\n'
        '    .s6 { animation: drift 13s linear -4s infinite; }\n'
        f'    .spark {{ fill: {spark_c}; animation: sparkle 2.8s ease-in-out infinite; }}\n'
        '    .spark.g2 { animation-delay: 1.2s; }\n'
        '    .spark.g3 { animation-delay: 2.1s; }\n'
        '    @media (prefers-reduced-motion: reduce) { .t1, .t2, .t3, .t4, .s1, .s2, .s3, .s4, .s5, .s6, .spark { animation: none; } }\n'
        '  </style>\n'
        '  <rect class="bg" x="0.5" y="0.5" width="879" height="259" rx="12"/>\n'
        f'{particles_svg}'
        f'{lights_svg}'
        '  <text class="title" x="56" y="104">Girum Tilahun</text>\n'
        f'{icon_svg}'
        '  <text class="role" x="56" y="128">Software engineer</text>\n'
        '  <text class="sub" x="56" y="164">I build and sustain production software systems — keeping them fast,</text>\n'
        '  <text class="sub" x="56" y="186">accurate, and maintainable long after launch.</text>\n'
        '  <line class="divider" x1="56" y1="208" x2="824" y2="208"/>\n'
        f'  <text class="meta" x="56" y="232">{left_footer}</text>\n'
        '  <text class="url" x="824" y="232" text-anchor="end">girum54.github.io ↗</text>\n'
        '</svg>\n'
    )


def render_readme(theme_id: str) -> str:
    greeting = THEMES[theme_id]["greeting"]
    closing = f"\n*{greeting}.*\n" if greeting else ""
    return (
        '<a href="https://girum54.github.io">\n'
        '  <picture>\n'
        '    <source media="(prefers-color-scheme: dark)" srcset="./banner-dark.svg">\n'
        '    <img src="./banner-light.svg" width="100%" alt="Girum Tilahun — Software Engineer. I build and sustain production software systems.">\n'
        '  </picture>\n'
        '</a>\n\n'
        'I build and sustain **production software systems**. Most of my day-to-day work goes into an ERP for an insurance brokerage — keeping it fast, accurate, and dependable for the people who run their business on it.\n\n'
        'Shipping a feature is only the start. I care just as much about keeping systems healthy, clear, and maintainable long after launch.\n\n'
        '### Background & Stack\n\n'
        '- **2024 — Now** · Software Engineer · Production ERP — building, maintaining, and evolving a live business system alongside a small team.\n'
        '- **Education** · MSc & BSc in Software Engineering.\n'
        '- **Stack**\n'
        '  - **Web** · TypeScript · React · Next.js · Tailwind CSS\n'
        '  - **Backend** · NestJS · PostgreSQL · Drizzle · Supabase\n'
        '  - **Mobile** · Flutter · React Native\n'
        '  - **AI** · Claude API\n'
        '  - **Delivery** · GitHub Actions · Nginx · Vitest\n'
        '\n'
        '### Contact\n\n'
        '[girumtilahun54@gmail.com](mailto:girumtilahun54@gmail.com) · [LinkedIn](https://www.linkedin.com/in/girum-tilahun-217a0b212) · [girum54.github.io](https://girum54.github.io)\n'
        f'{closing}'
    )


def write_if_changed(path: pathlib.Path, content: str) -> bool:
    prev = path.read_text(encoding="utf-8") if path.exists() else None
    if prev != content:
        path.write_text(content, encoding="utf-8")
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="Override date (YYYY-MM-DD, EAT)")
    parser.add_argument("--theme", choices=sorted(THEMES.keys()), help="Force a theme id")
    args = parser.parse_args()

    if args.theme:
        theme_id = args.theme
    elif args.date:
        theme_id = resolve_theme(dt.date.fromisoformat(args.date))
    else:
        theme_id = resolve_theme(dt.datetime.now(EAT).date())

    changed = []
    if write_if_changed(ROOT / "banner-light.svg", render_banner(theme_id, "light")):
        changed.append("banner-light.svg")
    if write_if_changed(ROOT / "banner-dark.svg", render_banner(theme_id, "dark")):
        changed.append("banner-dark.svg")
    if write_if_changed(ROOT / "README.md", render_readme(theme_id)):
        changed.append("README.md")

    if changed:
        print(f"Updated {', '.join(changed)} -> theme={theme_id}")
    else:
        print(f"Profile already on theme={theme_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
