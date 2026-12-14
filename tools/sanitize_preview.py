#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sanitize_preview.py —— 只脱敏预览仓库里的正文，不动原稿和图片。"""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else r"E:\CTF\writeup-preview\source\_posts\spark-ctf"

FLAG_RE = re.compile(r"flag\{[^}]*\}", re.IGNORECASE)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{2,5})?\b")
DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:bxs\.team|ngrok\.io|trycloudflare\.com|natappfree\.cc|vip\.natapp\.cn)\b",
    re.IGNORECASE,
)


def sanitize(text):
    hits = {"flag": 0, "ip": 0, "domain": 0}
    text, hits["flag"] = FLAG_RE.subn("flag{REDACTED}", text)
    text, hits["domain"] = DOMAIN_RE.subn("example.com", text)
    text, hits["ip"] = IP_RE.subn("0.0.0.0", text)
    return text, hits


total = {"flag": 0, "ip": 0, "domain": 0}
for name in sorted(os.listdir(ROOT)):
    if not name.endswith(".md"):
        continue
    path = os.path.join(ROOT, name)
    with open(path, "r", encoding="utf-8") as f:
        old = f.read()
    new, hits = sanitize(old)
    if new != old:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
    for k in total:
        total[k] += hits[k]
    print("  %-12s flag=%d ip=%d domain=%d" % (name, hits["flag"], hits["ip"], hits["domain"]))

print("总计：flag %d / IP %d / 域名 %d" % (total["flag"], total["ip"], total["domain"]))
