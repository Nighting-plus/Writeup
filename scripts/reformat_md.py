#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""reformat_md.py —— 只做「排版」修正，不动内容。

修的：
  1. 同一行里的围栏代码 ```bash xxx```  -> 展开成三行标准代码块
  2. ``1.先看源代码`` -> ``1. 先看源代码``（markdown 有序列表必须有空格）
  3. 列表 / 标题 / 代码块前后补空行
  4. 多个连续空行压成一个
"""
import os
import re
import sys

STANDALONE_FENCE = re.compile(r"^[ \t]*```[ \t]*([A-Za-z0-9_+\-]*)[ \t]*$")
INLINE_FENCE = re.compile(r"^[ \t]*```(.+?)```[ \t]*$")
STEP = re.compile(r"^([ \t]*)(\d{1,2})[.、．](?![ \t])(\S.*)$")
BULLET_DASH = re.compile(r"^([ \t]*)-(?![ \t\-])(\S.*)$")
HEADING = re.compile(r"^#{1,6} \S")
STEP_LINE = re.compile(r"^[ \t]*\d{1,2}\. \S")
BULLET_LINE = re.compile(r"^[ \t]*[-+*] \S")

LANGS = {
    "bash", "sh", "shell", "zsh", "console", "powershell", "ps1", "cmd", "bat",
    "python", "py", "c", "cpp", "c++", "cs", "java", "js", "javascript", "ts",
    "json", "yaml", "yml", "toml", "ini", "xml", "html", "css", "sql", "php",
    "ruby", "go", "rust", "diff", "patch", "text", "plaintext", "http", "nginx",
}


def is_list(s):
    return bool(STEP_LINE.match(s) or BULLET_LINE.match(s))


def expand_inline_fences(lines):
    out, n = [], 0
    for ln in lines:
        m = INLINE_FENCE.match(ln)
        if not m:
            out.append(ln)
            continue
        inner = m.group(1).strip()
        if not inner:
            out.append(ln)
            continue
        lang = ""
        parts = inner.split(None, 1)
        if len(parts) == 2 and parts[0].lower() in LANGS:
            lang, code = parts[0].lower(), parts[1].strip()
        else:
            code = inner
        out.extend(["```" + lang, code, "```"])
        n += 1
    return out, n


def fix_lists_and_headings(lines):
    out, n = [], 0
    in_fence = False
    for ln in lines:
        if STANDALONE_FENCE.match(ln):
            in_fence = not in_fence
            out.append(ln)
            continue
        if in_fence:
            out.append(ln)
            continue
        m = STEP.match(ln)
        if m:
            indent, num, rest = m.groups()
            new = "%s%s. %s" % (indent, num, rest)
            if new != ln:
                n += 1
            out.append(new)
            continue
        m = BULLET_DASH.match(ln)
        if m:
            indent, rest = m.groups()
            new = "%s- %s" % (indent, rest)
            if new != ln:
                n += 1
            out.append(new)
            continue
        out.append(ln)
    return out, n


def add_blank_lines(lines):
    out, n = [], 0
    in_fence = False
    for ln in lines:
        fence = bool(STANDALONE_FENCE.match(ln))
        if fence:
            if not in_fence and out and out[-1].strip() != "":
                out.append("")
                n += 1
            out.append(ln)
            in_fence = not in_fence
            continue
        if in_fence:
            out.append(ln)
            continue

        prev = out[-1] if out else ""
        prev_s = prev.strip()
        need = False

        if is_list(ln):
            if prev_s and not is_list(prev):
                need = True
        else:
            if HEADING.match(ln) and prev_s:
                need = True
            if prev_s and is_list(prev) and not is_list(ln):
                need = True

        if need:
            out.append("")
            n += 1
        out.append(ln)
    return out, n


def squeeze_blank(lines):
    out, run = [], 0
    for ln in lines:
        if ln.strip() == "":
            run += 1
            if run > 1:
                continue
        else:
            run = 0
        out.append(ln)
    return out


def process(path):
    text = open(path, "r", encoding="utf-8").read()
    lines = text.split("\n")

    lines, c_fence = expand_inline_fences(lines)
    lines, c_list = fix_lists_and_headings(lines)
    lines, c_blank = add_blank_lines(lines)
    lines = squeeze_blank(lines)
    new_text = "\n".join(lines)

    if new_text != text:
        open(path, "w", encoding="utf-8", newline="\n").write(new_text)
        print("  %-14s 代码块展开 %d | 列表空格 %d | 补空行 %d" % (os.path.basename(path), c_fence, c_list, c_blank))
    else:
        print("  %-14s 无需改动" % os.path.basename(path))


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else r"E:\CTF\writeup\Spark CTF"
    print("处理目录:", target)
    for name in sorted(os.listdir(target)):
        if name.lower().endswith(".md"):
            process(os.path.join(target, name))
