#!/usr/bin/env python3
"""Fetch public Duolingo profile data and generate duolingo-card.svg.

No auth, no password: uses Duolingo's public
https://www.duolingo.com/2017-06-30/users?username=<name> endpoint.
On fetch/parse failure exits non-zero so the workflow keeps the last-good SVG.
The Duo owl is the official Duolingo logo mark (Simple Icons, CC0 path data),
inlined so the card stays self-contained.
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

# Duo owl logo mark, Simple Icons (duolingo.svg, 24x24 viewBox), fill #58cc02.
DUO_PATH = "M14.484 18.213c1.142 1.033 2.657 1.662 4.316 1.662l.294-.001c1.985-.038 3.749-.976 4.905-2.422v1.98c0 2.522-2.043 4.568-4.567 4.568H4.569C2.045 23.998.002 21.954.002 19.43v-1.92c1.181 1.443 2.976 2.365 4.985 2.365l.35-.001c1.61-.027 3.076-.646 4.191-1.648.555.764 1.456 1.26 2.473 1.26 1.023 0 1.928-.502 2.483-1.273zm-5.349-.996c-.989 1.022-2.375 1.658-3.909 1.658h-.239c-2.229 0-4.146-1.343-4.987-3.262v-7.16c.281-.64.68-1.216 1.169-1.699-.035-.731.132-1.469.511-2.128.256-.44.867-.504 1.21-.124l.766.851c.007-.003.014-.003.021-.005-.098-.78.037-1.587.419-2.308.24-.45.757-.53 1.114-.164 0 0 3.939 3.979 4.035 4.084 1.542 1.348 4.066 1.287 5.686-.18.002-.003.007-.005.009-.007.042-.042 3.855-3.9 3.855-3.9.3361-.3451.8619-.3101 1.113.164.385.724.518 1.535.417 2.32.002.001.003.001.004.002l.007.002c.001 0 .002 0 .003.001l.776-.86c.342-.38.954-.316 1.207.124.387.673.553 1.427.509 2.173.496.501.897 1.099 1.169 1.762v6.941c-.816 1.978-2.761 3.373-5.032 3.373H18.8c-1.547 0-2.945-.648-3.936-1.686a.8386.8386 0 0 0-.009-.067c.313-.017.528-.162.688-.33.152-.16.299-.397.299-.776 0 0-.022-.312-.024-.324.693.767 1.696 1.249 2.811 1.249 2.092 0 3.787-1.696 3.787-3.787v-2.243c0-2.092-1.697-3.787-3.787-3.787-2.093 0-3.787 1.695-3.787 3.787v2.243c0 .266.027.526.079.776-.712-.784-1.744-1.278-2.842-1.278-1.239 0-2.339.523-3.064 1.355.063-.274.097-.56.097-.853v-2.243c0-2.092-1.697-3.787-3.788-3.787-2.09 0-3.787 1.695-3.787 3.787v2.243c0 2.093 1.697 3.787 3.787 3.787 1.151 0 2.182-.513 2.876-1.322-.008.035-.039.395-.039.395 0 .378.147.616.298.775.16.168.374.312.688.331a.7783.7783 0 0 0-.012.097zm.997.073c.729.131 1.733.305 1.792.305h.157c.059 0 1.789-.303 1.789-.303-.327.705-1.041 1.194-1.869 1.194-.829 0-1.543-.49-1.869-1.196zm-.971-1.379c.246-1.313 1.462-2.259 2.918-2.259 1.324 0 2.521.97 2.763 2.259v.105c0 .082-.029.115-.103.106l-2.658.473h-.157l-2.66-.476c-.075.01-.103-.023-.103-.105Zm8.023-6.392c.255-.14.549-.22.861-.22.992 0 1.798.804 1.798 1.798v1.919c0 .991-.804 1.797-1.798 1.797-.991 0-1.797-.803-1.797-1.797v-1.542c.034.003.068.005.103.005.64 0 1.16-.518 1.16-1.156 0-.312-.125-.596-.327-.804zM5.162 9.461c.227-.104.48-.162.746-.162.991 0 1.798.804 1.798 1.798v1.919c0 .991-.804 1.797-1.798 1.797-.991 0-1.797-.803-1.797-1.797v-1.571c.089.022.182.034.278.034.641 0 1.16-.518 1.16-1.156 0-.342-.149-.65-.387-.862ZM.002 6.554V4.568C.002 2.044 2.045 0 4.569 0h14.865c2.522 0 4.565 2.044 4.565 4.568v2.041a5.1847 5.1847 0 0 0-.164-.197 4.8592 4.8592 0 0 0-.646-2.284c-.433-.754-1.315-1.037-2.07-.786a4.785 4.785 0 0 0-.327-.774h-.001c-.287-.54-.758-.835-1.248-.908-.493-.073-1.033.072-1.464.515l-3.82 3.864c-1.226 1.11-3.127 1.199-4.313.205-.103-.109-4.025-4.071-4.025-4.071-.427-.438-.966-.584-1.46-.51-.489.073-.961.367-1.248.907v.002c-.133.25-.241.508-.327.771-.753-.252-1.635.029-2.071.782 0 0-.001.001-.001.002-.4.694-.613 1.459-.645 2.23-.057.065-.113.13-.167.197z"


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
  <g transform="translate(20,33) scale(4.0833)">
    <path d="{DUO_PATH}" fill="#58cc02"/>
  </g>
  <text x="69" y="152" text-anchor="middle" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="11" fill="#565f89">{esc(since)}</text>
  <text x="140" y="42" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="16" font-weight="700" fill="#c0caf5">Duolingo</text>
  <text x="376" y="42" text-anchor="end" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="13" fill="#7aa2f7">{esc(USERNAME)}</text>
  <text x="140" y="98" font-family="Segoe UI, Ubuntu, Sans-Serif">
    <tspan font-size="34">\U0001f525</tspan><tspan font-size="40" font-weight="700" fill="#58cc02" dx="8">{streak:,}</tspan><tspan font-size="16" fill="#9aa5ce" dx="10">天连击</tspan>
  </text>
  <text x="140" y="132" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="14" fill="#c0caf5">{esc(lang)} · {lang_xp:,} XP</text>
</svg>
'''
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"streak={streak} totalXp={total_xp} lang={lang} langXp={lang_xp} since={since}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
