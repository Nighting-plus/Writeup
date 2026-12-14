#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""import_spark_ctf.py —— 一次完成：复制图片 → 导入正文 → 脱敏 → 生成封面 → 最终排版。"""
import os
import re
import shutil
import subprocess
import sys

SRC = r"E:\CTF\writeup\Spark CTF"
ROOT = r"E:\CTF\writeup-preview"
POSTS = os.path.join(ROOT, "source", "_posts", "spark-ctf")
PAGE_DIR = os.path.join(ROOT, "source", "spark-ctf")
IMG_DIR = os.path.join(PAGE_DIR, "images")
TOOLS = os.path.join(ROOT, "tools")

# 原稿文件的真实创建时间
DATES = {
    "week1.md": "2026-10-04 11:49:36",
    "week2.md": "2026-10-10 20:37:17",
    "week3.md": "2026-10-23 13:07:38",
    "week4.md": "2026-11-03 23:32:59",
}

FLAG_RE = re.compile(r"flag\{[^}]*\}", re.IGNORECASE)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{2,5})?\b")
DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:bxs\.team|ngrok\.io|trycloudflare\.com|natappfree\.cc|vip\.natapp\.cn)\b",
    re.IGNORECASE,
)


def sanitize(text):
    text = FLAG_RE.sub("flag{REDACTED}", text)
    text = DOMAIN_RE.sub("example.com", text)
    return IP_RE.sub("0.0.0.0", text)


def strip_front_matter(text):
    if text.lstrip().startswith("---"):
        parts = text.lstrip().split("---", 2)
        if len(parts) == 3:
            return parts[2].lstrip("\r\n")
    return text


def run_tool(name):
    path = os.path.join(TOOLS, name)
    print("run", path)
    subprocess.run([sys.executable, path], check=True)


os.makedirs(POSTS, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)

# 图片整份复制（按用户要求，图片不做脱敏）
src_images = os.path.join(SRC, "images")
for name in os.listdir(src_images):
    src = os.path.join(src_images, name)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(IMG_DIR, name))

for name, date in DATES.items():
    path = os.path.join(SRC, name)
    with open(path, "r", encoding="utf-8") as f:
        body = sanitize(strip_front_matter(f.read()))

    # 绝对路径，兼容 /spark-ctf/week1/ 这种干净 URL
    body = re.sub(r"!\[([^\]]*)\]\(images/", r"![\1](/spark-ctf/images/", body)
    body = re.sub(r"\]\(images/", "](/spark-ctf/images/", body)

    title = name.replace(".md", "").title()
    front = (
        "---\n"
        "title: %s\n"
        "date: %s\n"
        "categories:\n"
        "  - Spark CTF\n"
        "tags:\n"
        "  - CTF\n"
        "  - Writeup\n"
        "---\n\n" % (title, date)
    )
    out = os.path.join(POSTS, name)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(front + body)
    print("imported", out)

page = """---
title: Spark CTF
comments: false
top_img: false
---

2026 年 10 月的训练赛记录，按周整理。每篇尽量写清三件事：**怎么发现、为什么有效、踩了什么坑**。

## 目录

- [Week 1 — Web / Pwn / Reverse / Misc / Crypto](/spark-ctf/week1/)
- [Week 2 — Web / Pwn](/spark-ctf/week2/)
- [Week 3 — Web / Pwn](/spark-ctf/week3/)
- [Week 4 — Web](/spark-ctf/week4/)

> 题目来自公开 CTF 训练平台；文中 flag 已脱敏，截图保留原始记录。
"""
with open(os.path.join(PAGE_DIR, "index.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(page)

print("page:", os.path.join(PAGE_DIR, "index.md"))
print("images:", len(os.listdir(IMG_DIR)))

# 自动生成封面并做最终排版（标题、日期、description、cover、标题层级）
run_tool("make_covers.py")
run_tool("finalize_posts.py")
print("done")
