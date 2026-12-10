#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sanitize.py —— 把 wp 复制一份并脱敏，用来做「可公开版」。

用法：
    python sanitize.py                    # 复制到 ../Spark CTF-public 并脱敏
    python sanitize.py --out D:/pub       # 指定输出目录

处理三样东西：
    1. flag{...}            -> flag{***REDACTED***}
    2. 裸 IP / IP:端口       -> 0.0.0.0 / 0.0.0.0:0000
    3. 靶机域名              -> example.com
原目录一个字节都不改。
"""
import argparse
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)

FLAG_RE = re.compile(r"flag\{[^}]*\}", re.IGNORECASE)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{2,5})?\b")
# 常见靶场/临时域名后缀，按需补充
DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:bxs\.team|ngrok\.io|trycloudflare\.com|natappfree\.cc|vip\.natapp\.cn)\b",
    re.IGNORECASE,
)

REPLACERS = [
    (FLAG_RE, "flag{***REDACTED***}"),
    (DOMAIN_RE, "example.com"),
    (IP_RE, "0.0.0.0"),
]


def sanitize_text(text):
    hits = {"flag": 0, "ip": 0, "domain": 0}
    for pattern, repl in REPLACERS:
        key = "flag" if pattern is FLAG_RE else ("domain" if pattern is DOMAIN_RE else "ip")
        text, n = pattern.subn(repl, text)
        hits[key] += n
    return text, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(SRC), os.path.basename(SRC) + "-public"))
    args = ap.parse_args()

    if os.path.abspath(args.out).lower() == os.path.abspath(SRC).lower():
        raise SystemExit("输出目录不能是原目录")

    # 注意：保留输出目录里的 .git，否则重新脱敏会把本地仓库和远端配置一起删掉
    if os.path.exists(args.out):
        for name in os.listdir(args.out):
            if name == ".git":
                continue
            p = os.path.join(args.out, name)
            if os.path.isdir(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
    shutil.copytree(SRC, args.out, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git"))

    total = {"flag": 0, "ip": 0, "domain": 0}
    changed = 0
    for name in os.listdir(args.out):
        if not name.lower().endswith(".md"):
            continue
        path = os.path.join(args.out, name)
        with open(path, "r", encoding="utf-8") as f:
            old = f.read()
        new, hits = sanitize_text(old)
        if new != old:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
            changed += 1
            print(f"  {name}: flag={hits['flag']} ip={hits['ip']} domain={hits['domain']}")
        for k in total:
            total[k] += hits[k]

    print(f"\n共处理 {changed} 个文件 -> {args.out}")
    print(f"总计：flag {total['flag']} / IP {total['ip']} / 域名 {total['domain']}")
    print("注意：脱敏只是减少泄漏面，公开前请自己再通读一遍（尤其是截图里可能带 flag）。")


if __name__ == "__main__":
    main()
