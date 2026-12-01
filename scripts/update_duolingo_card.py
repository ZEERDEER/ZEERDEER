#!/usr/bin/env python3
"""Fetch public Duolingo profile data and generate duolingo-card.svg.

No auth, no password: uses Duolingo's public
https://www.duolingo.com/2017-06-30/users?username=<name> endpoint.
On fetch/parse failure exits non-zero so the workflow keeps the last-good SVG.
"""
import html
import json
import sys
import urllib.request
from datetime import datetime, timezone

USERNAME = "zeerdeer"
API_URL = f"https://www.duolingo.com/2017-06-30/users?username={USERNAME}"
OUT = "duolingo-card.svg"

UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

LANG_ZH = {
    "Japanese": "日语",
    "English": "英语",
    "Korean": "韩语",
    "French": "法语",
    "Spanish": "西班牙语",
    "German": "德语",
    "Italian": "意大利语",
    "Portuguese": "葡萄牙语",
    "Russian": "俄语",
    "Chinese": "中文",
}


def main():
    req = urllib.request.Request(API_URL, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.load(resp)
    users = data.get("users") or []
    if not users:
        print("no user data", file=sys.stderr)
        return 1
    u = users[0]
    streak = int(u.get("streak") or 0)
    total_xp = int(u.get("totalXp") or 0)
    courses = u.get("courses") or []
    top = max(courses, key=lambda c: c.get("xp") or 0) if courses else {}
    lang_en = top.get("title") or ""
    lang = LANG_ZH.get(lang_en, lang_en)
    lang_xp = int(top.get("xp") or 0)
    created = u.get("creationDate")
    since = ""
    if created:
        dt = datetime.fromtimestamp(int(created), tz=timezone.utc)
        since = f"自 {dt.year} 年 {dt.month} 月"

    esc = html.escape
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="165" viewBox="0 0 400 165">
  <rect width="400" height="165" rx="6" fill="#1a1b27"/>
  <text x="24" y="34" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="15" font-weight="700" fill="#c0caf5">Duolingo</text>
  <text x="376" y="34" text-anchor="end" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="13" fill="#7aa2f7">{esc(USERNAME)}</text>
  <text x="24" y="96" font-family="Segoe UI, Ubuntu, Sans-Serif">
    <tspan font-size="34">\U0001f525</tspan><tspan font-size="40" font-weight="700" fill="#58cc02" dx="8">{streak:,}</tspan><tspan font-size="16" fill="#9aa5ce" dx="10">天连击</tspan>
  </text>
  <text x="24" y="130" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="14" fill="#c0caf5">{esc(lang)} · {lang_xp:,} XP</text>
  <text x="376" y="130" text-anchor="end" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="12" fill="#565f89">{esc(since)}</text>
</svg>
'''
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"streak={streak} totalXp={total_xp} lang={lang} langXp={lang_xp} since={since}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
