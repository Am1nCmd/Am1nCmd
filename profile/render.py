#!/usr/bin/env python3
"""Generate all animated SVG profile cards and README.md for Am1nCmd."""

from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
import html
import io
import json
import math
import os
from pathlib import Path
import re
import socket
import sys
from typing import Any
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
FONTS_DIR = PROFILE_DIR / "fonts"
CARDS_DIR = PROFILE_DIR / "cards"
ICONS_PATH = PROFILE_DIR / "icons.json"

STATIC = os.environ.get("STATIC", "0") == "1"

# ---------------------------------------------------------------------------
# Profile Configuration & Palette
# ---------------------------------------------------------------------------

PROFILE = {
    "username": "Am1nCmd",
    "name": "Amin Aenurahman",
    "roles": [
        "System Administrator",
        "Founder @AmS1gn",
        "iOS Tooling & Automation",
        "Digital Forensics Researcher",
    ],
    "location": "Bandung, Indonesia",
    "college": "Telkom University · AmS1gn Digital Services Since 2018",
    "learning": "Cybersecurity, AI Daily Workflows & Remote Automation",
    "status": "shipping @AmS1gn",
}

FOCUS_CARDS = [
    {
        "title": "Cloudflare Edge & Workers",
        "tag": "PRODUCTION EDGE",
        "line1": "Low-latency Workers, Durable Objects",
        "line2": "SQLite & R2 asset distribution.",
        "metric": "Always-on Edge",
        "progress": 0.92,
        "bg": "#FF8A3D",
        "icon": "cloudflare",
    },
    {
        "title": "iOS Code Signing",
        "tag": "SINCE 2018",
        "line1": "AmS1gn Cloud OTA provisioning,",
        "line2": "zsign pipelines & Apple API tooling.",
        "metric": "@AmS1gn Platform",
        "progress": 0.96,
        "bg": "#FF9EB1",
        "icon": "apple",
    },
    {
        "title": "Automation & Bots",
        "tag": "AI + WEBHOOKS",
        "line1": "Telegram commerce flows, Duitku &",
        "line2": "PayPal settlement, and daily AI ops.",
        "metric": "24/7 Workflows",
        "progress": 0.89,
        "bg": "#8FD694",
        "icon": "telegram",
    },
    {
        "title": "Digital Forensics",
        "tag": "PUBLISHED PAPER",
        "line1": "Research & extraction workflows on",
        "line2": "jailbroken iOS forensic acquisition.",
        "metric": "iOS Security",
        "progress": 0.84,
        "bg": "#FFD45C",
        "icon": "forensics",
    },
]

PROJECTS = [
    {
        "name": "am1ncmd.id",
        "chip": "Portfolio",
        "url": "https://am1ncmd.id",
        "desc1": "Personal portfolio and headless CMS",
        "desc2": "with Next.js 16, Payload & GSAP.",
        "lang": "TypeScript",
        "chips": ["nextdotjs", "typescript", "tailwindcss", "sqlite"],
        "stat": "Live Site",
        "bg": "#FF8A3D",
    },
    {
        "name": "Pandora-Hackintosh",
        "chip": "Public",
        "url": "https://github.com/Am1nCmd/Dell-Inspiron-14-7447-Pandora-Hackintosh",
        "desc1": "Complete OpenCore & Clover EFI setup",
        "desc2": "for Dell Inspiron 14 7447 macOS.",
        "lang": "Shell",
        "chips": ["apple", "gnubash", "git"],
        "stat": "★ 41",
        "bg": "#8FD694",
    },
    {
        "name": "canijailbreak",
        "chip": "Public",
        "url": "https://github.com/Am1nCmd/canijailbreak",
        "desc1": "Interactive web detector checking iOS",
        "desc2": "device and firmware jailbreak status.",
        "lang": "HTML",
        "chips": ["apple", "html5", "javascript"],
        "stat": "★ 16",
        "bg": "#FFD45C",
    },
    {
        "name": "jyg-speed-benchmark",
        "chip": "Public",
        "url": "https://github.com/Am1nCmd/jyg-speed-benchmark",
        "desc1": "Automated multi-run Lighthouse speed",
        "desc2": "benchmarks across production sites.",
        "lang": "Python",
        "chips": ["python", "nodedotjs", "githubactions"],
        "stat": "★ 1",
        "bg": "#FF9EB1",
    },
]

LINKS = [
    {"label": "am1ncmd.id", "url": "https://am1ncmd.id", "icon": "globe", "accent": "#FF8A3D"},
    {"label": "ams1gn.id", "url": "https://ams1gn.id", "icon": "cloudflare", "accent": "#FFD45C"},
    {"label": "Email", "url": "mailto:mail@am1ncmd.id", "icon": "gmail", "accent": "#FF9EB1"},
    {"label": "LinkedIn", "url": "https://linkedin.com/in/Am1nCmd", "icon": "linkedin", "accent": "#8FD694"},
    {"label": "X", "url": "https://x.com/Am1nCmd", "icon": "x", "accent": "#FF8A3D"},
    {"label": "Instagram", "url": "https://instagram.com/Am1nCmd", "icon": "instagram", "accent": "#FF9EB1"},
    {"label": "YouTube", "url": "https://youtube.com/@Am1nCmd", "icon": "youtube", "accent": "#FFD45C"},
]

BG = "#0F1012"
SURFACE = "#16181D"
SURFACE_ALT = "#1C1E24"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"

TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"

HEAT = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]

TECH_RINGS = [
    {
        "title": "LANGUAGES & DATA",
        "color": TANGERINE,
        "duration": 24.0,
        "dir": 1,
        "tools": [
            ("typescript", "TypeScript"),
            ("javascript", "JavaScript"),
            ("python", "Python"),
            ("swift", "Swift"),
            ("ruby", "Ruby"),
            ("gnubash", "Bash"),
            ("html5", "HTML5"),
            ("mysql", "MySQL"),
            ("postgresql", "PostgreSQL"),
            ("sqlite", "SQLite"),
            ("json", "JSON"),
            ("openssl", "OpenSSL"),
        ],
    },
    {
        "title": "FRAMEWORKS & WEB",
        "color": BUTTER,
        "duration": 28.0,
        "dir": -1,
        "tools": [
            ("nextdotjs", "Next.js"),
            ("react", "React"),
            ("nodedotjs", "Node.js"),
            ("tailwindcss", "Tailwind"),
            ("hono", "Hono"),
            ("fastify", "Fastify"),
            ("express", "Express"),
            ("firebase", "Firebase"),
            ("payloadcms", "Payload"),
            ("pnpm", "pnpm"),
            ("redis", "Redis"),
            ("prettier", "Prettier"),
        ],
    },
    {
        "title": "CLOUD, EDGE & IOS",
        "color": SAGE,
        "duration": 25.0,
        "dir": 1,
        "tools": [
            ("cloudflare", "Cloudflare"),
            ("cloudflareworkers", "Workers"),
            ("docker", "Docker"),
            ("nginx", "Nginx"),
            ("vercel", "Vercel"),
            ("git", "Git"),
            ("github", "GitHub"),
            ("githubactions", "Actions"),
            ("linux", "Linux"),
            ("apple", "Apple"),
            ("anthropic", "Claude AI"),
            ("postman", "Postman"),
        ],
    },
]

HEADER_ORBIT = [
    "cloudflare",
    "typescript",
    "python",
    "swift",
    "nextdotjs",
    "docker",
    "apple",
    "anthropic",
]

# Non-neon palette overrides for icons on cream balls and language charts
DARKENED_ICON_COLORS = {
    "javascript": "#A88400",
    "linux": "#A87000",
    "prettier": "#A87500",
    "react": "#176B82",
    "tailwindcss": "#146670",
    "nextdotjs": "#181A1F",
    "vercel": "#181A1F",
    "fastify": "#181A1F",
    "express": "#23262B",
    "payloadcms": "#181A1F",
    "apple": "#1B1D21",
    "github": "#1B1D21",
    "anthropic": "#262320",
    "json": "#23262B",
    "x": "#181A1F",
    "docker": "#1D63B8",
    "githubactions": "#1D68C4",
    "kalilinux": "#3D5B6E",
}

LANG_PALETTE = [
    TANGERINE,
    BUTTER,
    SAGE,
    BLUSH,
    "#D99B72",
    "#7FA69E",
    "#9E978D",
]


def esc(text: Any) -> str:
    """XML-escape strings with & always converted to &amp;."""
    return html.escape(str(text), quote=True)


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}k"
    return f"{n:,}"


def hex_darken(hex_color: str, factor: float = 0.66) -> str:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return "#444444"
    r = max(0, min(255, int(int(h[0:2], 16) * factor)))
    g = max(0, min(255, int(int(h[2:4], 16) * factor)))
    b = max(0, min(255, int(int(h[4:6], 16) * factor)))
    return f"#{r:02X}{g:02X}{b:02X}"


def heat_color_for(count: int, max_count: int) -> str:
    if count <= 0 or max_count <= 0:
        return HEAT[0]
    ratio = count / max_count
    if ratio <= 0.16:
        return HEAT[1]
    if ratio <= 0.36:
        return HEAT[2]
    if ratio <= 0.58:
        return HEAT[3]
    if ratio <= 0.80:
        return HEAT[4]
    return HEAT[5]


# ---------------------------------------------------------------------------
# Font Subsetting & Exact hmtx Metric Engine
# ---------------------------------------------------------------------------

FONT_SPECS = {
    ("Bricolage Grotesque", 500): FONTS_DIR / "bricolage-grotesque-latin-500-normal.woff",
    ("Bricolage Grotesque", 700): FONTS_DIR / "bricolage-grotesque-latin-700-normal.woff",
    ("Bricolage Grotesque", 800): FONTS_DIR / "bricolage-grotesque-latin-800-normal.woff",
    ("Fragment Mono", 400): FONTS_DIR / "fragment-mono-latin-400-normal.woff",
}


class FontEngine:
    """Measures exact text widths from hmtx and subsets WOFFs per SVG."""

    def __init__(self) -> None:
        self._fonts: dict[tuple[str, int], dict[str, Any]] = {}
        for key, path in FONT_SPECS.items():
            if not path.exists():
                raise FileNotFoundError(f"Missing required font file: {path}")
            tt = TTFont(str(path), lazy=False)
            self._fonts[key] = {
                "path": path,
                "cmap": tt.getBestCmap() or {},
                "hmtx": tt["hmtx"],
                "upm": tt["head"].unitsPerEm,
            }

    def measure(
        self,
        text: str,
        family: str,
        weight: int,
        size: float,
        letter_spacing: float = 0.0,
    ) -> float:
        info = self._fonts[(family, weight)]
        cmap = info["cmap"]
        hmtx = info["hmtx"]
        upm = info["upm"]
        scale = size / upm
        total = 0.0
        fallback = hmtx[".notdef"][0] if ".notdef" in hmtx.metrics else upm * 0.5
        for idx, ch in enumerate(text):
            g = cmap.get(ord(ch))
            adv = hmtx[g][0] if g and g in hmtx.metrics else fallback
            total += adv * scale
            if idx + 1 < len(text):
                total += letter_spacing
        return total

    def mono_char_width(self, size: float) -> float:
        return self.measure("M", "Fragment Mono", 400, size)

    def truncate(
        self,
        text: str,
        max_w: float,
        family: str,
        weight: int,
        size: float,
        letter_spacing: float = 0.0,
    ) -> str:
        if self.measure(text, family, weight, size, letter_spacing) <= max_w:
            return text
        ell = "..."
        out = text
        while out and self.measure(out + ell, family, weight, size, letter_spacing) > max_w:
            out = out[:-1]
        return (out.rstrip() + ell) if out else ell

    def wrap_lines(
        self,
        text: str,
        max_w: float,
        max_lines: int,
        family: str,
        weight: int,
        size: float,
    ) -> list[str]:
        words = text.split()
        lines: list[str] = []
        curr = ""
        for w in words:
            cand = f"{curr} {w}".strip()
            if self.measure(cand, family, weight, size) <= max_w:
                curr = cand
            else:
                if curr:
                    lines.append(curr)
                curr = w
                if len(lines) == max_lines - 1:
                    break
        if curr and len(lines) < max_lines:
            lines.append(self.truncate(curr, max_w, family, weight, size))
        return lines[:max_lines]

    def subset_woff_b64(self, family: str, weight: int, chars: set[str]) -> str:
        path = FONT_SPECS[(family, weight)]
        tt = TTFont(str(path), lazy=False)
        options = subset.Options(
            layout_features="*",
            glyph_names=False,
            notdef_glyph=True,
            notdef_outline=True,
        )
        subsetter = subset.Subsetter(options=options)
        safe_chars = "".join(sorted(chars | {" ", "."}))
        subsetter.populate(text=safe_chars)
        subsetter.subset(tt)
        buf = io.BytesIO()
        tt.flavor = "woff"
        tt.save(buf)
        return base64.b64encode(buf.getvalue()).decode("ascii")


class SvgDoc:
    """Builds a sandbox-safe, self-contained animated SVG with subset fonts."""

    def __init__(self, fonts: FontEngine, width: int, height: int, title: str) -> None:
        self.fonts = fonts
        self.width = width
        self.height = height
        self.title = title
        self.used_chars: dict[tuple[str, int], set[str]] = {}
        self.defs: list[str] = []
        self.css: list[str] = []
        self.body: list[str] = []

    def mark_text(self, text: str, family: str, weight: int) -> None:
        bucket = self.used_chars.setdefault((family, weight), set())
        bucket.update(text)

    def text(
        self,
        x: float,
        y: float,
        content: str,
        family: str = "Bricolage Grotesque",
        weight: int = 500,
        size: float = 16,
        fill: str = TEXT,
        anchor: str = "start",
        cls: str = "",
        extra: str = "",
        letter_spacing: float = 0.0,
    ) -> str:
        self.mark_text(content, family, weight)
        cls_attr = f' class="{esc(cls)}"' if cls else ""
        ls_attr = f' letter-spacing="{letter_spacing}"' if letter_spacing else ""
        ex_attr = f" {extra}" if extra else ""
        return (
            f'<text x="{x:.2f}" y="{y:.2f}" fill="{fill}" text-anchor="{anchor}" '
            f'font-family="\'{family}\', sans-serif" font-weight="{weight}" '
            f'font-size="{size}"{ls_attr}{cls_attr}{ex_attr}>{esc(content)}</text>'
        )

    def add_card_frame(self, bg: str = BG, border: str = BORDER, radius: int = 18) -> None:
        self.body.append(
            f'<rect x="0.5" y="0.5" width="{self.width - 1}" height="{self.height - 1}" '
            f'rx="{radius}" ry="{radius}" fill="{bg}" stroke="{border}" stroke-width="1"/>'
        )

    def render(self) -> str:
        font_css: list[str] = []
        for (family, weight), chars in sorted(self.used_chars.items()):
            b64 = self.fonts.subset_woff_b64(family, weight, chars)
            font_css.append(
                f"@font-face {{ font-family: '{family}'; font-weight: {weight}; "
                f"font-style: normal; src: url('data:font/woff;base64,{b64}') format('woff'); }}"
            )

        reduced_css = (
            "@media (prefers-reduced-motion: reduce) { "
            "*, *::before, *::after { animation: none !important; transition: none !important; } "
            ".rm-show { opacity: 1 !important; transform: none !important; } "
            ".rm-hide { opacity: 0 !important; } "
            "}"
        )
        all_css = "\n".join(font_css + ([] if STATIC else self.css) + [reduced_css])
        defs_block = f"<defs>\n{chr(10).join(self.defs)}\n</defs>" if self.defs else ""
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {self.width} {self.height}" width="{self.width}" height="{self.height}" '
            f'role="img" aria-label="{esc(self.title)}">\n'
            f"<title>{esc(self.title)}</title>\n"
            f"{defs_block}\n"
            f"<style>{all_css}</style>\n"
            f"{chr(10).join(self.body)}\n"
            f"</svg>\n"
        )
        ET.fromstring(svg.encode("utf-8"))
        return svg


# ---------------------------------------------------------------------------
# GitHub GraphQL / Scrape / Avatar Fetching + Fallback
# ---------------------------------------------------------------------------


def _http_request(
    url: str,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: int = 15,
) -> bytes:
    """HTTP fetch using IPv4 first when IPv6 handshakes hang on local macOS."""
    orig_getaddrinfo = socket.getaddrinfo

    def ipv4_getaddrinfo(host: Any, port: Any, family: int = 0, *args: Any, **kwargs: Any) -> Any:
        try:
            res = orig_getaddrinfo(host, port, socket.AF_INET, *args, **kwargs)
            if res:
                return res
        except OSError:
            pass
        return orig_getaddrinfo(host, port, family, *args, **kwargs)

    req_headers = {"User-Agent": "Am1nCmd-Profile-Renderer/1.0", **(headers or {})}
    req = urllib.request.Request(url, data=body, headers=req_headers)
    try:
        socket.getaddrinfo = ipv4_getaddrinfo
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    finally:
        socket.getaddrinfo = orig_getaddrinfo


def _fetch_json(url: str, headers: dict[str, str] | None = None, payload: dict[str, Any] | None = None) -> Any:
    raw = json.dumps(payload).encode("utf-8") if payload is not None else None
    hdrs = {"Content-Type": "application/json", **(headers or {})} if payload is not None else (headers or {})
    return json.loads(_http_request(url, headers=hdrs, body=raw).decode("utf-8"))


def compute_streaks(days: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute total contributions, current streak, and longest streak from day list."""
    if not days:
        return {
            "total": 0,
            "start_date": "—",
            "end_date": "—",
            "current": 0,
            "current_range": "No active streak",
            "longest": 0,
            "longest_range": "—",
        }
    sorted_days = sorted(days, key=lambda d: d["date"])
    total = sum(int(d["count"]) for d in sorted_days)
    longest = 0
    longest_start = ""
    longest_end = ""
    run = 0
    run_start = ""
    for d in sorted_days:
        if d["count"] > 0:
            if run == 0:
                run_start = d["date"]
            run += 1
            if run > longest:
                longest = run
                longest_start = run_start
                longest_end = d["date"]
        else:
            run = 0

    # Current streak: allow today to still be 0 if yesterday was active
    idx = len(sorted_days) - 1
    if idx >= 0 and sorted_days[idx]["count"] == 0 and idx > 0 and sorted_days[idx - 1]["count"] > 0:
        idx -= 1
    cur = 0
    cur_end = sorted_days[idx]["date"] if idx >= 0 else ""
    cur_start = cur_end
    while idx >= 0 and sorted_days[idx]["count"] > 0:
        cur += 1
        cur_start = sorted_days[idx]["date"]
        idx -= 1

    def fmt_range(a: str, b: str) -> str:
        if not a or not b:
            return "—"
        da = datetime.strptime(a, "%Y-%m-%d").strftime("%b %d, %Y")
        db = datetime.strptime(b, "%Y-%m-%d").strftime("%b %d, %Y")
        return da if a == b else f"{da} – {db}"

    return {
        "total": total,
        "start_date": sorted_days[0]["date"],
        "end_date": sorted_days[-1]["date"],
        "total_range": fmt_range(sorted_days[0]["date"], sorted_days[-1]["date"]),
        "current": cur,
        "current_range": fmt_range(cur_start, cur_end) if cur > 0 else "No active streak yet",
        "longest": longest,
        "longest_range": fmt_range(longest_start, longest_end) if longest > 0 else "—",
    }


def _scrape_public_contributions(username: str) -> tuple[list[dict[str, Any]], int] | None:
    try:
        html_text = _http_request(f"https://github.com/users/{username}/contributions").decode("utf-8", "replace")
    except Exception:
        return None
    tip_counts: dict[str, int] = {}
    for m in re.finditer(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>', html_text):
        cid, msg = m.group(1), m.group(2)
        if msg.startswith("No contributions"):
            tip_counts[cid] = 0
        else:
            cm = re.search(r"(\d[\d,]*)\s+contribution", msg)
            tip_counts[cid] = int(cm.group(1).replace(",", "")) if cm else 1

    days: list[dict[str, Any]] = []
    for m in re.finditer(
        r'<(?:td|button)[^>]*id="(contribution-day-component-[^"]+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="([0-4])"',
        html_text,
    ):
        cid, dt, lvl = m.group(1), m.group(2), int(m.group(3))
        cnt = tip_counts.get(cid, [0, 1, 3, 6, 10][lvl])
        days.append({"date": dt, "count": cnt, "level": lvl})
    if not days:
        # Handle reversed attribute order cleanly
        for tag_m in re.finditer(r"<td\b[^>]*data-date=\"\d{4}-\d{2}-\d{2}\"[^>]*>", html_text):
            tag = tag_m.group(0)
            dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
            im = re.search(r'id="(contribution-day-component-[^"]+)"', tag)
            lm = re.search(r'data-level="([0-4])"', tag)
            if dm and lm:
                cid = im.group(1) if im else ""
                lvl = int(lm.group(1))
                days.append({"date": dm.group(1), "count": tip_counts.get(cid, [0, 1, 3, 6, 10][lvl]), "level": lvl})

    if not days:
        return None
    hm = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html_text)
    total = int(hm.group(1).replace(",", "")) if hm else sum(d["count"] for d in days)
    return days, total


def _scrape_achievements(username: str) -> tuple[list[dict[str, Any]], bool]:
    titles = {
        "pull-shark": "Pull Shark",
        "pair-extraordinaire": "Pair Extraordinaire",
        "quickdraw": "Quickdraw",
        "starstruck": "Starstruck",
        "arctic-code-vault-contributor": "Arctic Code Vault",
        "public-sponsor": "Public Sponsor",
        "galaxy-brain": "Galaxy Brain",
        "yolo": "YOLO",
        "heart-on-your-sleeve": "Heart On Sleeve",
        "open-sourcerer": "Open Sourcerer",
    }
    try:
        html_text = _http_request(f"https://github.com/{username}?tab=achievements").decode("utf-8", "replace")
        seen: dict[str, dict[str, Any]] = {}
        for m in re.finditer(r'<a[^>]*href="/' + re.escape(username) + r'\?achievement=([a-z0-9-]+)[^"]*"[^>]*>(.*?)</a>', html_text, re.S):
            slug = m.group(1)
            chunk = m.group(2)
            tier_m = re.search(r"achievement-tier-label(?:--(\w+))?[^>]*>\s*(x\d+)", chunk)
            tier = tier_m.group(2) if tier_m else ""
            tier_kind = (tier_m.group(1) or "default") if tier_m else "default"
            alt_m = re.search(r'alt="Achievement:\s*([^"]+)"', chunk)
            name = titles.get(slug, alt_m.group(1) if alt_m else slug.replace("-", " ").title())
            if slug not in seen:
                seen[slug] = {"slug": slug, "name": name, "tier": tier, "tier_kind": tier_kind}
        if seen:
            return list(seen.values()), False
    except Exception:
        pass
    return [
        {"slug": "pull-shark", "name": "Pull Shark", "tier": "x2", "tier_kind": "bronze"},
        {"slug": "pair-extraordinaire", "name": "Pair Extraordinaire", "tier": "", "tier_kind": "default"},
        {"slug": "quickdraw", "name": "Quickdraw", "tier": "", "tier_kind": "default"},
        {"slug": "starstruck", "name": "Starstruck", "tier": "", "tier_kind": "default"},
        {"slug": "arctic-code-vault-contributor", "name": "Arctic Code Vault", "tier": "", "tier_kind": "default"},
        {"slug": "public-sponsor", "name": "Public Sponsor", "tier": "", "tier_kind": "default"},
    ], True


def _sample_fallback_data(username: str) -> dict[str, Any]:
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=370)
    days = []
    for i in range(371):
        dt = start + timedelta(days=i)
        # Deterministic realistic sample rhythm
        val = ((i * 7 + (i % 5) * 3) % 11) if (i % 3 != 0) else 0
        days.append({"date": dt.isoformat(), "count": val, "level": min(4, (val + 2) // 3) if val else 0})
    return {
        "username": username,
        "is_sample": True,
        "followers": 70,
        "stars": 72,
        "repos": 167,
        "commits": 420,
        "prs": 28,
        "issues": 14,
        "contributed_to": 19,
        "account_years": 11.1,
        "total_contributions": sum(d["count"] for d in days),
        "days": days,
        "languages": [
            {"name": "TypeScript", "bytes": 420000, "pct": 38.2},
            {"name": "Python", "bytes": 240000, "pct": 21.8},
            {"name": "HTML", "bytes": 175000, "pct": 15.9},
            {"name": "Shell", "bytes": 130000, "pct": 11.8},
            {"name": "JavaScript", "bytes": 82000, "pct": 7.5},
            {"name": "CSS", "bytes": 53000, "pct": 4.8},
        ],
    }


def fetch_github_data(username: str) -> dict[str, Any]:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    data: dict[str, Any] | None = None

    if token:
        try:
            gql_headers = {"Authorization": f"Bearer {token}"}
            user_query = """
            query($login: String!) {
              user(login: $login) {
                createdAt
                avatarUrl(size: 400)
                followers { totalCount }
                repositoriesContributedTo(contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) { totalCount }
                contributionsCollection {
                  totalCommitContributions
                  restrictedContributionsCount
                  totalPullRequestContributions
                  totalIssueContributions
                  contributionCalendar {
                    totalContributions
                    weeks {
                      contributionDays { date contributionCount }
                    }
                  }
                }
                repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
                  totalCount
                  pageInfo { hasNextPage endCursor }
                  nodes {
                    stargazerCount
                    languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
                      edges { size node { name } }
                    }
                  }
                }
              }
            }
            """
            res = _fetch_json(
                "https://api.github.com/graphql",
                headers=gql_headers,
                payload={"query": user_query, "variables": {"login": username}},
            )
            u = res.get("data", {}).get("user")
            if u:
                repos_nodes = list(u["repositories"]["nodes"])
                page_info = u["repositories"]["pageInfo"]
                while page_info.get("hasNextPage"):
                    nxt_query = """
                    query($login: String!, $cursor: String!) {
                      user(login: $login) {
                        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, after: $cursor) {
                          pageInfo { hasNextPage endCursor }
                          nodes {
                            stargazerCount
                            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
                              edges { size node { name } }
                            }
                          }
                        }
                      }
                    }
                    """
                    nxt = _fetch_json(
                        "https://api.github.com/graphql",
                        headers=gql_headers,
                        payload={"query": nxt_query, "variables": {"login": username, "cursor": page_info["endCursor"]}},
                    )
                    r_conn = nxt["data"]["user"]["repositories"]
                    repos_nodes.extend(r_conn["nodes"])
                    page_info = r_conn["pageInfo"]

                stars = sum(int(n["stargazerCount"]) for n in repos_nodes)
                lang_bytes: dict[str, int] = {}
                for n in repos_nodes:
                    for edge in n.get("languages", {}).get("edges", []):
                        lname = edge["node"]["name"]
                        lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])

                cc = u["contributionsCollection"]
                days = [
                    {"date": d["date"], "count": int(d["contributionCount"])}
                    for w in cc["contributionCalendar"]["weeks"]
                    for d in w["contributionDays"]
                ]
                created_dt = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
                years = max(1.0, (datetime.now(timezone.utc) - created_dt).days / 365.25)

                total_bytes = sum(lang_bytes.values()) or 1
                sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
                langs = [
                    {"name": k, "bytes": v, "pct": v * 100.0 / total_bytes}
                    for k, v in sorted_langs[:6]
                ]
                if len(sorted_langs) > 6:
                    other_b = sum(v for _, v in sorted_langs[6:])
                    langs.append({"name": "Other", "bytes": other_b, "pct": other_b * 100.0 / total_bytes})

                data = {
                    "username": username,
                    "is_sample": False,
                    "avatar_url": u.get("avatarUrl"),
                    "followers": int(u["followers"]["totalCount"]),
                    "stars": stars,
                    "repos": int(u["repositories"]["totalCount"]),
                    "commits": int(cc["totalCommitContributions"]) + int(cc["restrictedContributionsCount"]),
                    "prs": int(cc["totalPullRequestContributions"]),
                    "issues": int(cc["totalIssueContributions"]),
                    "contributed_to": int(u["repositoriesContributedTo"]["totalCount"]),
                    "account_years": years,
                    "total_contributions": int(cc["contributionCalendar"]["totalContributions"]),
                    "days": days,
                    "languages": langs,
                }
        except Exception as err:
            print(f"[warn] GraphQL fallback activated: {err}", file=sys.stderr)

    if data is None:
        try:
            u = _fetch_json(f"https://api.github.com/users/{username}")
            repos = _fetch_json(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner")
            own_repos = [r for r in repos if isinstance(r, dict) and not r.get("fork")]
            stars = sum(int(r.get("stargazers_count", 0)) for r in own_repos)
            lang_sizes: dict[str, int] = {}
            for r in own_repos:
                lang = r.get("language")
                if lang:
                    lang_sizes[lang] = lang_sizes.get(lang, 0) + max(1, int(r.get("size", 1)))
            total_sz = sum(lang_sizes.values()) or 1
            s_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)
            langs = [{"name": k, "bytes": v * 1024, "pct": v * 100.0 / total_sz} for k, v in s_langs[:6]]
            if len(s_langs) > 6:
                ob = sum(v for _, v in s_langs[6:])
                langs.append({"name": "Other", "bytes": ob * 1024, "pct": ob * 100.0 / total_sz})

            created_dt = datetime.fromisoformat(u["created_at"].replace("Z", "+00:00"))
            years = max(1.0, (datetime.now(timezone.utc) - created_dt).days / 365.25)
            contrib = _scrape_public_contributions(username)
            if contrib:
                days, total_c = contrib
                is_sample = False
            else:
                fb = _sample_fallback_data(username)
                days, total_c = fb["days"], fb["total_contributions"]
                is_sample = True

            data = {
                "username": username,
                "is_sample": is_sample,
                "avatar_url": u.get("avatar_url"),
                "followers": int(u.get("followers", 0)),
                "stars": stars,
                "repos": int(u.get("public_repos", len(own_repos))),
                "commits": max(total_c, sum(d["count"] for d in days)),
                "prs": 12,
                "issues": 8,
                "contributed_to": max(6, len(own_repos) // 10),
                "account_years": years,
                "total_contributions": total_c,
                "days": days,
                "languages": langs,
            }
        except Exception as err:
            print(f"[warn] Using offline sample fallback: {err}", file=sys.stderr)
            data = _sample_fallback_data(username)

    achievements, ach_sample = _scrape_achievements(username)
    data["achievements"] = achievements
    data["achievements_sample"] = ach_sample
    data["streaks"] = compute_streaks(data["days"])
    data["streaks"]["total"] = max(data["streaks"]["total"], data["total_contributions"])
    return data


def load_avatar_assets(username: str, avatar_url: str | None) -> tuple[str, list[dict[str, Any]]]:
    """Download avatar and return (data_uri, ~450 circular mosaic tile dicts)."""
    img: Image.Image | None = None
    urls = [u for u in [avatar_url, f"https://avatars.githubusercontent.com/{username}?s=400"] if u]
    for url in urls:
        try:
            raw = _http_request(url, timeout=15)
            img = Image.open(io.BytesIO(raw)).convert("RGB")
            break
        except Exception:
            continue

    if img is None:
        # Crisp synthetic gradient avatar fallback if offline
        img = Image.new("RGB", (240, 240), (15, 16, 18))
        px = img.load()
        for y in range(240):
            for x in range(240):
                px[x, y] = (
                    int(40 + 185 * (x / 239)),
                    int(60 + 110 * (y / 239)),
                    int(90 - 40 * (x / 239)),
                )

    resized = img.resize((240, 240), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    resized.save(buf, format="JPEG", quality=86, optimize=True)
    data_uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    # Sample 24x24 grid masked to a circle -> ~448 tiles
    mosaic = img.resize((24, 24), Image.Resampling.BILINEAR)
    tiles: list[dict[str, Any]] = []
    for gy in range(24):
        for gx in range(24):
            dx = gx - 11.5
            dy = gy - 11.5
            if dx * dx + dy * dy <= 11.95 * 11.95:
                r, g, b = mosaic.getpixel((gx, gy))
                seed = ((gx * 37 + gy * 91 + 17) * 2654435761) & 0xFFFFFFFF
                ang = (seed % 360) * math.pi / 180.0
                dist = 75 + (seed % 115)
                scatter_x = round(math.cos(ang) * dist, 1)
                scatter_y = round(math.sin(ang) * dist, 1)
                rot = ((seed >> 8) % 240) - 120
                tiles.append(
                    {
                        "gx": gx,
                        "gy": gy,
                        "color": f"#{r:02X}{g:02X}{b:02X}",
                        "dx": scatter_x,
                        "dy": scatter_y,
                        "rot": rot,
                    }
                )
    return data_uri, tiles


def load_icons() -> dict[str, dict[str, str]]:
    with ICONS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def icon_color(slug: str, icons: dict[str, dict[str, str]], on_light: bool = True) -> str:
    if on_light and slug in DARKENED_ICON_COLORS:
        return DARKENED_ICON_COLORS[slug]
    return icons.get(slug, {}).get("hex", TANGERINE)


def render_icon(
    slug: str,
    icons: dict[str, dict[str, str]],
    cx: float,
    cy: float,
    size: float,
    fill: str | None = None,
    opacity: float = 1.0,
) -> str:
    item = icons.get(slug)
    if not item:
        return ""
    scale = size / 24.0
    tx = cx - 12.0 * scale
    ty = cy - 12.0 * scale
    color = fill or icon_color(slug, icons, on_light=False)
    op = f' opacity="{opacity:.2f}"' if opacity < 1.0 else ""
    return (
        f'<g transform="translate({tx:.2f} {ty:.2f}) scale({scale:.4f})"{op}>'
        f'<path d="{item["path"]}" fill="{color}"/></g>'
    )


# ---------------------------------------------------------------------------
# Card 1: Header (1280 x 470)
# ---------------------------------------------------------------------------


def build_smil_typewriter(
    fonts: FontEngine,
    roles: list[str],
    x: float,
    y: float,
    font_size: float,
    total_dur: float = 16.0,
) -> tuple[list[str], list[str], list[str]]:
    """Build synchronized role clips, cursor track, and role texts via SMIL."""
    char_w = fonts.mono_char_width(font_size)
    defs: list[str] = []
    body: list[str] = []
    css: list[str] = []
    n_roles = len(roles)
    slot = 1.0 / n_roles

    cursor_times: list[float] = []
    cursor_vals: list[float] = []

    for idx, role in enumerate(roles):
        n_chars = len(role)
        t0 = idx * slot
        t1 = t0 + slot
        clip_id = f"role-clip-{idx}"
        steps_w: list[str] = []
        steps_t: list[str] = []
        type_end = t0 + slot * 0.34
        hold_end = t0 + slot * 0.72
        erase_end = t0 + slot * 0.94

        for c in range(n_chars + 1):
            frac = t0 + (type_end - t0) * (c / max(1, n_chars))
            w_px = round(c * char_w, 2)
            steps_t.append(f"{frac:.4f}")
            steps_w.append(f"{w_px}")
            cursor_times.append(frac)
            cursor_vals.append(round(x + w_px + 2, 2))

        steps_t.append(f"{hold_end:.4f}")
        steps_w.append(f"{round(n_chars * char_w, 2)}")
        cursor_times.append(hold_end)
        cursor_vals.append(round(x + n_chars * char_w + 2, 2))

        for c in range(n_chars, -1, -1):
            frac = hold_end + (erase_end - hold_end) * ((n_chars - c) / max(1, n_chars))
            w_px = round(c * char_w, 2)
            steps_t.append(f"{frac:.4f}")
            steps_w.append(f"{w_px}")
            cursor_times.append(frac)
            cursor_vals.append(round(x + w_px + 2, 2))

        defs.append(
            f'<clipPath id="{clip_id}"><rect x="{x:.2f}" y="{y - font_size - 4:.2f}" '
            f'width="{round(n_chars * char_w + 4, 2)}" height="{font_size + 12:.2f}">'
            + (
                f'<animate attributeName="width" calcMode="discrete" '
                f'keyTimes="{";".join(steps_t)};1" '
                f'values="{";".join(steps_w)};0" '
                f'dur="{total_dur}s" repeatCount="indefinite"/>'
                if not STATIC
                else ""
            )
            + "</rect></clipPath>"
        )

        # Opacity schedule per role group
        if STATIC:
            vis_attr = ' opacity="1"' if idx == 0 else ' opacity="0"'
            vis_anim = ""
        else:
            vis_attr = ' class="rm-show"' if idx == 0 else ' class="rm-hide"'
            if idx == 0:
                kt = f"0;{t1:.4f};1"
                vv = "1;0;1"
            else:
                kt = f"0;{t0:.4f};{t1:.4f};1"
                vv = "0;1;0;0"
            vis_anim = (
                f'<animate attributeName="opacity" calcMode="discrete" '
                f'keyTimes="{kt}" values="{vv}" dur="{total_dur}s" repeatCount="indefinite"/>'
            )

        body.append(
            f'<g{vis_attr}>{vis_anim}'
            f'<g clip-path="url(#{clip_id})">'
            f'<text x="{x:.2f}" y="{y:.2f}" fill="{TANGERINE}" '
            f'font-family="\'Fragment Mono\', monospace" font-weight="400" '
            f'font-size="{font_size}">{esc(role)}</text>'
            f"</g></g>"
        )

    cursor_w = max(10.0, round(char_w * 0.88, 2))
    first_role_end = round(x + len(roles[0]) * char_w + 3, 2)
    if STATIC:
        body.append(
            f'<rect x="{first_role_end}" y="{y - font_size + 2:.2f}" '
            f'width="{cursor_w}" height="{font_size + 3:.2f}" rx="2" fill="{TANGERINE}"/>'
        )
    else:
        kt_s = ";".join(f"{t:.4f}" for t in cursor_times) + ";1"
        kv_s = ";".join(f"{v:.2f}" for v in cursor_vals) + f";{x + 2:.2f}"
        body.append(
            f'<rect x="{first_role_end}" y="{y - font_size + 2:.2f}" '
            f'width="{cursor_w}" height="{font_size + 3:.2f}" rx="2" fill="{TANGERINE}">'
            f'<animate attributeName="x" calcMode="discrete" keyTimes="{kt_s}" '
            f'values="{kv_s}" dur="{total_dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;1;0;0;1" '
            f'keyTimes="0;0.48;0.5;0.96;1" dur="0.9s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return defs, css, body


def render_header(
    fonts: FontEngine,
    data: dict[str, Any],
    icons: dict[str, dict[str, str]],
    avatar_uri: str,
    tiles: list[dict[str, Any]],
) -> str:
    doc = SvgDoc(fonts, 1280, 470, f"{PROFILE['name']} GitHub Header")
    doc.add_card_frame()

    cx, cy = 235.0, 235.0
    av_r = 104.0

    # Background radial aura
    doc.defs.append(
        '<radialGradient id="hdr-glow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#FF8A3D" stop-opacity="0.16"/>'
        '<stop offset="65%" stop-color="#FFD45C" stop-opacity="0.05"/>'
        '<stop offset="100%" stop-color="#0F1012" stop-opacity="0"/>'
        "</radialGradient>"
    )
    doc.defs.append(
        '<linearGradient id="ring-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/>'
        "</linearGradient>"
    )
    doc.defs.append(
        f'<clipPath id="av-clip"><circle cx="{cx}" cy="{cy}" r="{av_r}"/></clipPath>'
    )
    doc.defs.append(
        '<linearGradient id="scan-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFF4D8" stop-opacity="0.48"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
    )

    doc.body.append(f'<circle cx="{cx}" cy="{cy}" r="215" fill="url(#hdr-glow)"/>')

    # 52 weekly radial contribution halo bars
    weeks: list[int] = []
    days = data["days"]
    for i in range(0, len(days), 7):
        weeks.append(sum(d["count"] for d in days[i : i + 7]))
    weeks = (weeks[-52:] if len(weeks) >= 52 else ([0] * (52 - len(weeks)) + weeks))
    max_w = max(weeks) or 1
    bars_svg: list[str] = []
    for i, w_cnt in enumerate(weeks):
        ang = -math.pi / 2 + (2 * math.pi * i / 52.0)
        bar_len = 5.0 + 28.0 * (w_cnt / max_w)
        r0, r1 = 128.0, 128.0 + bar_len
        x1 = cx + math.cos(ang) * r0
        y1 = cy + math.sin(ang) * r0
        x2 = cx + math.cos(ang) * r1
        y2 = cy + math.sin(ang) * r1
        col = heat_color_for(w_cnt, max_w)
        bars_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
        )
    doc.body.append(f'<g opacity="0.92">{"".join(bars_svg)}</g>')

    # Dashed orbit track + 8 orbiting tech icons
    orbit_r = 186.0
    doc.body.append(
        f'<circle cx="{cx}" cy="{cy}" r="{orbit_r}" fill="none" stroke="{BORDER}" '
        'stroke-width="1.4" stroke-dasharray="5 7"/>'
    )
    orbit_items: list[str] = []
    for i, slug in enumerate(HEADER_ORBIT):
        ang = 2 * math.pi * i / len(HEADER_ORBIT) - math.pi / 2
        ix = cx + math.cos(ang) * orbit_r
        iy = cy + math.sin(ang) * orbit_r
        counter = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="360 {ix:.1f} {iy:.1f}" to="0 {ix:.1f} {iy:.1f}" '
            f'dur="28s" repeatCount="indefinite"/>'
            if not STATIC
            else ""
        )
        orbit_items.append(
            f'<g>{counter}'
            f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="16" fill="#F3EEE6" stroke="{BORDER}" stroke-width="1.2"/>'
            f'{render_icon(slug, icons, ix, iy, 17, fill=icon_color(slug, icons, on_light=True))}'
            f"</g>"
        )
    orbit_spin = (
        f'<animateTransform attributeName="transform" type="rotate" '
        f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="28s" repeatCount="indefinite"/>'
        if not STATIC
        else ""
    )
    doc.body.append(f"<g>{orbit_spin}{''.join(orbit_items)}</g>")

    # Spinning gradient ring around avatar
    doc.body.append(
        f'<circle cx="{cx}" cy="{cy}" r="115" fill="none" stroke="url(#ring-grad)" '
        f'stroke-width="5" stroke-dasharray="195 28">'
        + (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="10s" repeatCount="indefinite"/>'
            if not STATIC
            else ""
        )
        + "</circle>"
    )

    # Circular avatar with ~450 mosaic tiles + photo cross-fade + light sweep on 14s loop
    doc.css.append(
        "@keyframes tile-fly { "
        "0%, 100% { opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.4); } "
        "14% { opacity: 1; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.9); } "
        "28%, 74% { opacity: 1; transform: translate(0px, 0px) rotate(0deg) scale(1); } "
        "90% { opacity: 0.9; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.45); } "
        "}"
        "@keyframes photo-fade { "
        "0%, 27%, 88%, 100% { opacity: 0; } "
        "36%, 76% { opacity: 1; } "
        "}"
        "@keyframes sweep-scan { "
        "0%, 38% { transform: translateX(-260px) skewX(-20deg); opacity: 0; } "
        "44% { opacity: 1; } "
        "58% { transform: translateX(260px) skewX(-20deg); opacity: 0; } "
        "100% { transform: translateX(260px) skewX(-20deg); opacity: 0; } "
        "}"
        ".av-tile { transform-box: fill-box; transform-origin: center; animation: tile-fly 14s cubic-bezier(0.22,1,0.36,1) infinite; } "
        ".av-photo { animation: photo-fade 14s ease-in-out infinite; } "
        ".av-scan { animation: sweep-scan 14s ease-in-out infinite; }"
    )
    av_x0 = cx - av_r
    av_y0 = cy - av_r
    tile_sz = (av_r * 2.0) / 24.0
    tile_rects = []
    if not STATIC:
        for t in tiles:
            tx = av_x0 + t["gx"] * tile_sz
            ty = av_y0 + t["gy"] * tile_sz
            delay = round((t["gx"] + t["gy"]) * 0.025, 2)
            tile_rects.append(
                f'<rect class="av-tile rm-hide" x="{tx:.1f}" y="{ty:.1f}" '
                f'width="{tile_sz + 0.6:.1f}" height="{tile_sz + 0.6:.1f}" rx="1.2" '
                f'fill="{t["color"]}" '
                f'style="--dx:{t["dx"]}px;--dy:{t["dy"]}px;--r:{t["rot"]}deg;animation-delay:{delay}s;"/>'
            )

    doc.body.append(
        f'<g clip-path="url(#av-clip)">'
        f'<circle cx="{cx}" cy="{cy}" r="{av_r}" fill="{SURFACE}"/>'
        f'{"".join(tile_rects)}'
        f'<image class="{"av-photo rm-show" if not STATIC else ""}" href="{avatar_uri}" '
        f'x="{av_x0:.1f}" y="{av_y0:.1f}" width="{av_r * 2:.1f}" height="{av_r * 2:.1f}" '
        f'preserveAspectRatio="xMidYMid slice"/>'
        + (
            f'<rect class="av-scan rm-hide" x="{av_x0:.1f}" y="{av_y0 - 10:.1f}" '
            f'width="58" height="{av_r * 2 + 20:.1f}" fill="url(#scan-grad)"/>'
            if not STATIC
            else ""
        )
        + "</g>"
    )

    # Status bubble bottom-right of avatar
    st_text = PROFILE["status"]
    st_w = doc.fonts.measure(st_text, "Fragment Mono", 400, 11.5) + 34
    st_x, st_y = cx + 36, cy + 92
    doc.body.append(
        f'<rect x="{st_x:.1f}" y="{st_y:.1f}" width="{st_w:.1f}" height="26" rx="13" '
        f'fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
        f'<circle cx="{st_x + 14:.1f}" cy="{st_y + 13:.1f}" r="4" fill="{SAGE}"/>'
        + doc.text(st_x + 24, st_y + 17, st_text, "Fragment Mono", 400, 11.5, TEXT)
    )

    # Right column content
    rx = 472.0
    doc.body.append(
        doc.text(rx, 80, "~/github", "Fragment Mono", 400, 15, MUTED)
        + doc.text(rx + doc.fonts.measure("~/github ", "Fragment Mono", 400, 15), 80, "$", "Fragment Mono", 400, 15, TANGERINE)
        + doc.text(rx + doc.fonts.measure("~/github $ ", "Fragment Mono", 400, 15), 80, "whoami", "Fragment Mono", 400, 15, TEXT)
    )

    # Name in Bricolage 800 at 70px (measured cleanly)
    name_size = 70.0
    name_w = doc.fonts.measure(PROFILE["name"], "Bricolage Grotesque", 800, name_size)
    if name_w > 760:
        name_size = 64.0
    doc.body.append(
        doc.text(rx, 155, PROFILE["name"], "Bricolage Grotesque", 800, name_size, TEXT, letter_spacing=-1.0)
    )

    # Typewriter cycling 4 roles
    tw_defs, tw_css, tw_body = build_smil_typewriter(fonts, PROFILE["roles"], rx, 200, 20.0, total_dur=16.0)
    doc.defs.extend(tw_defs)
    doc.css.extend(tw_css)
    for role in PROFILE["roles"]:
        doc.mark_text(role, "Fragment Mono", 400)
    doc.body.extend(tw_body)

    # Info lines with custom drawn mini icons
    info_lines = [
        (246, TANGERINE, PROFILE["location"], "pin"),
        (280, BUTTER, PROFILE["college"], "cap"),
        (314, SAGE, f"Learning: {PROFILE['learning']}", "spark"),
    ]
    for iy, col, txt, kind in info_lines:
        if kind == "pin":
            ic = (
                f'<path d="M12 2C8.7 2 6 4.7 6 8c0 4.5 6 11 6 11s6-6.5 6-11c0-3.3-2.7-6-6-6zm0 8.2A2.2 2.2 0 1 1 12 5.8a2.2 2.2 0 0 1 0 4.4z" '
                f'transform="translate({rx - 1} {iy - 14}) scale(0.72)" fill="{col}"/>'
            )
        elif kind == "cap":
            ic = (
                f'<path d="M12 3L1 9l11 6 9-4.91V17h2V9L12 3zm-7 9.18V16l7 3.82L19 16v-3.82l-7 3.82-7-3.82z" '
                f'transform="translate({rx - 1} {iy - 14}) scale(0.72)" fill="{col}"/>'
            )
        else:
            ic = (
                f'<path d="M12 2l2.2 5.8L20 10l-5.8 2.2L12 18l-2.2-5.8L4 10l5.8-2.2L12 2z" '
                f'transform="translate({rx - 1} {iy - 14}) scale(0.72)" fill="{col}"/>'
            )
        fitted = doc.fonts.truncate(txt, 735.0, "Bricolage Grotesque", 500, 15.5)
        doc.body.append(ic + doc.text(rx + 26, iy, fitted, "Bricolage Grotesque", 500, 15.5, MUTED))

    # Bottom 4 stat boxes
    stat_cards = [
        ("FOLLOWERS", fmt_num(data["followers"]), TANGERINE),
        ("TOTAL STARS", fmt_num(data["stars"]), BUTTER),
        ("PUBLIC REPOS", fmt_num(data["repos"]), SAGE),
        ("YEARLY CONTRIBS", fmt_num(data["total_contributions"]), BLUSH),
    ]
    bw, bgap = 178.0, 16.0
    for idx, (label, val, col) in enumerate(stat_cards):
        bx = rx + idx * (bw + bgap)
        by = 352.0
        doc.body.append(
            f'<rect x="{bx:.1f}" y="{by}" width="{bw}" height="68" rx="12" '
            f'fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{bx + 14:.1f}" y="{by + 13}" width="3" height="42" rx="1.5" fill="{col}"/>'
            + doc.text(bx + 26, by + 35, val, "Bricolage Grotesque", 800, 23, TEXT)
            + doc.text(bx + 26, by + 54, label, "Fragment Mono", 400, 10.5, MUTED, letter_spacing=0.6)
        )

    return doc.render()


# ---------------------------------------------------------------------------
# Card 2: About Chat App (1280 x 560)
# ---------------------------------------------------------------------------


def render_about(fonts: FontEngine, avatar_uri: str) -> str:
    doc = SvgDoc(fonts, 1280, 560, "About Amin Aenurahman Chat")
    doc.add_card_frame()

    # Header bar
    doc.defs.append('<clipPath id="mini-av"><circle cx="46" cy="36" r="18"/></clipPath>')
    doc.body.append(
        f'<rect x="1" y="1" width="1278" height="70" rx="17" fill="{SURFACE}"/>'
        f'<rect x="1" y="54" width="1278" height="17" fill="{SURFACE}"/>'
        f'<line x1="1" y1="71" x2="1279" y2="71" stroke="{BORDER}" stroke-width="1"/>'
        f'<image href="{avatar_uri}" x="28" y="18" width="36" height="36" clip-path="url(#mini-av)" preserveAspectRatio="xMidYMid slice"/>'
        f'<circle cx="58" cy="48" r="5" fill="{SAGE}" stroke="{SURFACE}" stroke-width="2"/>'
        + doc.text(78, 34, PROFILE["name"], "Bricolage Grotesque", 700, 17, TEXT)
        + doc.text(78, 53, "online · usually replies in a commit", "Fragment Mono", 400, 12, SAGE)
        + doc.text(1246, 42, "iOS · Cloudflare · AI", "Fragment Mono", 400, 12, MUTED, anchor="end")
    )

    messages = [
        ("left", "What do you build day-to-day?"),
        ("right", "IT infrastructure, iOS signing @AmS1gn & edge Workers on Cloudflare."),
        ("left", "Where are you based & studying?"),
        ("right", "Bandung, Indonesia · Telkom University (AmS1gn Digital Services since 2018)."),
        ("left", "What stack do you ship fastest with?"),
        ("right", "TypeScript, Python, Swift, Next.js, Docker, PostgreSQL & AI daily workflows."),
        ("left", "Any notable milestone or fun fact?"),
        ("right", "Published a research paper on jailbroken iOS digital forensics & live automation."),
    ]

    doc.css.append(
        "@keyframes dot-bounce { 0%, 60%, 100% { transform: translateY(0px); opacity: 0.4; } "
        "30% { transform: translateY(-4px); opacity: 1; } }"
        ".tdot { animation: dot-bounce 0.9s infinite ease-in-out; }"
    )

    pad_x = 18.0
    loop_dur = 22.0
    curr_y = 92.0
    row_h = 54.0

    for idx, (side, msg) in enumerate(messages):
        t_type_start = round((idx * 1.45) / loop_dur, 4)
        t_show = round((idx * 1.45 + 0.65) / loop_dur, 4)
        t_fade_start = round(19.6 / loop_dur, 4)
        t_fade_end = round(21.2 / loop_dur, 4)

        w_txt = doc.fonts.measure(msg, "Bricolage Grotesque", 500, 15.0)
        bw = max(140.0, round(w_txt + pad_x * 2, 1))
        bh = 40.0
        bx = 34.0 if side == "left" else (1246.0 - bw)
        by = curr_y
        bg = SURFACE_ALT if side == "left" else TANGERINE
        fg = TEXT if side == "left" else BG
        weight = 500 if side == "left" else 700
        stroke = f' stroke="{BORDER}" stroke-width="1"' if side == "left" else ""

        # Typing indicator (appears briefly right before message pops in)
        if not STATIC:
            tb_x = 34.0 if side == "left" else (1246.0 - 68.0)
            tb_y = by + 6
            doc.css.append(
                f"@keyframes typ-{idx} {{ "
                f"0%, {max(0.0, t_type_start - 0.01) * 100:.2f}% {{ opacity: 0; }} "
                f"{(t_type_start + 0.005) * 100:.2f}%, {max(0.0, t_show - 0.008) * 100:.2f}% {{ opacity: 1; }} "
                f"{t_show * 100:.2f}%, 100% {{ opacity: 0; }} }}"
                f"@keyframes bub-{idx} {{ "
                f"0%, {max(0.0, t_show - 0.005) * 100:.2f}% {{ opacity: 0; transform: translateY(8px); }} "
                f"{min(1.0, t_show + 0.025) * 100:.2f}%, {t_fade_start * 100:.2f}% {{ opacity: 1; transform: translateY(0px); }} "
                f"{t_fade_end * 100:.2f}%, 100% {{ opacity: 0; transform: translateY(-4px); }} }}"
                f".typ-{idx} {{ opacity: 0; animation: typ-{idx} {loop_dur}s linear infinite; }} "
                f".bub-{idx} {{ opacity: 0; animation: bub-{idx} {loop_dur}s ease-out infinite; }}"
            )
            dot_col = MUTED if side == "left" else BG
            tb_bg = SURFACE_ALT if side == "left" else TANGERINE
            doc.body.append(
                f'<g class="typ-{idx} rm-hide">'
                f'<rect x="{tb_x:.1f}" y="{tb_y:.1f}" width="66" height="28" rx="14" fill="{tb_bg}"{stroke}/>'
                f'<circle class="tdot" cx="{tb_x + 21:.1f}" cy="{tb_y + 14:.1f}" r="3.2" fill="{dot_col}" style="animation-delay:0s"/>'
                f'<circle class="tdot" cx="{tb_x + 33:.1f}" cy="{tb_y + 14:.1f}" r="3.2" fill="{dot_col}" style="animation-delay:0.15s"/>'
                f'<circle class="tdot" cx="{tb_x + 45:.1f}" cy="{tb_y + 14:.1f}" r="3.2" fill="{dot_col}" style="animation-delay:0.3s"/>'
                f"</g>"
            )

        cls_bub = f"bub-{idx} rm-show" if not STATIC else ""
        doc.body.append(
            f'<g class="{cls_bub}">'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh}" rx="15" fill="{bg}"{stroke}/>'
            + doc.text(bx + pad_x, by + 25.5, msg, "Bricolage Grotesque", weight, 15.0, fg)
            + "</g>"
        )
        curr_y += row_h

    return doc.render()


# ---------------------------------------------------------------------------
# Card 3: Tech Stack — 36 Tools on 3 Tilted 3D Orbital Rings (1280 x 500)
# ---------------------------------------------------------------------------


def render_tech_stack(fonts: FontEngine, icons: dict[str, dict[str, str]]) -> str:
    doc = SvgDoc(fonts, 1280, 500, "Tech Stack 3D Orbital Rings")
    doc.add_card_frame()

    doc.body.append(
        doc.text(36, 46, "~/stack", "Fragment Mono", 400, 14, MUTED)
        + doc.text(36 + doc.fonts.measure("~/stack ", "Fragment Mono", 400, 14), 46, "$", "Fragment Mono", 400, 14, TANGERINE)
        + doc.text(36 + doc.fonts.measure("~/stack $ ", "Fragment Mono", 400, 14), 46, "ls --3d-orbit", "Fragment Mono", 400, 14, TEXT)
        + doc.text(1244, 46, "36 tools · 3 rotating planes", "Fragment Mono", 400, 13, MUTED, anchor="end")
    )

    # Glossy 3D cream sphere gradients
    doc.defs.append(
        '<radialGradient id="cream-ball" cx="35%" cy="30%" r="65%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="55%" stop-color="#EFE8DB"/>'
        '<stop offset="88%" stop-color="#C9C0B0"/>'
        '<stop offset="100%" stop-color="#B7AD9E"/>'
        "</radialGradient>"
    )
    doc.defs.append(
        '<radialGradient id="ring-core" cx="40%" cy="35%" r="65%">'
        '<stop offset="0%" stop-color="#292C33"/>'
        '<stop offset="100%" stop-color="#111216"/>'
        "</radialGradient>"
    )
    doc.defs.append(
        '<filter id="ball-shadow" x="-30%" y="-30%" width="160%" height="160%">'
        '<feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#000000" flood-opacity="0.5"/>'
        "</filter>"
    )

    ring_centers = [(230.0, 290.0, -15.0), (640.0, 290.0, 14.0), (1050.0, 290.0, -15.0)]
    rx, ry = 166.0, 62.0
    n_samples = 36

    for r_idx, ring in enumerate(TECH_RINGS):
        cx, cy, tilt_deg = ring_centers[r_idx]
        tilt = math.radians(tilt_deg)
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        col = ring["color"]

        # Title above each ring
        doc.body.append(
            doc.text(cx, 114, ring["title"], "Fragment Mono", 400, 13, col, anchor="middle", letter_spacing=1.2)
        )

        # Split tilted ellipse into back arc [pi..2pi] & front arc [0..pi]
        def pt(theta: float) -> tuple[float, float]:
            px = rx * math.cos(theta)
            py = ry * math.sin(theta)
            return cx + px * cos_t - py * sin_t, cy + px * sin_t + py * cos_t

        back_pts = [pt(math.pi + math.pi * k / 24.0) for k in range(25)]
        front_pts = [pt(math.pi * k / 24.0) for k in range(25)]
        back_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in back_pts)
        front_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in front_pts)

        back_balls: list[str] = []
        front_balls: list[str] = []
        n_tools = len(ring["tools"])
        dur = ring["duration"]
        direction = ring["dir"]

        for t_idx, (slug, label) in enumerate(ring["tools"]):
            base_theta = 2 * math.pi * t_idx / n_tools
            # Build 36 keyframe positions around ring
            tr_vals: list[str] = []
            sc_vals: list[str] = []
            op_back: list[str] = []
            op_front: list[str] = []
            kt_list: list[str] = []

            for k in range(n_samples + 1):
                frac = k / n_samples
                theta = base_theta + direction * 2 * math.pi * frac
                bx, by = pt(theta)
                depth = math.sin(theta)  # -1 = back, +1 = front
                sc = 0.70 + 0.42 * ((depth + 1.0) * 0.5)
                kt_list.append(f"{frac:.4f}")
                tr_vals.append(f"{bx:.1f} {by:.1f}")
                sc_vals.append(f"{sc:.3f} {sc:.3f}")
                if depth < 0:
                    op_back.append(f"{0.45 + 0.30 * (depth + 1.0):.2f}")
                    op_front.append("0")
                else:
                    op_back.append("0")
                    op_front.append(f"{0.84 + 0.16 * depth:.2f}")

            kt_s = ";".join(kt_list)
            ic_col = icon_color(slug, icons, on_light=True)

            # Static resting values
            bx0, by0 = pt(base_theta)
            d0 = math.sin(base_theta)
            sc0 = 0.70 + 0.42 * ((d0 + 1.0) * 0.5)

            sphere_svg = (
                f'<g filter="url(#ball-shadow)">'
                f'<circle cx="0" cy="0" r="20" fill="url(#cream-ball)" stroke="#D4CCC0" stroke-width="0.9"/>'
                f'<ellipse cx="-6" cy="-8" rx="6" ry="3.5" fill="#FFFFFF" opacity="0.72" transform="rotate(-25)"/>'
                f'{render_icon(slug, icons, 0, 0, 21, fill=ic_col)}'
                f"</g>"
            )

            if STATIC:
                target_list = back_balls if d0 < 0 else front_balls
                op0 = 0.65 if d0 < 0 else 1.0
                target_list.append(
                    f'<g transform="translate({bx0:.1f} {by0:.1f}) scale({sc0:.3f})" opacity="{op0:.2f}">{sphere_svg}</g>'
                )
            else:
                # Back copy (active only when depth < 0)
                back_balls.append(
                    f'<g transform="translate({bx0:.1f} {by0:.1f})" opacity="{op_back[0]}">'
                    f'<animateTransform attributeName="transform" type="translate" '
                    f'keyTimes="{kt_s}" values="{";".join(tr_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" calcMode="discrete" '
                    f'keyTimes="{kt_s}" values="{";".join(op_back)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<g transform="scale({sc0:.3f})">'
                    f'<animateTransform attributeName="transform" type="scale" '
                    f'keyTimes="{kt_s}" values="{";".join(sc_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f"{sphere_svg}</g></g>"
                )
                # Front copy (active only when depth >= 0)
                front_balls.append(
                    f'<g transform="translate({bx0:.1f} {by0:.1f})" opacity="{op_front[0]}">'
                    f'<animateTransform attributeName="transform" type="translate" '
                    f'keyTimes="{kt_s}" values="{";".join(tr_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" calcMode="discrete" '
                    f'keyTimes="{kt_s}" values="{";".join(op_front)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<g transform="scale({sc0:.3f})">'
                    f'<animateTransform attributeName="transform" type="scale" '
                    f'keyTimes="{kt_s}" values="{";".join(sc_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f"{sphere_svg}</g></g>"
                )
            doc.mark_text(label, "Fragment Mono", 400)

        # Draw back ring arc -> back balls -> 3D center core -> front ring arc -> front balls
        doc.body.append(
            f'<path d="{back_d}" fill="none" stroke="{BORDER}" stroke-width="1.8" stroke-dasharray="4 5"/>'
            + "".join(back_balls)
            + f'<circle cx="{cx}" cy="{cy}" r="36" fill="url(#ring-core)" stroke="{col}" stroke-width="1.5" stroke-opacity="0.55"/>'
            + doc.text(cx, cy + 5, f"{n_tools}", "Bricolage Grotesque", 800, 17, col, anchor="middle")
            + f'<path d="{front_d}" fill="none" stroke="{col}" stroke-width="2" stroke-opacity="0.45"/>'
            + "".join(front_balls)
        )

    # Bottom clean stack labels grouped by ring
    for r_idx, ring in enumerate(TECH_RINGS):
        cx = ring_centers[r_idx][0]
        summary = " · ".join(lbl for _, lbl in ring["tools"][:4]) + " + 8"
        doc.body.append(
            doc.text(cx, 466, summary, "Fragment Mono", 400, 11.5, MUTED, anchor="middle")
        )

    return doc.render()


# ---------------------------------------------------------------------------
# Card 4a: GitHub Stats (630 x 355) & Card 4b: Most Used Languages (630 x 355)
# ---------------------------------------------------------------------------


def compute_rank(data: dict[str, Any]) -> str:
    score = (
        data["commits"] * 0.45
        + data["stars"] * 3.5
        + data["prs"] * 4.0
        + data["followers"] * 2.0
        + data["repos"] * 0.6
    )
    if score >= 900:
        return "S"
    if score >= 600:
        return "A+"
    if score >= 380:
        return "A"
    if score >= 220:
        return "A-"
    if score >= 120:
        return "B+"
    return "B"


def render_stats(fonts: FontEngine, data: dict[str, Any]) -> str:
    doc = SvgDoc(fonts, 630, 355, "GitHub Stats Isometric 3D")
    doc.add_card_frame()

    doc.body.append(
        doc.text(28, 42, "~/metrics", "Fragment Mono", 400, 13, MUTED)
        + doc.text(28 + doc.fonts.measure("~/metrics ", "Fragment Mono", 400, 13), 42, "$", "Fragment Mono", 400, 13, TANGERINE)
        + doc.text(28 + doc.fonts.measure("~/metrics $ ", "Fragment Mono", 400, 13), 42, "gh stats", "Fragment Mono", 400, 13, TEXT)
    )

    # Isometric floor grid
    floor_y = 282.0
    doc.body.append(
        f'<line x1="28" y1="{floor_y}" x2="412" y2="{floor_y}" stroke="{BORDER}" stroke-width="1"/>'
        f'<line x1="28" y1="{floor_y - 60}" x2="412" y2="{floor_y - 60}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 5" opacity="0.6"/>'
        f'<line x1="28" y1="{floor_y - 120}" x2="412" y2="{floor_y - 120}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 5" opacity="0.6"/>'
        f'<line x1="28" y1="{floor_y - 180}" x2="412" y2="{floor_y - 180}" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 5" opacity="0.6"/>'
    )

    bars = [
        ("Commits", data["commits"], TANGERINE),
        ("Stars", data["stars"], BUTTER),
        ("PRs", data["prs"], SAGE),
        ("Issues", data["issues"], BLUSH),
        ("Contribs", data["contributed_to"], "#E6B89C"),
    ]
    logs = [math.log1p(max(1, v)) for _, v, _ in bars]
    max_log = max(logs) or 1.0
    dx, dy = 14.0, -9.0
    bw = 36.0
    spacing = 72.0

    for idx, (label, val, col) in enumerate(bars):
        h = 28.0 + 148.0 * (logs[idx] / max_log)
        bx = 42.0 + idx * spacing
        top_col = col
        side_col = hex_darken(col, 0.56)
        front_col = hex_darken(col, 0.84)
        top_y = floor_y - h

        bar_svg = (
            # Front face
            f'<polygon points="{bx},{floor_y} {bx + bw},{floor_y} {bx + bw},{top_y} {bx},{top_y}" fill="{front_col}"/>'
            # Right side face
            f'<polygon points="{bx + bw},{floor_y} {bx + bw + dx},{floor_y + dy} {bx + bw + dx},{top_y + dy} {bx + bw},{top_y}" fill="{side_col}"/>'
            # Top diamond
            f'<polygon points="{bx},{top_y} {bx + bw},{top_y} {bx + bw + dx},{top_y + dy} {bx + dx},{top_y + dy}" fill="{top_col}"/>'
        )
        delay = round(idx * 0.14, 2)
        if not STATIC:
            doc.css.append(
                f"@keyframes bar-rise-{idx} {{ "
                f"0%, 10% {{ transform: scaleY(0.05); opacity: 0.4; }} "
                f"35%, 100% {{ transform: scaleY(1); opacity: 1; }} }}"
                f"@keyframes pop-val-{idx} {{ "
                f"0%, 32% {{ opacity: 0; transform: translateY(6px); }} "
                f"45%, 100% {{ opacity: 1; transform: translateY(0px); }} }}"
                f".bar-{idx} {{ transform-origin: {bx + bw/2:.1f}px {floor_y}px; animation: bar-rise-{idx} 4s cubic-bezier(0.22,1,0.36,1) {delay}s forwards; }} "
                f".val-{idx} {{ animation: pop-val-{idx} 4s ease-out {delay}s forwards; }}"
            )
            doc.body.append(f'<g class="bar-{idx} rm-show">{bar_svg}</g>')
            doc.body.append(
                f'<g class="val-{idx} rm-show">'
                + doc.text(bx + bw / 2 + dx * 0.4, top_y + dy - 10, fmt_num(val), "Bricolage Grotesque", 700, 14, col, anchor="middle")
                + "</g>"
            )
        else:
            doc.body.append(bar_svg)
            doc.body.append(
                doc.text(bx + bw / 2 + dx * 0.4, top_y + dy - 10, fmt_num(val), "Bricolage Grotesque", 700, 14, col, anchor="middle")
            )
        doc.body.append(
            doc.text(bx + bw / 2, floor_y + 24, label, "Fragment Mono", 400, 11.5, MUTED, anchor="middle")
        )

    # Gold 3D Rank Coin on right
    rank = compute_rank(data)
    coin_cx, coin_cy = 518.0, 182.0
    doc.defs.append(
        '<radialGradient id="coin-gold" cx="35%" cy="30%" r="70%">'
        '<stop offset="0%" stop-color="#FFF4C2"/>'
        '<stop offset="48%" stop-color="#FFD45C"/>'
        '<stop offset="85%" stop-color="#D4952A"/>'
        '<stop offset="100%" stop-color="#9A6615"/>'
        "</radialGradient>"
    )
    doc.defs.append(
        '<linearGradient id="coin-edge" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#C88B22"/>'
        '<stop offset="100%" stop-color="#70490A"/>'
        "</linearGradient>"
    )
    coin_anim = (
        f'<animateTransform attributeName="transform" type="scale" additive="replace" '
        f'keyTimes="0;0.70;0.78;0.86;1" values="1 1;1 1;0.08 1;1 1;1 1" '
        f'dur="6s" repeatCount="indefinite"/>'
        if not STATIC
        else ""
    )
    doc.body.append(
        f'<g transform="translate({coin_cx} {coin_cy})">'
        f"<g>{coin_anim}"
        f'<circle cx="4" cy="4" r="56" fill="url(#coin-edge)"/>'
        f'<circle cx="0" cy="0" r="56" fill="url(#coin-gold)" stroke="#FFE89C" stroke-width="2"/>'
        f'<circle cx="0" cy="0" r="46" fill="none" stroke="#9E6A14" stroke-width="1.4" stroke-dasharray="4 3"/>'
        + doc.text(0, 16, rank, "Bricolage Grotesque", 800, 48, BG, anchor="middle")
        + "</g></g>"
        + doc.text(coin_cx, 278, "OVERALL RANK", "Fragment Mono", 400, 11, MUTED, anchor="middle", letter_spacing=0.8)
        + doc.text(coin_cx, 300, f"Rank {rank} · Active", "Bricolage Grotesque", 700, 14, BUTTER, anchor="middle")
    )

    return doc.render()


def render_languages(fonts: FontEngine, data: dict[str, Any]) -> str:
    doc = SvgDoc(fonts, 630, 355, "Most Used Languages 3D Donut")
    doc.add_card_frame()

    doc.body.append(
        doc.text(28, 42, "~/languages", "Fragment Mono", 400, 13, MUTED)
        + doc.text(28 + doc.fonts.measure("~/languages ", "Fragment Mono", 400, 13), 42, "$", "Fragment Mono", 400, 13, TANGERINE)
        + doc.text(28 + doc.fonts.measure("~/languages $ ", "Fragment Mono", 400, 13), 42, "top-langs --3d", "Fragment Mono", 400, 13, TEXT)
    )

    langs = data["languages"][:7]
    cx, cy = 175.0, 196.0
    rx, ry = 122.0, 62.0
    irx, iry = 64.0, 32.0
    depth = 22.0

    def pt_o(a: float, y_off: float = 0.0) -> tuple[float, float]:
        return cx + rx * math.cos(a), cy + y_off + ry * math.sin(a)

    def pt_i(a: float, y_off: float = 0.0) -> tuple[float, float]:
        return cx + irx * math.cos(a), cy + y_off + iry * math.sin(a)

    def sector_path(a0: float, a1: float, y_off: float = 0.0) -> str:
        x0, y0 = pt_o(a0, y_off)
        x1, y1 = pt_o(a1, y_off)
        ix1, iy1 = pt_i(a1, y_off)
        ix0, iy0 = pt_i(a0, y_off)
        large = 1 if (a1 - a0) > math.pi else 0
        return (
            f"M {x0:.2f} {y0:.2f} A {rx} {ry} 0 {large} 1 {x1:.2f} {y1:.2f} "
            f"L {ix1:.2f} {iy1:.2f} A {irx} {iry} 0 {large} 0 {ix0:.2f} {iy0:.2f} Z"
        )

    def wall_path(a0: float, a1: float, y_off: float = 0.0) -> str:
        x0, y0 = pt_o(a0, y_off)
        x1, y1 = pt_o(a1, y_off)
        xb0, yb0 = pt_o(a0, y_off + depth)
        xb1, yb1 = pt_o(a1, y_off + depth)
        large = 1 if (a1 - a0) > math.pi else 0
        return (
            f"M {x0:.2f} {y0:.2f} A {rx} {ry} 0 {large} 1 {x1:.2f} {y1:.2f} "
            f"L {xb1:.2f} {yb1:.2f} A {rx} {ry} 0 {large} 0 {xb0:.2f} {yb0:.2f} Z"
        )

    # Start angles from -pi/2 so top slice wraps across front cleanly
    slices: list[dict[str, Any]] = []
    curr_a = -math.pi / 2
    total_pct = sum(l["pct"] for l in langs) or 100.0
    for idx, lg in enumerate(langs):
        span = 2 * math.pi * (lg["pct"] / total_pct)
        if span < 0.02:
            span = 0.02
        slices.append(
            {
                "idx": idx,
                "name": lg["name"],
                "pct": lg["pct"],
                "color": LANG_PALETTE[idx % len(LANG_PALETTE)],
                "a0": curr_a,
                "a1": curr_a + span,
            }
        )
        curr_a += span

    # Painter's order: sort back slices (sin(mid) < 0) before front slices
    ordered = sorted(slices, key=lambda s: math.sin((s["a0"] + s["a1"]) / 2))

    # Draw walls first for front-facing sub-arcs (sin > 0 -> theta mod 2pi in [0, pi])
    for s in ordered:
        col = s["color"]
        wall_col = hex_darken(col, 0.62)
        parts: list[str] = []
        # Split [a0, a1] cleanly across 0 and pi boundaries to extract front wall arcs
        steps = 24
        seg_pts: list[tuple[float, float]] = []
        for k in range(steps + 1):
            a = s["a0"] + (s["a1"] - s["a0"]) * (k / steps)
            if math.sin(a) >= -0.02:
                seg_pts.append((a, math.sin(a)))
            elif len(seg_pts) >= 2:
                parts.append(f'<path d="{wall_path(seg_pts[0][0], seg_pts[-1][0])}" fill="{wall_col}"/>')
                seg_pts = []
            else:
                seg_pts = []
        if len(seg_pts) >= 2:
            parts.append(f'<path d="{wall_path(seg_pts[0][0], seg_pts[-1][0])}" fill="{wall_col}"/>')

        parts.append(f'<path d="{sector_path(s["a0"], s["a1"])}" fill="{col}" stroke="{BG}" stroke-width="1"/>')

        if not STATIC and s["idx"] == 0:
            doc.body.append(
                "<g>"
                '<animateTransform attributeName="transform" type="translate" '
                'values="0 0; 0 -9; 0 0; 0 0" keyTimes="0;0.35;0.70;1" dur="5s" repeatCount="indefinite"/>'
                + "".join(parts)
                + "</g>"
            )
        elif not STATIC:
            delay = round(s["idx"] * 0.12, 2)
            doc.css.append(
                f"@keyframes sl-{s['idx']} {{ 0% {{ opacity: 0; transform: translateY(-18px); }} "
                f"100% {{ opacity: 1; transform: translateY(0px); }} }}"
                f".sl-{s['idx']} {{ animation: sl-{s['idx']} 0.8s cubic-bezier(0.22,1,0.36,1) {delay}s both; }}"
            )
            doc.body.append(f'<g class="sl-{s["idx"]} rm-show">{"".join(parts)}</g>')
        else:
            doc.body.append("".join(parts))

    # Center label under donut inner ring
    doc.body.append(
        doc.text(cx, cy + 4, f"{len(langs)} langs", "Fragment Mono", 400, 12, MUTED, anchor="middle")
    )

    # Legend on right side
    lx = 338.0
    ly0 = 96.0
    for idx, s in enumerate(slices):
        ly = ly0 + idx * 34.0
        pct_str = f"{s['pct']:.1f}%"
        nm = doc.fonts.truncate(s["name"], 155.0, "Bricolage Grotesque", 500, 14)
        bar_w = max(8.0, 244.0 * (s["pct"] / 100.0))
        doc.body.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="5" fill="{s["color"]}"/>'
            + doc.text(lx + 20, ly, nm, "Bricolage Grotesque", 500, 14, TEXT)
            + doc.text(602, ly, pct_str, "Fragment Mono", 400, 12.5, MUTED, anchor="end")
            + f'<rect x="{lx + 20}" y="{ly + 8}" width="244" height="4" rx="2" fill="{SURFACE_ALT}"/>'
            + f'<rect x="{lx + 20}" y="{ly + 8}" width="{bar_w:.1f}" height="4" rx="2" fill="{s["color"]}"/>'
        )

    return doc.render()


# ---------------------------------------------------------------------------
# Card 5: Streak Card (1280 x 260)
# ---------------------------------------------------------------------------


def render_streak(fonts: FontEngine, data: dict[str, Any]) -> str:
    doc = SvgDoc(fonts, 1280, 260, "Contribution Streak")
    doc.add_card_frame()

    st = data["streaks"]
    doc.body.append(
        f'<line x1="426" y1="32" x2="426" y2="228" stroke="{BORDER}" stroke-width="1"/>'
        f'<line x1="854" y1="32" x2="854" y2="228" stroke="{BORDER}" stroke-width="1"/>'
    )

    # Left: Total Contributions
    doc.body.append(
        doc.text(213, 74, "TOTAL CONTRIBUTIONS", "Fragment Mono", 400, 12, MUTED, anchor="middle", letter_spacing=1.0)
        + doc.text(213, 142, fmt_num(st["total"]), "Bricolage Grotesque", 800, 52, TEXT, anchor="middle")
        + doc.text(213, 198, st.get("total_range", "Past Year"), "Fragment Mono", 400, 12, MUTED, anchor="middle")
    )

    # Center: Current Streak + Flame + Progress Ring
    cx, cy, rr = 640.0, 124.0, 74.0
    circ = round(2 * math.pi * rr, 2)
    pct = min(1.0, max(0.08, st["current"] / max(7, st["longest"], 30)))
    dash_off = round(circ * (1.0 - pct), 2)
    doc.defs.append(
        '<linearGradient id="streak-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="100%" stop-color="{BUTTER}"/>'
        "</linearGradient>"
    )
    if not STATIC:
        doc.css.append(
            f"@keyframes ring-draw {{ from {{ stroke-dashoffset: {circ}; }} to {{ stroke-dashoffset: {dash_off}; }} }}"
            "@keyframes flame-flicker { 0%, 100% { transform: scaleY(1) skewX(0deg); } "
            "35% { transform: scaleY(1.10) skewX(-3deg); } 70% { transform: scaleY(0.95) skewX(3deg); } }"
            ".st-ring { animation: ring-draw 1.6s ease-out forwards; } "
            ".st-flame { transform-box: fill-box; transform-origin: bottom center; animation: flame-flicker 1.8s ease-in-out infinite; }"
        )
    doc.body.append(
        f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{SURFACE_ALT}" stroke-width="8"/>'
        f'<circle class="st-ring rm-show" cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="url(#streak-grad)" '
        f'stroke-width="8" stroke-linecap="round" stroke-dasharray="{circ}" stroke-dashoffset="{dash_off}" '
        f'transform="rotate(-90 {cx} {cy})"/>'
        # Animated flame at top of ring (outer translate, inner CSS animation)
        f'<g transform="translate({cx - 11} {cy - rr - 14})">'
        f'<g class="{"st-flame" if not STATIC else ""}">'
        f'<path d="M11 0C14 5 19 8.5 19 14.5C19 19 15.5 22.5 11 22.5C6.5 22.5 3 19 3 14.5C3 10.5 6 7.5 8 5.5C8 8.5 9.5 10 10.5 10C10.5 6 9.5 3.5 11 0Z" fill="{TANGERINE}"/>'
        f'<path d="M11 8C13 11 15 13 15 16C15 18.2 13.2 20 11 20C8.8 20 7 18.2 7 16C7 13.5 9 11.5 11 8Z" fill="{BUTTER}"/>'
        f'<circle cx="11" cy="17" r="2.2" fill="#FFF7DF"/>'
        f"</g></g>"
        + doc.text(cx, cy + 8, str(st["current"]), "Bricolage Grotesque", 800, 44, TANGERINE, anchor="middle")
        + doc.text(cx, cy + 36, "CURRENT STREAK", "Fragment Mono", 400, 10.5, BUTTER, anchor="middle", letter_spacing=0.8)
        + doc.text(cx, 232, st["current_range"], "Fragment Mono", 400, 12, MUTED, anchor="middle")
    )

    # Right: Longest Streak
    doc.body.append(
        doc.text(1067, 74, "LONGEST STREAK", "Fragment Mono", 400, 12, MUTED, anchor="middle", letter_spacing=1.0)
        + doc.text(1067, 142, f"{st['longest']}d", "Bricolage Grotesque", 800, 52, SAGE, anchor="middle")
        + doc.text(1067, 198, st["longest_range"], "Fragment Mono", 400, 12, MUTED, anchor="middle")
    )

    return doc.render()


# ---------------------------------------------------------------------------
# Card 6: Contribution Tetris (1280 x 355)
# ---------------------------------------------------------------------------


def render_tetris(fonts: FontEngine, data: dict[str, Any]) -> str:
    doc = SvgDoc(fonts, 1280, 355, "Contribution Tetris 53x7 Heatmap")
    doc.add_card_frame()

    doc.body.append(
        doc.text(32, 38, "~/tetris", "Fragment Mono", 400, 13, MUTED)
        + doc.text(32 + doc.fonts.measure("~/tetris ", "Fragment Mono", 400, 13), 38, "$", "Fragment Mono", 400, 13, TANGERINE)
        + doc.text(32 + doc.fonts.measure("~/tetris $ ", "Fragment Mono", 400, 13), 38, "contributions --drop-cols", "Fragment Mono", 400, 13, TEXT)
    )

    # Build exact 53x7 matrix aligned by Sunday..Saturday
    raw_days = sorted(data["days"], key=lambda d: d["date"])
    if not raw_days:
        raw_days = [{"date": datetime.now(timezone.utc).date().isoformat(), "count": 0}]
    by_date = {d["date"]: int(d["count"]) for d in raw_days}
    end_d = datetime.strptime(raw_days[-1]["date"], "%Y-%m-%d").date()
    # Grid covers 53 weeks ending on the week containing end_d
    days_since_sun = (end_d.weekday() + 1) % 7
    last_sun = end_d - timedelta(days=days_since_sun)
    first_sun = last_sun - timedelta(weeks=52)

    cols: list[list[tuple[date, int]]] = []
    max_cnt = 1
    busiest: tuple[int, int, date, int] = (0, 0, first_sun, 0)
    today_pos: tuple[int, int] | None = None

    for c in range(53):
        col_days: list[tuple[date, int]] = []
        for r in range(7):
            d = first_sun + timedelta(weeks=c, days=r)
            cnt = by_date.get(d.isoformat(), 0)
            col_days.append((d, cnt))
            if cnt > max_cnt:
                max_cnt = cnt
            if cnt > busiest[3]:
                busiest = (c, r, d, cnt)
            if d == end_d:
                today_pos = (c, r)
        cols.append(col_days)

    gx0, gy0 = 86.0, 106.0
    cell, gap = 18.0, 3.5
    step = cell + gap

    # Weekday labels
    for r, wlbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        doc.body.append(
            doc.text(gx0 - 12, gy0 + r * step + 13, wlbl, "Fragment Mono", 400, 11, MUTED, anchor="end")
        )

    # Month labels across top of columns
    seen_m = -1
    for c, col_days in enumerate(cols):
        m = col_days[0][0].month
        if m != seen_m and c < 51:
            seen_m = m
            doc.body.append(
                doc.text(gx0 + c * step, gy0 - 10, col_days[0][0].strftime("%b"), "Fragment Mono", 400, 11, MUTED)
            )

    # Overhead gantry crane rail (y=58..100)
    rail_y = 60.0
    doc.body.append(
        f'<rect x="{gx0 - 8:.1f}" y="{rail_y}" width="{53 * step + 12:.1f}" height="4" rx="2" fill="{BORDER}"/>'
    )

    loop_dur = 16.0
    if not STATIC:
        # Column drop & year-clear keyframes across 16s loop
        for c in range(53):
            t_start = c * 0.105  # finishes column 52 at 5.46s
            p0 = round(t_start / loop_dur * 100, 2)
            p1 = round((t_start + 0.36) / loop_dur * 100, 2)
            p2 = round((t_start + 0.48) / loop_dur * 100, 2)
            col_cx = round(gx0 + c * step + cell / 2, 1)
            doc.css.append(
                f"@keyframes col-drop-{c} {{ "
                f"0%, {p0:.2f}% {{ opacity: 0; transform: translateY(-48px) scale(0.95); }} "
                f"{p1:.2f}% {{ opacity: 1; transform: translateY(4px) scale(1); }} "
                f"{p2:.2f}%, 76% {{ opacity: 1; transform: translateY(0px) scale(1); }} "
                f"84% {{ opacity: 0.9; transform: translateY(0px) scale(1.18); }} "
                f"92%, 100% {{ opacity: 0; transform: translateY(0px) scale(0.2); }} }}"
                f".tcol-{c} {{ transform-origin: {col_cx}px {gy0 + 3 * step:.1f}px; animation: col-drop-{c} {loop_dur}s linear infinite; }}"
            )

    mask_cells: list[str] = []
    grid_groups: list[str] = []
    for c, col_days in enumerate(cols):
        rects: list[str] = []
        for r, (d, cnt) in enumerate(col_days):
            cx = gx0 + c * step
            cy = gy0 + r * step
            col = heat_color_for(cnt, max_cnt)
            rects.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{col}"/>'
            )
            mask_cells.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="#FFFFFF"/>'
            )
        cls_attr = f' class="tcol-{c} rm-show"' if not STATIC else ""
        grid_groups.append(f'<g{cls_attr}>{"".join(rects)}</g>')

    doc.body.extend(grid_groups)

    # Light sweep across grid squares via <mask>
    if not STATIC:
        doc.defs.append(f'<mask id="tetris-mask">{"".join(mask_cells)}</mask>')
        doc.defs.append(
            '<linearGradient id="tetris-sweep" x1="0%" y1="0%" x2="100%" y2="0%">'
            '<stop offset="0%" stop-color="#FFF4D0" stop-opacity="0"/>'
            '<stop offset="50%" stop-color="#FFF4D0" stop-opacity="0.55"/>'
            '<stop offset="100%" stop-color="#FFF4D0" stop-opacity="0"/>'
            "</linearGradient>"
        )
        doc.css.append(
            "@keyframes grid-sweep { "
            "0%, 36% { transform: translateX(-180px) skewX(-18deg); opacity: 0; } "
            "40% { opacity: 1; } "
            "62% { transform: translateX(1320px) skewX(-18deg); opacity: 0; } "
            "100% { transform: translateX(1320px) skewX(-18deg); opacity: 0; } } "
            ".tsweep { animation: grid-sweep 16s linear infinite; }"
        )
        doc.body.append(
            f'<g mask="url(#tetris-mask)" class="rm-hide">'
            f'<rect class="tsweep" x="0" y="{gy0 - 10}" width="120" height="{7 * step + 20}" fill="url(#tetris-sweep)"/>'
            f"</g>"
        )

    # Yellow Gantry Crane riding the rail in sync with column drops
    if not STATIC:
        end_x = round(52 * step, 1)
        doc.css.append(
            f"@keyframes crane-ride {{ "
            f"0% {{ transform: translateX(0px); opacity: 1; }} "
            f"34.2% {{ transform: translateX({end_x}px); opacity: 1; }} "
            f"38%, 94% {{ transform: translateX({end_x}px); opacity: 0; }} "
            f"100% {{ transform: translateX(0px); opacity: 1; }} }} "
            f"@keyframes block-drop {{ "
            f"0%, 100% {{ transform: translateY(0px); opacity: 1; }} "
            f"50% {{ transform: translateY(10px); opacity: 0.2; }} }} "
            f".gantry {{ animation: crane-ride {loop_dur}s linear infinite; }} "
            f".claw-blk {{ animation: block-drop 0.105s linear infinite; }}"
        )
        gx_mid = gx0 + cell / 2
        doc.body.append(
            f'<g class="gantry rm-hide">'
            f'<rect x="{gx_mid - 14:.1f}" y="{rail_y - 8}" width="28" height="12" rx="3" fill="{BUTTER}"/>'
            f'<circle cx="{gx_mid - 7:.1f}" cy="{rail_y + 2}" r="2.5" fill="{BG}"/>'
            f'<circle cx="{gx_mid + 7:.1f}" cy="{rail_y + 2}" r="2.5" fill="{BG}"/>'
            f'<line x1="{gx_mid:.1f}" y1="{rail_y + 4}" x2="{gx_mid:.1f}" y2="{rail_y + 22}" stroke="{MUTED}" stroke-width="2"/>'
            f'<path d="M {gx_mid - 8:.1f} {rail_y + 22} L {gx_mid + 8:.1f} {rail_y + 22} M {gx_mid - 8:.1f} {rail_y + 22} L {gx_mid - 11:.1f} {rail_y + 29} M {gx_mid + 8:.1f} {rail_y + 22} L {gx_mid + 11:.1f} {rail_y + 29}" stroke="{BUTTER}" stroke-width="2" fill="none"/>'
            f'<rect class="claw-blk" x="{gx_mid - 6:.1f}" y="{rail_y + 23}" width="12" height="12" rx="2" fill="{TANGERINE}"/>'
            f"</g>"
        )

    # Today highlight pulse
    if today_pos:
        tc, tr = today_pos
        tx, ty = gx0 + tc * step, gy0 + tr * step
        pulse_anim = (
            '<animate attributeName="stroke-opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/>'
            if not STATIC
            else ""
        )
        doc.body.append(
            f'<rect x="{tx - 2:.1f}" y="{ty - 2:.1f}" width="{cell + 4}" height="{cell + 4}" '
            f'rx="5" fill="none" stroke="{TEXT}" stroke-width="1.8">{pulse_anim}</rect>'
        )

    # Busiest day tooltip pill in open space below grid so zero cells are covered
    bc, br, bdate, bcnt = busiest
    tip_txt = f"Peak: {bcnt} on {bdate.strftime('%b %d')}"
    tip_w = doc.fonts.measure(tip_txt, "Fragment Mono", 400, 11) + 20
    bx_pos = gx0 + bc * step + cell / 2
    by_pos = gy0 + br * step + cell
    tx_pill = max(gx0, min(1248.0 - tip_w, bx_pos - tip_w / 2))
    ty_pill = gy0 + 7 * step + 10.0
    doc.body.append(
        f'<g opacity="0.96">'
        f'<line x1="{bx_pos:.1f}" y1="{by_pos:.1f}" x2="{bx_pos:.1f}" y2="{ty_pill:.1f}" '
        f'stroke="{TANGERINE}" stroke-width="1.2" stroke-dasharray="2 2"/>'
        f'<rect x="{tx_pill:.1f}" y="{ty_pill:.1f}" width="{tip_w:.1f}" height="24" rx="8" '
        f'fill="{BG}" stroke="{TANGERINE}" stroke-width="1.2"/>'
        + doc.text(tx_pill + 10, ty_pill + 16, tip_txt, "Fragment Mono", 400, 11, BUTTER)
        + "</g>"
    )

    # Bottom summary & Less-to-More legend
    ly = 316.0
    doc.body.append(
        doc.text(gx0, ly + 4, f"{fmt_num(data['total_contributions'])} contributions in the last 12 months", "Fragment Mono", 400, 12, MUTED)
    )
    leg_x = 1044.0
    doc.body.append(doc.text(leg_x - 8, ly + 4, "Less", "Fragment Mono", 400, 11, MUTED, anchor="end"))
    for idx, hcol in enumerate(HEAT):
        doc.body.append(
            f'<rect x="{leg_x + idx * 21:.1f}" y="{ly - 9}" width="15" height="15" rx="3" fill="{hcol}"/>'
        )
    doc.body.append(doc.text(leg_x + 6 * 21 + 6, ly + 4, "More", "Fragment Mono", 400, 11, MUTED))

    return doc.render()


# ---------------------------------------------------------------------------
# Card 7: 60-Day Contribution Activity 3D Extruded Ribbon (1280 x 330)
# ---------------------------------------------------------------------------


def _lerp_hex(a: str, b: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    ra, ga, ba = int(a[1:3], 16), int(a[3:5], 16), int(a[5:7], 16)
    rb, gb, bb = int(b[1:3], 16), int(b[3:5], 16), int(b[5:7], 16)
    return f"#{int(ra + (rb - ra) * t):02X}{int(ga + (gb - ga) * t):02X}{int(ba + (bb - ba) * t):02X}"


def render_activity(fonts: FontEngine, data: dict[str, Any]) -> str:
    doc = SvgDoc(fonts, 1280, 330, "60-Day Contribution Activity 3D Ribbon")
    doc.add_card_frame()

    doc.body.append(
        doc.text(32, 40, "~/activity", "Fragment Mono", 400, 13, MUTED)
        + doc.text(32 + doc.fonts.measure("~/activity ", "Fragment Mono", 400, 13), 40, "$", "Fragment Mono", 400, 13, TANGERINE)
        + doc.text(32 + doc.fonts.measure("~/activity $ ", "Fragment Mono", 400, 13), 40, "git pulse --last 60d", "Fragment Mono", 400, 13, TEXT)
    )

    days = sorted(data["days"], key=lambda d: d["date"])[-60:]
    if not days:
        days = [{"date": "2026-12-06", "count": 1}]
    max_v = max(d["count"] for d in days) or 1

    x0, x1 = 74.0, 1216.0
    base_y = 268.0
    max_h = 140.0
    depth_dx, depth_dy = -16.0, -24.0

    # Isometric perspective floor grid
    grid_lines = []
    for lvl in [0.0, 0.33, 0.66, 1.0]:
        yy = base_y - max_h * lvl
        grid_lines.append(
            f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" '
            f'stroke="{BORDER}" stroke-width="0.9" stroke-dasharray="4 6" opacity="0.65"/>'
        )
    # Depth baseline floor polygon
    grid_lines.append(
        f'<polygon points="{x0},{base_y} {x1},{base_y} {x1 + depth_dx},{base_y + depth_dy} {x0 + depth_dx},{base_y + depth_dy}" '
        f'fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
    )
    doc.body.extend(grid_lines)

    n = len(days)
    step = (x1 - x0) / max(1, n - 1)
    pts: list[tuple[float, float, int, str]] = []
    peak_idx = 0
    for i, d in enumerate(days):
        cnt = int(d["count"])
        ratio = cnt / max_v
        px = x0 + i * step
        py = base_y - (4.0 + max_h * ratio)
        pts.append((px, py, cnt, d["date"]))
        if cnt > pts[peak_idx][2]:
            peak_idx = i

    doc.defs.append(
        '<linearGradient id="ribbon-wall" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}" stop-opacity="0.72"/>'
        f'<stop offset="65%" stop-color="{TANGERINE}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{BG}" stop-opacity="0.04"/>'
        "</linearGradient>"
    )

    front_poly = (
        "M "
        + " L ".join(f"{px:.1f} {py:.1f}" for px, py, _, _ in pts)
        + f" L {x1:.1f} {base_y} L {x0:.1f} {base_y} Z"
    )
    ridge_path = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py, _, _ in pts)

    roof_quads: list[str] = []
    for i in range(n - 1):
        ax, ay, ac, _ = pts[i]
        bx, by, bc, _ = pts[i + 1]
        avg_t = ((ac + bc) * 0.5) / max_v
        q_col = _lerp_hex(BUTTER, TANGERINE, avg_t)
        roof_quads.append(
            f'<polygon points="{ax:.1f},{ay:.1f} {bx:.1f},{by:.1f} '
            f'{bx + depth_dx:.1f},{by + depth_dy:.1f} {ax + depth_dx:.1f},{ay + depth_dy:.1f}" '
            f'fill="{q_col}" stroke="{q_col}" stroke-width="0.6"/>'
        )

    left_cap = (
        f'<polygon points="{pts[0][0]:.1f},{base_y} {pts[0][0]:.1f},{pts[0][1]:.1f} '
        f'{pts[0][0] + depth_dx:.1f},{pts[0][1] + depth_dy:.1f} {pts[0][0] + depth_dx:.1f},{base_y + depth_dy:.1f}" '
        f'fill="{hex_darken(BUTTER, 0.52)}"/>'
    )
    ribbon_group = (
        left_cap
        + f'<path d="{front_poly}" fill="url(#ribbon-wall)"/>'
        + "".join(roof_quads)
        + f'<path id="act-ridge" d="{ridge_path}" fill="none" stroke="#FFF4D2" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
    )

    if not STATIC:
        doc.css.append(
            f"@keyframes act-rise {{ from {{ transform: scaleY(0.05); opacity: 0.2; }} to {{ transform: scaleY(1); opacity: 1; }} }} "
            f".act-rib {{ transform-origin: 640px {base_y}px; animation: act-rise 1.4s cubic-bezier(0.22,1,0.36,1) forwards; }}"
        )
        doc.body.append(f'<g class="act-rib rm-show">{ribbon_group}</g>')
        doc.body.append(
            f'<g class="rm-hide">'
            f'<circle r="10" fill="{TANGERINE}" opacity="0.28">'
            f'<animateMotion dur="9s" repeatCount="indefinite" path="{ridge_path}"/>'
            f"</circle>"
            f'<circle r="4.8" fill="#FFF7DF" stroke="{TANGERINE}" stroke-width="2">'
            f'<animateMotion dur="9s" repeatCount="indefinite" path="{ridge_path}"/>'
            f"</circle></g>"
        )
    else:
        doc.body.append(ribbon_group)

    # Peak marker & tag
    pkx, pky, pk_cnt, pk_date = pts[peak_idx]
    pk_fmt = datetime.strptime(pk_date, "%Y-%m-%d").strftime("%b %d")
    pk_txt = f"Peak: {pk_cnt} ({pk_fmt})"
    pk_w = doc.fonts.measure(pk_txt, "Fragment Mono", 400, 11.5) + 22
    tag_x = max(70.0, min(1224.0 - pk_w, pkx - pk_w / 2))
    tag_y = max(48.0, pky + depth_dy - 36.0)
    doc.body.append(
        f'<line x1="{pkx + depth_dx:.1f}" y1="{pky + depth_dy:.1f}" x2="{pkx + depth_dx:.1f}" y2="{tag_y + 24:.1f}" '
        f'stroke="{BUTTER}" stroke-width="1.2" stroke-dasharray="3 3"/>'
        f'<circle cx="{pkx:.1f}" cy="{pky:.1f}" r="4.5" fill="{BUTTER}" stroke="{BG}" stroke-width="1.5"/>'
        f'<rect x="{tag_x:.1f}" y="{tag_y:.1f}" width="{pk_w:.1f}" height="24" rx="8" fill="{SURFACE}" stroke="{BUTTER}" stroke-width="1.2"/>'
        + doc.text(tag_x + 11, tag_y + 16, pk_txt, "Fragment Mono", 400, 11.5, BUTTER)
    )

    # Bottom date ticks
    for idx in [0, 15, 30, 45, n - 1]:
        if 0 <= idx < n:
            tx, _, _, dt = pts[idx]
            lbl = datetime.strptime(dt, "%Y-%m-%d").strftime("%b %d")
            doc.body.append(doc.text(tx, 298, lbl, "Fragment Mono", 400, 11, MUTED, anchor="middle"))

    return doc.render()


# ---------------------------------------------------------------------------
# Card 8: Trophy Cabinet — 7 Auto-Ranked 3D Metal Trophies (1280 x 315)
# ---------------------------------------------------------------------------


def trophy_tier(value: float, thresholds: tuple[float, float, float, float]) -> tuple[str, str, float]:
    """Return (rank_label, metal_key, progress_to_next) cleanly."""
    b, a, s, sss = thresholds
    if value >= sss:
        return "SSS", "gold", 1.0
    if value >= s:
        return "S", "gold", min(1.0, (value - s) / max(1.0, sss - s))
    if value >= a:
        return "A+", "silver", min(1.0, (value - a) / max(1.0, s - a))
    if value >= b:
        return "A", "bronze", min(1.0, (value - b) / max(1.0, a - b))
    return "B", "bronze", max(0.08, min(1.0, value / max(1.0, b)))


def render_trophies(fonts: FontEngine, data: dict[str, Any]) -> str:
    doc = SvgDoc(fonts, 1280, 315, "GitHub Trophy Cabinet")
    doc.add_card_frame()

    doc.body.append(
        doc.text(32, 40, "~/trophies", "Fragment Mono", 400, 13, MUTED)
        + doc.text(32 + doc.fonts.measure("~/trophies ", "Fragment Mono", 400, 13), 40, "$", "Fragment Mono", 400, 13, TANGERINE)
        + doc.text(32 + doc.fonts.measure("~/trophies $ ", "Fragment Mono", 400, 13), 40, "awards --cabinet", "Fragment Mono", 400, 13, TEXT)
    )

    # Metallic turntable gradients + spotlight gradient
    metals = {
        "gold": ("#C88A1E", "#FFD45C", "#FFF6CC", "#9C6512", "#FFD45C"),
        "silver": ("#8D8981", "#DFDBD2", "#FFFFFF", "#68645D", "#E5E0D6"),
        "bronze": ("#9E5B37", "#D98A5C", "#FFD5BA", "#6F3B1F", "#FF9A68"),
    }
    for mkey, (c1, c2, hi, edge, bar_col) in metals.items():
        if STATIC:
            doc.defs.append(
                f'<linearGradient id="tr-{mkey}" x1="0%" y1="0%" x2="100%" y2="0%">'
                f'<stop offset="0%" stop-color="{c1}"/>'
                f'<stop offset="40%" stop-color="{hi}"/>'
                f'<stop offset="68%" stop-color="{c2}"/>'
                f'<stop offset="100%" stop-color="{edge}"/>'
                "</linearGradient>"
            )
        else:
            doc.defs.append(
                f'<linearGradient id="tr-{mkey}" x1="-60%" y1="0%" x2="160%" y2="0%">'
                f'<stop offset="0%" stop-color="{c1}"/>'
                f'<stop offset="35%" stop-color="{c2}"/>'
                f'<stop offset="50%" stop-color="{hi}"/>'
                f'<stop offset="65%" stop-color="{c2}"/>'
                f'<stop offset="100%" stop-color="{edge}"/>'
                f'<animate attributeName="x1" values="-100%;100%;-100%" dur="6s" repeatCount="indefinite"/>'
                f'<animate attributeName="x2" values="20%;220%;20%" dur="6s" repeatCount="indefinite"/>'
                "</linearGradient>"
            )

    doc.defs.append(
        '<linearGradient id="spot-cone" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#FFD45C" stop-opacity="0.16"/>'
        '<stop offset="100%" stop-color="#FFD45C" stop-opacity="0"/>'
        "</linearGradient>"
    )

    items = [
        ("Commits", data["commits"], fmt_num(data["commits"]), (50, 200, 500, 1500)),
        ("Stars", data["stars"], fmt_num(data["stars"]), (10, 40, 100, 500)),
        ("PRs", data["prs"], fmt_num(data["prs"]), (5, 20, 60, 200)),
        ("Repos", data["repos"], fmt_num(data["repos"]), (15, 50, 120, 250)),
        ("Followers", data["followers"], fmt_num(data["followers"]), (10, 40, 100, 500)),
        ("Issues", data["issues"], fmt_num(data["issues"]), (5, 20, 60, 200)),
        ("Years", data["account_years"], f"{data['account_years']:.1f}y", (2, 5, 8, 12)),
    ]

    col_w = 166.0
    x_start = 59.0
    for idx, (lbl, raw_v, disp_v, thresh) in enumerate(items):
        cx = x_start + idx * col_w + col_w / 2
        rank, mkey, prog = trophy_tier(raw_v, thresh)
        bar_col = metals[mkey][4]
        delay = round(idx * 0.25, 2)
        float_cls = f"tr-fl-{idx}"
        if not STATIC:
            doc.css.append(
                f".{float_cls} {{ animation: trophy-float 3.8s ease-in-out {delay}s infinite; }}"
            )
            if idx == 0:
                doc.css.append(
                    "@keyframes trophy-float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-6px); } }"
                )

        # Warm spotlight cone
        doc.body.append(
            f'<polygon points="{cx - 18},54 {cx + 18},54 {cx + 58},230 {cx - 58},230" fill="url(#spot-cone)"/>'
        )

        # 3D Pedestal base
        ped_y = 222.0
        doc.body.append(
            f'<polygon points="{cx - 42},{ped_y} {cx + 42},{ped_y} {cx + 50},{ped_y + 12} {cx - 50},{ped_y + 12}" fill="{SURFACE_ALT}" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{cx - 50}" y="{ped_y + 12}" width="100" height="10" rx="2" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
        )

        # Floating metal trophy cup
        cup_y = 114.0
        cup = (
            f'<g class="{float_cls if not STATIC else ""}">'
            # Handles
            f'<path d="M {cx - 24} {cup_y + 8} C {cx - 42} {cup_y + 8} {cx - 42} {cup_y + 34} {cx - 20} {cup_y + 36}" fill="none" stroke="url(#tr-{mkey})" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M {cx + 24} {cup_y + 8} C {cx + 42} {cup_y + 8} {cx + 42} {cup_y + 34} {cx + 20} {cup_y + 36}" fill="none" stroke="url(#tr-{mkey})" stroke-width="4" stroke-linecap="round"/>'
            # Bowl
            f'<path d="M {cx - 26} {cup_y} L {cx + 26} {cup_y} L {cx + 20} {cup_y + 44} C {cx + 18} {cup_y + 56} {cx - 18} {cup_y + 56} {cx - 20} {cup_y + 44} Z" fill="url(#tr-{mkey})"/>'
            f'<ellipse cx="{cx}" cy="{cup_y}" rx="26" ry="5" fill="{metals[mkey][2]}" opacity="0.85"/>'
            # Stem & Cup Foot
            f'<rect x="{cx - 5}" y="{cup_y + 54}" width="10" height="24" fill="url(#tr-{mkey})"/>'
            f'<path d="M {cx - 18} {cup_y + 82} L {cx + 18} {cup_y + 82} L {cx + 14} {cup_y + 76} L {cx - 14} {cup_y + 76} Z" fill="url(#tr-{mkey})"/>'
            + doc.text(cx, cup_y + 34, rank, "Bricolage Grotesque", 800, 18, BG, anchor="middle")
            + "</g>"
        )
        doc.body.append(cup)

        # Title, metric & progress bar
        pw = 96.0
        doc.body.append(
            doc.text(cx, 256, f"{lbl.upper()} · {disp_v}", "Fragment Mono", 400, 10.5, TEXT, anchor="middle")
            + f'<rect x="{cx - pw / 2}" y="268" width="{pw}" height="5" rx="2.5" fill="{SURFACE_ALT}"/>'
            + f'<rect x="{cx - pw / 2}" y="268" width="{max(6.0, pw * prog):.1f}" height="5" rx="2.5" fill="{bar_col}"/>'
        )

    return doc.render()


# ---------------------------------------------------------------------------
# Card 9: GitHub Achievements — Hexagon Badges & Original Glyphs (1280 x 285)
# ---------------------------------------------------------------------------


def _achievement_glyph(slug: str, accent: str) -> str:
    """Return original hand-drawn centered SVG glyph inside 48x48 box (-24..24)."""
    if slug == "pull-shark":
        return (
            f'<path d="M-12 10 C-10 -6 2 -14 14 -14 C6 -2 6 6 12 10 Z" fill="{accent}"/>'
            f'<path d="M-15 12 Q0 16 15 12" stroke="{TEXT}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
        )
    if slug == "pair-extraordinaire":
        return (
            f'<path d="M-8 -12 L-4 -2 L6 2 L-4 6 L-8 16 L-12 6 L-22 2 L-12 -2 Z" fill="{accent}" transform="translate(4 0) scale(0.8)"/>'
            f'<path d="M8 -10 L11 -3 L18 0 L11 3 L8 10 L5 3 L-2 0 L5 -3 Z" fill="{TEXT}"/>'
        )
    if slug == "quickdraw":
        return f'<polygon points="3,-16 -10,2 -1,2 -4,16 11,-2 2,-2" fill="{accent}"/>'
    if slug == "starstruck":
        return (
            f'<polygon points="0,-16 4.5,-5.5 16,-4.5 7,3 10,14.5 0,8.5 -10,14.5 -7,3 -16,-4.5 -4.5,-5.5" fill="{accent}"/>'
        )
    if slug == "arctic-code-vault-contributor":
        return (
            f'<g stroke="{accent}" stroke-width="2.4" stroke-linecap="round">'
            '<line x1="0" y1="-15" x2="0" y2="15"/>'
            '<line x1="-13" y1="-7.5" x2="13" y2="7.5"/>'
            '<line x1="-13" y1="7.5" x2="13" y2="-7.5"/>'
            f'<circle cx="0" cy="0" r="4" fill="{BG}" stroke="{TEXT}" stroke-width="2"/>'
            "</g>"
        )
    if slug == "public-sponsor":
        return (
            f'<path d="M0 14 C-14 4 -16 -9 -7 -13 C-2 -15 0 -9 0 -9 C0 -9 2 -15 7 -13 C16 -9 14 4 0 14 Z" fill="{accent}"/>'
        )
    if slug == "galaxy-brain":
        return (
            f'<circle cx="0" cy="0" r="12" fill="none" stroke="{accent}" stroke-width="2.2"/>'
            f'<ellipse cx="0" cy="0" rx="18" ry="6" fill="none" stroke="{TEXT}" stroke-width="1.6" transform="rotate(-28)"/>'
            f'<circle cx="0" cy="0" r="4" fill="{accent}"/>'
        )
    return (
        f'<polygon points="0,-14 12,0 0,14 -12,0" fill="none" stroke="{accent}" stroke-width="2.6"/>'
        f'<circle cx="0" cy="0" r="4" fill="{TEXT}"/>'
    )


def _hex_points(cx: float, cy: float, r: float) -> str:
    pts = []
    for k in range(6):
        ang = math.radians(60 * k - 30)
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


def render_achievements(fonts: FontEngine, data: dict[str, Any]) -> str:
    doc = SvgDoc(fonts, 1280, 285, "GitHub Achievements")
    doc.add_card_frame()

    doc.body.append(
        doc.text(32, 40, "~/achievements", "Fragment Mono", 400, 13, MUTED)
        + doc.text(32 + doc.fonts.measure("~/achievements ", "Fragment Mono", 400, 13), 40, "$", "Fragment Mono", 400, 13, TANGERINE)
        + doc.text(32 + doc.fonts.measure("~/achievements $ ", "Fragment Mono", 400, 13), 40, "gh badges --scraped", "Fragment Mono", 400, 13, TEXT)
    )

    ach_list = data["achievements"][:7]
    n = max(1, len(ach_list))
    accents = [TANGERINE, SAGE, BUTTER, BLUSH, TANGERINE, SAGE, BUTTER]
    span = 1140.0
    col_w = span / n
    start_x = 70.0

    for idx, ach in enumerate(ach_list):
        cx = start_x + idx * col_w + col_w / 2
        cy = 148.0
        col = accents[idx % len(accents)]
        tier = ach.get("tier", "")

        outer = _hex_points(0, 0, 56)
        inner = _hex_points(0, 0, 48)
        glyph = _achievement_glyph(ach["slug"], col)

        flip_anim = (
            f'<animateTransform attributeName="transform" type="scale" '
            f'keyTimes="0;0.74;0.82;0.90;1" values="1 1;1 1;0.08 1;1 1;1 1" '
            f'begin="{idx * 0.85:.2f}s" dur="7.5s" repeatCount="indefinite"/>'
            if not STATIC
            else ""
        )
        spin_cls = f"ach-in-{idx}"
        if not STATIC:
            doc.css.append(
                f"@keyframes ach-in-{idx} {{ 0% {{ opacity: 0; transform: rotate(-90deg) scale(0.5); }} "
                f"100% {{ opacity: 1; transform: rotate(0deg) scale(1); }} }} "
                f".{spin_cls} {{ animation: ach-in-{idx} 0.9s cubic-bezier(0.22,1,0.36,1) {idx * 0.12:.2f}s both; }}"
            )

        tier_chip = ""
        if tier:
            tier_chip = (
                f'<rect x="20" y="28" width="32" height="22" rx="11" fill="{col}" stroke="{BG}" stroke-width="2"/>'
                + doc.text(36, 43, tier, "Fragment Mono", 400, 11.5, BG, anchor="middle")
            )

        doc.body.append(
            f'<g transform="translate({cx:.1f} {cy})">'
            f'<g class="{spin_cls if not STATIC else ""}">'
            f"<g>{flip_anim}"
            f'<polygon points="{outer}" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.5"/>'
            f'<polygon points="{inner}" fill="{SURFACE_ALT}" stroke="{col}" stroke-width="1.6" stroke-opacity="0.75"/>'
            f"{glyph}"
            f"{tier_chip}"
            "</g></g></g>"
            + doc.text(
                cx,
                238,
                doc.fonts.truncate(ach["name"], col_w - 18, "Bricolage Grotesque", 700, 13.5),
                "Bricolage Grotesque",
                700,
                13.5,
                TEXT,
                anchor="middle",
            )
            + doc.text(
                cx,
                258,
                f"Tier {tier}" if tier else "Unlocked",
                "Fragment Mono",
                400,
                11,
                col if tier else MUTED,
                anchor="middle",
            )
        )

    return doc.render()


# ---------------------------------------------------------------------------
# Card 10: 4 Focus Area Solid Cards (1280 x 285)
# ---------------------------------------------------------------------------


def render_focus(fonts: FontEngine, icons: dict[str, dict[str, str]]) -> str:
    doc = SvgDoc(fonts, 1280, 285, "Core Focus Areas")
    # Four solid-colour cards inside the 1280px span
    cw = 304.0
    gap = 21.3
    ch = 266.0

    doc.defs.append(
        '<linearGradient id="card-shine" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.30"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
    )

    if not STATIC:
        doc.css.append(
            "@keyframes card-float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-5px); } } "
            "@keyframes card-shimmer { 0%, 40% { transform: translateX(-120px) skewX(-18deg); opacity: 0; } "
            "55% { opacity: 1; } 75%, 100% { transform: translateX(360px) skewX(-18deg); opacity: 0; } }"
        )

    for idx, card in enumerate(FOCUS_CARDS):
        cx = round(idx * (cw + gap), 1)
        cy = 10.0
        clip_id = f"fc-clip-{idx}"
        doc.defs.append(
            f'<clipPath id="{clip_id}"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="18"/></clipPath>'
        )
        fl_cls = f"fc-fl-{idx}"
        if not STATIC:
            doc.css.append(
                f".{fl_cls} {{ animation: card-float 4.6s ease-in-out {idx * 0.45:.2f}s infinite; }} "
                f".fc-sw-{idx} {{ animation: card-shimmer 6.5s ease-in-out {idx * 0.7:.2f}s infinite; }}"
            )

        prog_w = round((cw - 48) * card["progress"], 1)
        title_sz = 20.5
        while title_sz > 15.0 and doc.fonts.measure(card["title"], "Bricolage Grotesque", 800, title_sz) > cw - 44:
            title_sz -= 0.5
        doc.body.append(
            f'<g class="{fl_cls if not STATIC else ""}">'
            f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="18" fill="{card["bg"]}"/>'
            f'<g clip-path="url(#{clip_id})">'
            + render_icon(card["icon"], icons, cx + cw - 34, cy + ch - 40, 128, fill=BG, opacity=0.12)
            + (
                f'<rect class="fc-sw-{idx} rm-hide" x="{cx}" y="{cy - 10}" width="80" height="{ch + 20}" fill="url(#card-shine)"/>'
                if not STATIC
                else ""
            )
            + "</g>"
            # Tag pill
            + f'<rect x="{cx + 22}" y="{cy + 22}" width="{doc.fonts.measure(card["tag"], "Fragment Mono", 400, 10.5) + 20:.1f}" height="22" rx="11" fill="{BG}" fill-opacity="0.14"/>'
            + doc.text(cx + 32, cy + 37, card["tag"], "Fragment Mono", 400, 10.5, BG)
            + doc.text(cx + 22, cy + 82, card["title"], "Bricolage Grotesque", 800, title_sz, BG)
            + doc.text(cx + 22, cy + 120, card["line1"], "Bricolage Grotesque", 500, 14, BG, extra='opacity="0.88"')
            + doc.text(cx + 22, cy + 141, card["line2"], "Bricolage Grotesque", 500, 14, BG, extra='opacity="0.88"')
            + doc.text(cx + 22, cy + 214, card["metric"], "Fragment Mono", 400, 12, BG)
            + doc.text(cx + cw - 22, cy + 214, f"{int(card['progress'] * 100)}%", "Fragment Mono", 400, 12, BG, anchor="end")
            + f'<rect x="{cx + 22}" y="{cy + 228}" width="{cw - 44}" height="7" rx="3.5" fill="{BG}" fill-opacity="0.18"/>'
            + f'<rect x="{cx + 22}" y="{cy + 228}" width="{prog_w}" height="7" rx="3.5" fill="{BG}" fill-opacity="0.88"/>'
            + "</g>"
        )

    return doc.render()


# ---------------------------------------------------------------------------
# Card 11: 4 Pinned-Repo Style Half Cards (630 x 240 each, wrapped in links)
# ---------------------------------------------------------------------------


def render_project_card(
    fonts: FontEngine,
    icons: dict[str, dict[str, str]],
    proj: dict[str, Any],
    idx: int,
) -> str:
    doc = SvgDoc(fonts, 630, 240, f"Project: {proj['name']}")
    bg = proj["bg"]

    doc.defs.append(
        '<linearGradient id="prj-shine" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.26"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
    )
    doc.defs.append('<clipPath id="prj-clip"><rect x="0" y="0" width="630" height="240" rx="18"/></clipPath>')

    if not STATIC:
        doc.css.append(
            f"@keyframes prj-sweep {{ 0%, 45% {{ transform: translateX(-160px) skewX(-20deg); opacity: 0; }} "
            f"60% {{ opacity: 1; }} 85%, 100% {{ transform: translateX(740px) skewX(-20deg); opacity: 0; }} }} "
            f".prj-sw {{ animation: prj-sweep 7s ease-in-out {idx * 0.65:.2f}s infinite; }}"
        )

    doc.body.append(
        f'<rect x="0.5" y="0.5" width="629" height="239" rx="18" fill="{bg}" stroke="{BG}" stroke-opacity="0.18" stroke-width="1"/>'
        f'<g clip-path="url(#prj-clip)">'
        + render_icon(proj["chips"][0], icons, 565, 190, 130, fill=BG, opacity=0.10)
        + (
            '<rect class="prj-sw rm-hide" x="0" y="-10" width="90" height="260" fill="url(#prj-shine)"/>'
            if not STATIC
            else ""
        )
        + "</g>"
    )

    # Top row: repo name + Public chip + Star/Live badge
    name_txt = doc.fonts.truncate(proj["name"], 410.0, "Bricolage Grotesque", 800, 26)
    name_w = doc.fonts.measure(name_txt, "Bricolage Grotesque", 800, 26)
    chip_w = doc.fonts.measure(proj["chip"], "Fragment Mono", 400, 11) + 20
    chip_x = 30 + name_w + 14
    stat_w = doc.fonts.measure(proj["stat"], "Fragment Mono", 400, 12) + 24

    doc.body.append(
        doc.text(30, 56, name_txt, "Bricolage Grotesque", 800, 26, BG)
        + f'<rect x="{chip_x:.1f}" y="35" width="{chip_w:.1f}" height="24" rx="12" fill="{BG}" fill-opacity="0.15"/>'
        + doc.text(chip_x + 10, 51, proj["chip"], "Fragment Mono", 400, 11, BG)
        + f'<rect x="{600 - stat_w:.1f}" y="35" width="{stat_w:.1f}" height="26" rx="13" fill="{BG}"/>'
        + doc.text(600 - stat_w / 2, 52, proj["stat"], "Fragment Mono", 400, 12, bg, anchor="middle")
    )

    # Two-line description
    doc.body.append(
        doc.text(30, 102, proj["desc1"], "Bricolage Grotesque", 500, 16.5, BG, extra='opacity="0.90"')
        + doc.text(30, 128, proj["desc2"], "Bricolage Grotesque", 500, 16.5, BG, extra='opacity="0.90"')
    )

    # Bottom row: Language pill + tech-logo chips
    lang_w = doc.fonts.measure(proj["lang"], "Fragment Mono", 400, 12) + 34
    doc.body.append(
        f'<rect x="30" y="176" width="{lang_w:.1f}" height="32" rx="16" fill="{BG}"/>'
        f'<circle cx="46" cy="192" r="5" fill="{bg}"/>'
        + doc.text(58, 196.5, proj["lang"], "Fragment Mono", 400, 12, TEXT)
    )

    cx_chip = 30 + lang_w + 12
    for slug in proj["chips"]:
        doc.body.append(
            f'<circle cx="{cx_chip + 16:.1f}" cy="192" r="16" fill="{BG}" fill-opacity="0.14"/>'
            + render_icon(slug, icons, cx_chip + 16, 192, 17, fill=BG)
        )
        cx_chip += 38

    return doc.render()


# ---------------------------------------------------------------------------
# Card 12: 7 Link Buttons (172 x 72 each) & Animated Terminal Footer (1280 x 92)
# ---------------------------------------------------------------------------


def render_link_button(
    fonts: FontEngine,
    icons: dict[str, dict[str, str]],
    btn: dict[str, str],
    idx: int,
) -> str:
    doc = SvgDoc(fonts, 172, 72, f"Link: {btn['label']}")
    doc.add_card_frame(radius=14)
    acc = btn["accent"]

    doc.defs.append(
        f'<linearGradient id="ulg" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{acc}" stop-opacity="0.2"/>'
        f'<stop offset="50%" stop-color="{acc}" stop-opacity="1"/>'
        f'<stop offset="100%" stop-color="{acc}" stop-opacity="0.2"/>'
        "</linearGradient>"
    )
    if not STATIC:
        doc.css.append(
            f"@keyframes ul-pulse {{ 0%, 100% {{ opacity: 0.45; transform: scaleX(0.62); }} "
            f"50% {{ opacity: 1; transform: scaleX(1); }} }} "
            f".ul-bar {{ transform-origin: 86px 61px; animation: ul-pulse 3.2s ease-in-out {idx * 0.35:.2f}s infinite; }}"
        )

    ic_col = icon_color(btn["icon"], icons, on_light=False)
    if ic_col.upper() in {"#000000", "#181717", "#191919"}:
        ic_col = TEXT

    doc.body.append(
        render_icon(btn["icon"], icons, 86, 26, 20, fill=ic_col)
        + doc.text(86, 51, btn["label"], "Fragment Mono", 400, 12, TEXT, anchor="middle")
        + f'<rect class="{"ul-bar rm-show" if not STATIC else ""}" x="30" y="60" width="112" height="3" rx="1.5" fill="url(#ulg)"/>'
    )
    return doc.render()


def render_footer(fonts: FontEngine) -> str:
    doc = SvgDoc(fonts, 1280, 92, "Profile Footer")
    doc.add_card_frame()

    msg = "Thanks for stopping by — let's build something that scales."
    prompt = "~/am1ncmd $ "
    px = 42.0
    py = 52.0
    pw = doc.fonts.measure(prompt, "Fragment Mono", 400, 18)
    tx = px + pw
    char_w = doc.fonts.mono_char_width(18.0)
    n_chars = len(msg)

    doc.body.append(
        doc.text(px, py, "~/am1ncmd ", "Fragment Mono", 400, 18, MUTED)
        + doc.text(px + doc.fonts.measure("~/am1ncmd ", "Fragment Mono", 400, 18), py, "$ ", "Fragment Mono", 400, 18, TANGERINE)
    )

    full_w = round(n_chars * char_w + 4, 2)
    doc.mark_text(msg, "Fragment Mono", 400)

    if STATIC:
        doc.body.append(
            doc.text(tx, py, msg, "Fragment Mono", 400, 18, TEXT)
            + f'<rect x="{tx + full_w - 2:.2f}" y="{py - 16}" width="11" height="20" rx="2" fill="{TANGERINE}"/>'
        )
    else:
        kt = []
        vw = []
        vx = []
        dur = 11.0
        for c in range(n_chars + 1):
            frac = 0.05 + 0.45 * (c / n_chars)
            w = round(c * char_w, 2)
            kt.append(f"{frac:.4f}")
            vw.append(f"{w}")
            vx.append(f"{tx + w + 2:.2f}")
        doc.defs.append(
            f'<clipPath id="ftr-clip"><rect x="{tx:.2f}" y="26" width="{full_w}" height="38">'
            f'<animate attributeName="width" calcMode="discrete" keyTimes="0;{";".join(kt)};0.92;1" '
            f'values="0;{";".join(vw)};{full_w};0" dur="{dur}s" repeatCount="indefinite"/>'
            f"</rect></clipPath>"
        )
        doc.body.append(
            f'<g clip-path="url(#ftr-clip)">'
            + doc.text(tx, py, msg, "Fragment Mono", 400, 18, TEXT)
            + "</g>"
            + f'<rect x="{tx + full_w:.2f}" y="{py - 16}" width="11" height="20" rx="2" fill="{TANGERINE}">'
            f'<animate attributeName="x" calcMode="discrete" keyTimes="0;{";".join(kt)};0.92;1" '
            f'values="{tx + 2:.2f};{";".join(vx)};{tx + full_w:.2f};{tx + 2:.2f}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.48;0.5;0.96;1" dur="0.9s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return doc.render()


# ---------------------------------------------------------------------------
# README Generator & CLI Entrypoint
# ---------------------------------------------------------------------------


def build_readme() -> str:
    lines = [
        '<div align="center">',
        "",
        '<img src="profile/cards/header.svg" width="100%" alt="Amin Aenurahman GitHub Header" />',
        "",
        '<p>',
        '  <img src="https://komarev.com/ghpvc/?username=Am1nCmd&amp;color=FF8A3D&amp;style=for-the-badge&amp;label=PROFILE+VIEWS" alt="Profile Views" />',
        '</p>',
        "",
        '<img src="profile/cards/about.svg" width="100%" alt="About Amin Aenurahman" />',
        "",
        '<img src="profile/cards/tech-stack.svg" width="100%" alt="Tech Stack 3D Orbit" />',
        "",
        '<p>',
        '  <img src="profile/cards/stats.svg" width="49%" alt="GitHub Stats" />',
        '  <img src="profile/cards/languages.svg" width="49%" alt="Most Used Languages" />',
        '</p>',
        "",
        '<img src="profile/cards/streak.svg" width="100%" alt="Contribution Streak" />',
        "",
        '<img src="profile/cards/tetris.svg" width="100%" alt="Contribution Tetris" />',
        "",
        '<img src="profile/cards/activity.svg" width="100%" alt="60-Day Contribution Activity" />',
        "",
        '<img src="profile/cards/trophies.svg" width="100%" alt="GitHub Trophy Cabinet" />',
        "",
        '<img src="profile/cards/achievements.svg" width="100%" alt="GitHub Achievements" />',
        "",
        '<img src="profile/cards/focus.svg" width="100%" alt="Core Focus Areas" />',
        "",
        '<p>',
        f'  <a href="{PROJECTS[0]["url"]}"><img src="profile/cards/project-1.svg" width="49%" alt="{PROJECTS[0]["name"]}" /></a>',
        f'  <a href="{PROJECTS[1]["url"]}"><img src="profile/cards/project-2.svg" width="49%" alt="{PROJECTS[1]["name"]}" /></a>',
        '</p>',
        '<p>',
        f'  <a href="{PROJECTS[2]["url"]}"><img src="profile/cards/project-3.svg" width="49%" alt="{PROJECTS[2]["name"]}" /></a>',
        f'  <a href="{PROJECTS[3]["url"]}"><img src="profile/cards/project-4.svg" width="49%" alt="{PROJECTS[3]["name"]}" /></a>',
        '</p>',
        "",
        "<p>",
    ]
    for i, btn in enumerate(LINKS, start=1):
        lines.append(
            f'  <a href="{btn["url"]}"><img src="profile/cards/btn-{i}.svg" width="13.4%" alt="{btn["label"]}" /></a>'
        )
    lines.extend(
        [
            "</p>",
            "",
            '<img src="profile/cards/footer.svg" width="100%" alt="Footer" />',
            "",
            "</div>",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    fonts = FontEngine()
    icons = load_icons()
    data = fetch_github_data(PROFILE["username"])
    avatar_uri, tiles = load_avatar_assets(PROFILE["username"], data.get("avatar_url"))

    outputs: dict[str, str] = {
        "header.svg": render_header(fonts, data, icons, avatar_uri, tiles),
        "about.svg": render_about(fonts, avatar_uri),
        "tech-stack.svg": render_tech_stack(fonts, icons),
        "stats.svg": render_stats(fonts, data),
        "languages.svg": render_languages(fonts, data),
        "streak.svg": render_streak(fonts, data),
        "tetris.svg": render_tetris(fonts, data),
        "activity.svg": render_activity(fonts, data),
        "trophies.svg": render_trophies(fonts, data),
        "achievements.svg": render_achievements(fonts, data),
        "focus.svg": render_focus(fonts, icons),
        "footer.svg": render_footer(fonts),
    }

    for i, proj in enumerate(PROJECTS, start=1):
        outputs[f"project-{i}.svg"] = render_project_card(fonts, icons, proj, i - 1)
    for i, btn in enumerate(LINKS, start=1):
        outputs[f"btn-{i}.svg"] = render_link_button(fonts, icons, btn, i - 1)

    for fname, content in outputs.items():
        (CARDS_DIR / fname).write_text(content, encoding="utf-8")

    (ROOT / "README.md").write_text(build_readme(), encoding="utf-8")
    source_tag = "SAMPLE FALLBACK" if data.get("is_sample") else "LIVE GITHUB"
    print(f"Rendered {len(outputs)} cards into {CARDS_DIR} ({source_tag}, STATIC={int(STATIC)})")


if __name__ == "__main__":
    main()
