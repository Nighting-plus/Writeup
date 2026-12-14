# Writeup 预览最终验收清单

日期：2026-12-14  
预览：<http://127.0.0.1:4000/>  
主题：Hexo 8.1.2 + AnZhiYu 1.7.0

## 一、已修的不合理项

| 原问题 | 处理 | 验收 |
|---|---|---|
| 首页“荐”卡片和下方文章列表重复，且封面为空 | 生成 4 张本地 SVG 封面；用 HTML filter 从 DOM 删除 topGroup，不只是 CSS 隐藏 | 首页只剩 4 张文章卡片，4 个封面，4 段摘要 |
| 文章标题只有 Week1 / Week2，信息量太低 | 改为 `Week 1 · Web / Pwn / Reverse / Misc / Crypto` 等 | 首页和文章页标题已更新 |
| 日期是占位的每周一 20:00 | 改用原稿文件真实创建时间 | week1~4 分别为 10-04 / 10-10 / 10-23 / 11-03 |
| 首页摘要用自动截断，开头经常是标题或代码 | front matter 增加 description，首页 method=1 直接使用 | 首页 4 张卡片均有 curated 摘要 |
| 四篇标题层级不一致 | 统一为 H2=分类、H3=题目；删除重复 H1 | week1 H2=5/H3=24；week2~4 同级结构一致 |
| 分类/标签页是普通 Markdown，没走主题模板 | 改为 `type: categories` / `type: tags` | 分类页 1 项、标签页 2 项，主题模板生效 |
| Spark CTF 赛事页有重复大标题 | 删除正文 H1，设置 `top_img: false` | 页面只保留主题标题和正文目录 |
| 预览正文含真实 flag、靶机 IP、域名 | 导入时自动脱敏为 `flag{REDACTED}` / `0.0.0.0` / `example.com` | 渲染页无真实敏感项；`127.0.0.1` 仅为回环示例 |
| 首页顶部偏空，缺少个人识别 | 顶部改为 Nighting-plus / CTF Writeups · Web / Pwn / Reverse / 保持好奇，把思路留下来；关闭 peoplecanvas，使用文字区块 | 顶部文字正常渲染 |
| 头像仍是默认 SVG | 换成用户提供的 JPG，作者卡、加载页、OG 图均使用 `/img/avatar.jpg` | 头像文件 200，页面引用 4 处 |
| 重新导入会丢排版 | 导入脚本串联 `make_covers.py` + `finalize_posts.py` | 一条命令可复现最终状态 |
| 本地搜索怀疑 404 | 确认主题读取 `/search.json`，不是 `/search.xml` | search.json 4 条记录，路径正确 |

## 二、仍然保留 / 待你决定

1. **图片未脱敏**  
   按你的要求一张没动。week1 截图中曾出现真实 flag，公开前建议你自己再抽查。

2. **Week 1 过长**  
   24 道题、29 个标题，目录有 30 项。当前能读，但以后题量增加建议按 Web/Pwn/Reverse/Misc/Crypto 拆成 5 篇。

3. **分类和标签很少**  
   目前只有 1 个赛事分类、2 个标签。不是 bug，是内容规模决定的；等赛事变多再补 Web/Pwn/Reverse 等分类。

4. **赛事页有 2 个 H1**  
   一个是页面标题，一个是侧栏作者名。来自主题模板，视觉正常，属于语义层小瑕疵。

5. **旧特效文件仍在磁盘**  
   `starry.js`、`click-fx.js`、`three.min.js`、`custom.css`、`_config.butterfly.yml` 都保留作回滚，但当前页面不再加载。确认不要后可删。

6. **搜索摘要可能显示 HTML 实体**  
   例如 `&#x2F;`、`&quot;`。搜索功能正常，但 snippet 观感还能优化。

7. **仍是本地预览**  
   线上 Jekyll 站没动。确认效果后才改 url/root、加 GitHub Actions 部署 Pages。

## 三、验证证据

- `hexo generate`：exit 0，139 个文件
- 全站本地链接：117 个 URL 全部 200
- 首页：4 张文章卡片、4 个封面、4 段摘要、topGroup DOM=0
- 分类/标签：主题原生模板生效
- 搜索：`/search.json` 4 条记录
- 敏感内容：渲染页真实 flag/IP/域名 0；`127.0.0.1` 是回环示例
- 截图：桌面 `writeup-final-home.png`、`writeup-final-event.png`、`writeup-final-week1.png`
