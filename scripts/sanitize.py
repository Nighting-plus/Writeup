#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""sanitize.py —— 从「原稿目录」生成「可公开版」，并按赛事分目录放进仓库。

原稿目录（含 flag、IP、靶机域名，只在本机）
    E:\CTF\writeup\<赛事名>\*.md
仓库目录（本文件所在仓库的根）
    <repo>\<赛事名>\*.md

用法：
    python scripts/sanitize.py                 # 处理原稿目录下所有赛事子目录
    python scripts/sanitize.py --only "Spark CTF"
    python scripts/sanitize.py --src D:/other --only abc

处理三样东西：
    1. flag{...}   -> flag{***REDACTED***}
    2. 裸 IP[:端口] -> 0.0.0.0
    3. 靶机域名    -> example.com
原稿目录一个字节都不改。仓库根目录的 .git 不会被动（脚本只动 <repo>/<赛事名>/）。
"""
import argparse
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ROOT = os.path.dirname(HERE)          # 仓库根 = scripts 的父目录
DEFAULT_SRC = r"E:\CTF\writeup"           # 原稿根目录，换机器改这一行

FLAG_RE = re.compile(r"flag\{[^}]*\}", re.IGNORECASE)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{2,5})?\b")
DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:bxs\.team|ngrok\.io|trycloudflare\.com|natappfree\.cc|vip\.natapp\.cn)\b",
    re.IGNORECASE,
)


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
    """Jekyll 只渲染带 front matter 的文件，没有就补一个（title 取第一个 H1）。"""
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
        print(f"[skip] {name}: 原稿目录不存在")
        return

    # 清空旧的目标子目录（仓库根的 .git 不在这里，安全）
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git", "scripts", ".gitignore", ".gitattributes"))

    # Jekyll 约定：目录的首页必须是 index.md，README.md 不会被当首页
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
            crumb_url = "/" + name.replace(" ", "%20") + "/" if not is_index else None
            new = with_front_matter(new, name, crumb, crumb_url)
            if new != old:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(new)
                files += 1
            for k in total:
                total[k] += hits[k]
    print(
        f"[ok] {name}: {files} 个 md 改动 | flag {total['flag']} / IP {total['ip']} / 域名 {total['domain']}"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=DEFAULT_SRC, help="原稿根目录")
    ap.add_argument("--only", default=None, help="只处理某个赛事子目录")
    args = ap.parse_args()

    if not os.path.isdir(args.src):
        raise SystemExit(f"原稿根目录不存在: {args.src}")

    if args.only:
        names = [args.only]
    else:
        names = sorted(
            d for d in os.listdir(args.src)
            if os.path.isdir(os.path.join(args.src, d)) and not d.startswith(".")
        )

    for name in names:
        process(name, args.src)

    print("\n提醒：截图无法自动脱敏，公开前自己翻一遍有没有 flag 明文。")


if __name__ == "__main__":
    main()
