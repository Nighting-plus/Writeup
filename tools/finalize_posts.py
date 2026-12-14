#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""finalize_posts.py —— 收尾整理：统一四篇的标题层级、给首页补摘要、去掉正文里的重复大标题。

只做三件事，不动任何正文内容：
  1. week1 的层级是「Week 1 / 分类 / 题目」三层，week2~4 是「分类 / 题目」两层。
     统一成：H2 = 分类，H3 = 题目，正文开头不再有 H1（页面标题由主题渲染）。
  2. 每篇 front matter 补 description（首页卡片摘要用），取该篇题目名拼接。
  3. 把每篇正文里靠前的「## 目录」段落删掉（导航栏和侧栏已经有了）。
"""
import os
import re
import sys

POSTS = sys.argv[1] if len(sys.argv) > 1 else r"E:\CTF\writeup-preview\source\_posts\spark-ctf"

DESC = {
    "week1.md": "Web 5 题 · Pwn 5 题 · Reverse 4 题 · Misc 6 题 · Crypto 4 题，含环境入门与格式化字符串。",
    "week2.md": "Web 4 题（FLAG 怪盗团·二、大爷模拟器、vibe coding 2、ez_upload）· Pwn 2 题。",
    "week3.md": "Web 5 题（qingshu 的博客、Rhine Lab 等）· Pwn 4 题（Shellcode;Gate 等）。",
    "week4.md": "Web 5 题：Moc OS、nostalgia、FLAG 怪盗团·四、空城计、管理员-pro。",
}

TITLE = {
    "week1.md": "Week 1 · Web / Pwn / Reverse / Misc / Crypto",
    "week2.md": "Week 2 · Web / Pwn",
    "week3.md": "Week 3 · Web / Pwn",
    "week4.md": "Week 4 · Web",
}

# 使用原稿文件的真实创建时间，不再用占位的每周一 20:00。
DATE = {
    "week1.md": "2026-10-04 11:49:36",
    "week2.md": "2026-10-10 20:37:17",
    "week3.md": "2026-10-23 13:07:38",
    "week4.md": "2026-11-03 23:32:59",
}

# 首页「荐」卡片的封面。首页 topGroup 直接用 item.cover，缺了就是空图。
COVER = {
    "week1.md": "/img/cover/week1.svg",
    "week2.md": "/img/cover/week2.svg",
    "week3.md": "/img/cover/week3.svg",
    "week4.md": "/img/cover/week4.svg",
}

FENCE = re.compile(r"^```")


def split_front_matter(text):
    """返回 (front_matter 正文, 正文)。front matter 正文不含首尾的 ---。"""
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    fm = parts[1].strip("\n")
    body = parts[2].lstrip("\n")
    return fm, body


def shift_headings(body, levels):
    """把标题整体上移 levels 级（# -> ## 之类），不动代码块里的内容。"""
    out = []
    in_fence = False
    for line in body.split("\n"):
        if FENCE.match(line.strip()):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence:
            m = re.match(r"^(#{1,6})(\s+.*)$", line)
            if m:
                hashes = m.group(1)
                new_level = min(6, len(hashes) + levels)
                out.append("#" * new_level + m.group(2))
                continue
        out.append(line)
    return "\n".join(out)


def drop_leading_h1(body, title):
    """只有当开头 H1 就是「页面标题」本身时才删（week1 的 # Week 1）。
    week2~4 的 H1 是分类名（Web / Pwn），必须保留并降级，不能删。"""
    lines = body.split("\n")
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        m = re.match(r"^#\s+(.*)$", line)
        if m:
            heading = m.group(1).strip().lower().replace(" ", "")
            want = str(title).strip().lower().replace(" ", "")
            if heading == want or re.fullmatch(r"week\d+", heading):
                del lines[i]
                while i < len(lines) and not lines[i].strip():
                    del lines[i]
        break
    return "\n".join(lines)


def drop_toc_section(body):
    """删掉正文里的「## 目录」段落，直到下一个同级或更高级标题。"""
    lines = body.split("\n")
    out, skipping, in_fence = [], False, False
    for line in lines:
        stripped = line.strip()
        if FENCE.match(stripped):
            in_fence = not in_fence
            if skipping:
                continue
            out.append(line)
            continue
        if in_fence:
            if not skipping:
                out.append(line)
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            title = m.group(2).strip()
            if title in ("目录", "TOC", "Contents"):
                skipping = True
                continue
            if skipping and len(m.group(1)) <= 2:
                skipping = False
        if not skipping:
            out.append(line)
    return "\n".join(out)


def build_front_matter(fm, description, cover, title=None, date=None):
    """在 front matter 末尾补 description / cover，并校正 title / date。"""
    fm = fm.rstrip("\n")
    values = (("title", title), ("date", date), ("description", description), ("cover", cover))
    for key, value in values:
        if not value:
            continue
        if re.search(r"^%s:" % key, fm, re.M):
            fm = re.sub(r"^%s:.*$" % key, '%s: "%s"' % (key, value), fm, flags=re.M)
        else:
            fm += '\n%s: "%s"' % (key, value)
    return fm + "\n"


def process(path):
    name = os.path.basename(path)
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    fm, body = split_front_matter(text)
    if fm is None:
        print("  %-12s 跳过：无 front matter" % name)
        return

    original = body
    # 先删掉与页面标题重复的 H1（只有 week1 的 # Week 1 属于这种情况）
    title_m = re.search(r"^title:\s*(.+)$", fm, re.M)
    title = title_m.group(1).strip().strip('"').strip("'") if title_m else name[:-3]
    body = drop_leading_h1(body, title)
    top_levels = [len(m.group(1)) for m in (re.match(r"^(#{1,6})\s+", l) for l in body.split("\n")) if m]
    min_level = min(top_levels) if top_levels else 2
    # 目标：分类 = H2，题目 = H3
    shift = 2 - min_level
    if shift != 0:
        body = shift_headings(body, shift)

    body = drop_toc_section(body)
    body = re.sub(r"\n{3,}", "\n\n", body).strip("\n") + "\n"

    description = DESC.get(name, "")
    cover = COVER.get(name, "")
    new_title = TITLE.get(name, title)
    new_date = DATE.get(name)
    new_fm = build_front_matter(fm, description, cover, new_title, new_date)

    new_text = "---\n" + new_fm + "---\n\n" + body
    changed = new_text != text
    if changed:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(new_text)

    print("  %-12s 层级平移 %+d | %s" % (name, shift, "已改写" if changed else "无变化"))


if __name__ == "__main__":
    print("处理目录:", POSTS)
    for fn in sorted(os.listdir(POSTS)):
        if fn.endswith(".md"):
            process(os.path.join(POSTS, fn))
