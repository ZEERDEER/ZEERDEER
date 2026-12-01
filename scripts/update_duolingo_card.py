#!/usr/bin/env python3
"""Fetch public Duolingo profile data and generate duolingo-card.svg.

No auth, no password: uses Duolingo's public
https://www.duolingo.com/2017-06-30/users?username=<name> endpoint.
On fetch/parse failure exits non-zero so the workflow keeps the last-good SVG.
Duo artwork is the official mascot illustration (Wikipedia File:Duo from
Duolingo.svg, sourced from design.duolingo.com), inlined so the card stays
self-contained.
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

# Official Duo mascot illustration (24 paths, viewBox 0 0 540.76193 486),
# scaled to 140px tall at the left of the card.
DUO_ART = """<g id="g51">
    <path d="m 2.902574,366.48644 141.224576,-255.062 c 7.5704,-13.67072 26.24424,-15.97942 36.88051,-4.55882 51.10412,54.87146 61.47609,137.7644 24.16556,205.15081 -37.31196,67.3864 -113.027376,102.50539 -186.589826,88.1975 -15.31081,-2.97873 -23.25123,-20.05677 -15.68083,-33.72749 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path2" style="fill:#58cc02;fill-opacity:1"/>
    <path d="m 522.17848,400.21393 c -73.56245,14.30789 -149.27786,-20.8111 -186.58983,-88.1975 -37.31054,-67.38641 -26.93857,-150.27935 24.16555,-205.15081 10.63628,-11.4206 29.31011,-9.1119 36.88052,4.55882 l 141.22458,255.062 c 7.5704,13.67072 -0.37002,30.74876 -15.68083,33.72749 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path3" style="fill:#58cc02;fill-opacity:1"/>
    <path d="m 171.66003,460.96427 c 0,-13.83645 11.2163,-25.05275 25.05275,-25.05275 h 39.1792 c 13.83501,0 25.05275,11.2163 25.05275,25.05275 0,13.83645 -11.21774,25.05275 -25.05275,25.05275 h -39.1792 c -13.83644,0 -25.05275,-11.2163 -25.05275,-25.05275 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path4" style="fill:#f49000;fill-opacity:1"/>
    <path d="m 279.89001,460.96427 c 0,-13.83645 11.2163,-25.05275 25.05275,-25.05275 h 39.1792 c 13.83501,0 25.05275,11.2163 25.05275,25.05275 0,13.83645 -11.21774,25.05275 -25.05275,25.05275 h -39.1792 c -13.83645,0 -25.05275,-11.2163 -25.05275,-25.05275 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path5" style="fill:#f49000;fill-opacity:1"/>
    <path d="m 166.49262,5.16456 c 50.71695,21.4497 85.46736,32.17455 104.24978,32.17455 18.65956,0 52.85707,-10.58341 102.59254,-31.75025 33.23175,-14.1436 71.63664,1.3315 85.78024,34.56325 3.44732,8.09757 5.22313,16.80803 5.22313,25.60849 v 201.7092 c 0,107.33994 -87.01601,194.35595 -194.35737,194.35595 -107.33994,0 -194.355946,-87.01601 -194.355946,-194.35595 V 65.39487 C 75.624994,29.27869 104.90368,0 141.01986,0 c 8.75189,0 17.41377,1.75581 25.47277,5.16456 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path6" style="display:inline;fill:#58cc02;fill-opacity:1" clip-path="none"/>
    <path d="m 177.52034,35.5533 58.83595,63.90765 c 3.08587,3.42589 1.93725,8.85761 -2.27012,10.72771 -20.21535,8.98762 -44.33519,3.91734 -59.55027,-12.9664 -15.21366,-16.88517 -17.73951,-41.3836 -6.68178,-60.53461 2.30155,-3.98449 6.57892,-4.56024 9.66622,-1.13434 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path7" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 228.53874,91.2148 c 21.3397,21.62686 58.97311,21.62686 82.74436,0 23.76983,-21.62685 -3.57304,125.94949 -3.57304,125.56947 0,-0.18001 -12.70495,-0.23287 -38.1163,-0.15572 -6.81179,0.0214 -19.08387,0.0729 -36.81623,0.15572 -17.05375,-98.13088 -18.46669,-139.98736 -4.2388,-125.56946 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path8" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 145.18721,50.74553 57.58732,63.90908 c 3.08587,3.42446 1.93582,8.85761 -2.27155,10.72771 -20.21535,8.98618 -44.33519,3.91592 -59.54885,-12.96783 -15.21366,-16.88375 -17.7395,-41.38361 -6.68178,-60.53318 2.30155,-3.98592 7.82755,-4.56024 10.91486,-1.13577 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path9" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 172.4215,68.53933 h 1.52579 c 42.5151,0 76.97977,34.4661 76.97977,76.9812 v 39.63352 c 0,42.51509 -34.46467,76.97977 -76.97977,76.97977 h -1.52579 c -42.51366,0 -76.979766,-34.46467 -76.979766,-76.97977 v -39.63352 c 0,-42.51509 34.466096,-76.98119 76.979766,-76.98119 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path10" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 372.75205,36.63765 c 11.05773,19.14958 8.5333,43.64944 -6.68178,60.53319 -15.21366,16.88374 -39.3335,21.95401 -59.54885,12.96782 -4.20736,-1.8701 -5.35742,-7.30324 -2.27012,-10.7277 l 57.58589,-63.90908 c 3.08731,-3.42447 8.61331,-2.85015 10.91486,1.13578 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path11" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 406.2881,51.8813 c 11.05773,19.14958 8.5333,43.64944 -6.68178,60.53319 -15.21366,16.88375 -39.3335,21.95401 -59.54885,12.96783 -4.20736,-1.8701 -5.35743,-7.30324 -2.27012,-10.72771 l 57.58589,-63.90908 c 3.08731,-3.42447 8.61331,-2.85015 10.91486,1.13577 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path12" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 366.03741,68.53933 h 1.54294 c 42.50938,0 76.97119,34.46181 76.97119,76.97119 v 39.65208 c 0,42.50938 -34.46181,76.9712 -76.97119,76.9712 h -1.23149 c -42.27366,0 -76.6369,-34.09322 -76.96834,-76.36688 l -0.31144,-39.65066 c -0.3343,-42.50938 33.85464,-77.23978 76.36402,-77.57408 0.20144,-0.0014 0.40288,-0.0028 0.60432,-0.0028 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path13" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 176.23313,95.97791 c 29.46584,0 53.35281,23.88697 53.35281,53.35281 v 32.01169 c 0,29.46584 -23.88698,53.35281 -53.35281,53.35281 -29.46583,0 -53.35281,-23.88697 -53.35281,-53.35281 v -32.01169 c 0,-29.46583 23.88697,-53.35281 53.35281,-53.35281 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path14" style="fill:#ffffff;fill-opacity:1"/>
    <path d="m 363.73014,95.97791 c 29.46583,0 53.35281,23.88697 53.35281,53.35281 v 32.01169 c 0,29.46584 -23.88698,53.35281 -53.35281,53.35281 -29.46583,0 -53.35281,-23.88697 -53.35281,-53.35281 v -32.01169 c 0,-29.46583 23.88698,-53.35281 53.35281,-53.35281 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path15" style="fill:#ffffff;fill-opacity:1"/>
    <path d="m 184.61643,126.46523 c 13.89216,0 25.15275,11.2606 25.15275,25.15276 v 27.43858 c 0,13.89073 -11.26059,25.15132 -25.15275,25.15132 -13.89073,0 -25.15133,-11.26059 -25.15133,-25.15132 v -27.43858 c 0,-13.89216 11.2606,-25.15276 25.15133,-25.15276 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path16" style="fill:#4b4b4b;fill-opacity:1"/>
    <path d="m 270.53666,185.9155 c 15.03937,0 27.23143,12.19207 27.23143,27.23144 v 8.68902 c 0,15.03937 -12.19207,27.23144 -27.23143,27.23144 -15.03937,0 -27.23143,-12.19207 -27.23143,-27.23144 v -8.68902 c 0,-15.03937 12.19206,-27.23144 27.23143,-27.23144 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path17" style="fill:#f49000;fill-opacity:1"/>
    <path d="m 232.63466,214.87846 c 3.22874,-16.68088 19.2253,-28.96295 38.10915,-28.96295 17.68379,0 33.41319,12.57209 36.58479,28.96295 v 1.52437 c 0,1.18578 -0.38288,1.63294 -1.52436,1.52436 l -35.06042,6.09747 c -0.7029,0.004 -0.82147,0.004 -1.52436,0 l -35.06042,-6.09746 c -1.14006,0.10858 -1.52437,-0.33859 -1.52437,-1.52436 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path18" style="fill:#ffc200;fill-opacity:1"/>
    <path d="m 261.59762,198.11043 c 5.24027,-2.09582 10.82914,-2.09582 16.76802,0" fill="none" fill-rule="evenodd" stroke="#ffde00" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" id="path43" style="stroke-miterlimit:10" clip-path="none"/>
    <path d="m 355.34542,126.46523 c 13.89216,0 25.15275,11.2606 25.15275,25.15276 v 27.43858 c 0,13.89073 -11.26059,25.15132 -25.15275,25.15132 -13.89073,0 -25.15132,-11.26059 -25.15132,-25.15132 v -27.43858 c 0,-13.89216 11.26059,-25.15276 25.15132,-25.15276 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path19" style="fill:#4b4b4b;fill-opacity:1"/>
    <path d="m 202.96311,324.64995 48.91543,-0.0171 c 2.623,-0.001 4.48024,2.4187 3.6702,4.77882 -3.89449,11.33774 -15.21365,19.17101 -28.13719,19.1753 -12.92354,0.004 -24.23699,-7.81898 -28.12148,-19.1553 -0.80862,-2.3587 1.05148,-4.78025 3.67305,-4.78168 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path20" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 288.3276,324.64995 48.91543,-0.0171 c 2.623,-0.001 4.48024,2.4187 3.67019,4.77882 -3.89449,11.33774 -15.21366,19.17101 -28.1372,19.1753 -12.92354,0.004 -24.23699,-7.81898 -28.12148,-19.1553 -0.80861,-2.3587 1.05149,-4.78025 3.67305,-4.78168 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path21" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 245.64535,365.80784 48.91543,-0.0172 c 2.62157,-10e-4 4.48024,2.4187 3.6702,4.77882 -3.89449,11.33774 -15.21366,19.17102 -28.1372,19.1753 -12.92354,0.004 -24.23699,-7.82041 -28.12148,-19.1553 -0.80862,-2.3587 1.05148,-4.78025 3.67305,-4.78168 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path22" style="fill:#89e219;fill-opacity:1"/>
    <path d="m 147.27017,141.27316 c 0,-9.02048 7.31468,-16.33229 16.33944,-16.33229 9.02333,0 16.338,7.31181 16.338,16.33229 0,9.02048 -7.31467,16.33228 -16.338,16.33228 -9.02476,0 -16.33944,-7.31181 -16.33944,-16.33228 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path23" style="fill:#ffffff;fill-opacity:1"/>
    <path d="m 314.95043,141.27316 c 0,-9.02048 7.31467,-16.33229 16.33943,-16.33229 9.02333,0 16.338,7.31181 16.338,16.33229 0,9.02048 -7.31467,16.33228 -16.338,16.33228 -9.02476,0 -16.33943,-7.31181 -16.33943,-16.33228 z" fill="none" stroke-linecap="butt" stroke-linejoin="miter" id="path24" style="fill:#ffffff;fill-opacity:1"/>
  </g>"""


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
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="460" height="165" viewBox="0 0 460 165">
  <rect width="460" height="165" rx="6" fill="#1a1b27"/>
  <g transform="translate(10,12) scale(0.28807)">
{DUO_ART}
  </g>
  <text x="182" y="40" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="16" font-weight="700" fill="#c0caf5">Duolingo</text>
  <text x="436" y="40" text-anchor="end" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="13" fill="#7aa2f7">{esc(USERNAME)}</text>
  <text x="182" y="96" font-family="Segoe UI, Ubuntu, Sans-Serif">
    <tspan font-size="34">\U0001f525</tspan><tspan font-size="40" font-weight="700" fill="#58cc02" dx="8">{streak:,}</tspan><tspan font-size="16" fill="#9aa5ce" dx="10">天连击</tspan>
  </text>
  <text x="182" y="130" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="14" fill="#c0caf5">{esc(lang)} · {lang_xp:,} XP</text>
  <text x="436" y="130" text-anchor="end" font-family="Segoe UI, Ubuntu, Sans-Serif" font-size="12" fill="#565f89">{esc(since)}</text>
</svg>
'''
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"streak={streak} totalXp={total_xp} lang={lang} langXp={lang_xp} since={since}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
