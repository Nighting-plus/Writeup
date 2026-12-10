# Writeups

我的 CTF 训练赛解题记录合集，按赛事分目录保存。

| 赛事 | 时间 | 题目数 | 目录 |
|---|---|---|---|
| Spark CTF | 2026-10 | 29（Web 19 · Pwn 10） | [Spark CTF/](Spark%20CTF/) |

## 目录结构

```
.
├── Spark CTF/          ← 一个赛事一个目录
│   ├── week1.md … week4.md
│   ├── images/         ← 各题截图
│   └── README.md       ← 该赛事的题目索引
└── scripts/
    └── sanitize.py     ← 生成「可公开版」的脱敏脚本
```

## 说明与免责

- 所有题目均来自**公开的 CTF 训练平台**，使用的是官方提供的靶机；靶机在赛后已下线，文中 payload 只作思路记录。
- 本仓库仅为**个人学习记录**，不含任何针对未授权目标的测试。
- 正文里的 flag 已统一脱敏为 `flag{***REDACTED***}`（截图未处理，请自行判断是否需要打码）。
- 题目名称、题干与官方题图版权归出题方所有；若出题方认为某篇不宜公开，请联系我，我会立刻处理。

## 新增一篇的流程

```bash
python scripts/sanitize.py            # 从原稿目录重新生成脱敏版
git add -A && git commit -m "add: xxx" && git push
```
