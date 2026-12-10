#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sanitize.py —— 从「原稿目录」生成「可公开版」，按赛事分目录放进仓库。

原稿：E:\\CTF\\writeup\\<赛事>\\*.md（含 flag / IP / 靶机域名，只在本机）
仓库：<repo>\\<赛事>\\*.md（本脚本在 <repo>/scripts 下）

用法：
    python scripts/sanitize.py                 # 处理原稿根下所有赛事子目录
    python scripts/sanitize.py --only "Spark CTF"
    python scripts/sanitize.py --src D:/other --only abc

做四件事：
    1. 复制原稿到 <repo>/<赛事>/
    2. 目录里的 README.md 改名成 index.md（Jekyll 的目录首页约定）
    3. 补 front matter（layout / title / 面包屑）
    4. 脱敏：flag{...} -> flag{***REDACTED***}、裸 IP -> 0.0.0.0、靶机域名 -> example.com
原稿一个字节都不改；仓库根的 .git 也不会被动。
"""
import argparse
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ROOT = os.path.dirname(HERE)          # 仓库根
DEFAULT_SRC = r"E:\CTF\writeup"           # 原稿根，换机器改这一行

FLAG_RE = re.compile(r"flag\{[^}]*\}", re.IGNORECASE)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{2,5})?\b")
DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:bxs\.team|ngrok\.io|trycloudflare\.com|natappfree\.cc|vip\.natapp\.cn)\b",
    re.IGNORECASE,
)

SKIP_NAMES = {"scripts", "assets", "_layouts", "node_modules"}


def sanitize_text(text):
    hits = {"flag": 0, "ip": 0, "domain": 0}
    for key, pattern, repl in (
        ("flag", FLAG_RE, "flag{***REDACTED***}"),
        ("domain", DOMAIN_RE, "example.com"),
        ("ip", IP_RE, "0.0.0.0"),
    ):
        text, n = pattern.subn(repl, text)
        hits[key] += n
    return text, hits


def _first_heading(text):
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            return s[2:].strip()
    return None


def with_front_matter(text, fallback_title, crumb=None, crumb_url=None):
    if text.lstrip().startswith("---"):
        return text
    title = _first_heading(text) or fallback_title
    title = str(title).replace('"', "'").strip()
    head = '---\nlayout: default\ntitle: "%s"\n' % title
    if crumb:
        head += 'crumb: "%s"\ncrumb_url: "%s"\n' % (crumb, crumb_url)
    head += '---\n\n'
    return head + text


def process(name, src_root):
    src = os.path.join(src_root, name)
    dst = os.path.join(OUT_ROOT, name)
    if not os.path.isdir(src):
        print("[skip] %s: 原稿目录不存在" % name)
        return

    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(
        src, dst,
        ignore=shutil.ignore_patterns(".git", ".gitignore", ".gitattributes", "scripts"),
    )

    # Jekyll：目录首页必须是 index.md
    readme = os.path.join(dst, "README.md")
    if os.path.exists(readme):
        idx = os.path.join(dst, "index.md")
        if os.path.exists(idx):
            os.remove(idx)
        os.replace(readme, idx)

    total = {"flag": 0, "ip": 0, "domain": 0}
    files = 0
    for root, _dirs, names in os.walk(dst):
        for fn in names:
            if not fn.lower().endswith(".md"):
                continue
            p = os.path.join(root, fn)
            with open(p, "r", encoding="utf-8") as f:
                old = f.read()

            new, hits = sanitize_text(old)
            rel = os.path.relpath(p, dst).replace(os.sep, "/")
            is_index = rel.lower() == "index.md"
            crumb = None if is_index else name
            crumb_url = ("/" + name.replace(" ", "%20") + "/") if not is_index else None
            new = with_front_matter(new, name, crumb, crumb_url)

            if new != old:
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new)
                files += 1
            for k in total:
                total[k] += hits[k]

    print("[ok] %s: %d 个 md | flag %d / IP %d / 域名 %d"
          % (name, files, total["flag"], total["ip"], total["domain"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=DEFAULT_SRC, help="原稿根目录")
    ap.add_argument("--only", default=None, help="只处理某个赛事子目录")
    args = ap.parse_args()

    if not os.path.isdir(args.src):
        raise SystemExit("原稿根目录不存在: %s" % args.src)

    if args.only:
        names = [args.only]
    else:
        names = sorted(
            d for d in os.listdir(args.src)
            if os.path.isdir(os.path.join(args.src, d))
            and not d.startswith(".")
            and not d.startswith("_")
            and "backup" not in d.lower()
            and d.lower() not in SKIP_NAMES
        )

    for name in names:
        process(name, args.src)

    print("\n提醒：截图无法自动脱敏，公开前自己翻一遍有没有 flag 明文。")


if __name__ == "__main__":
    main()
