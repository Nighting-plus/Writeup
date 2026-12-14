# Writeup Hexo 本地预览

这是 `E:\CTF\writeup-preview` 的本地预览工程，**没有改动线上 Jekyll 站**。

## 启动

```powershell
cd E:\CTF\writeup-preview
npm install
npx hexo clean
npx hexo generate
npx hexo server --port 4000 --ip 127.0.0.1
```

打开 <http://127.0.0.1:4000/>。

## 当前主题

**AnZhiYu 1.7.0**（安知鱼），对齐参考站 <https://ghsc223311.github.io/> 的浅色玻璃卡片风。

- 浅色 / 深色模式切换
- 首页双栏文章卡片
- 右侧作者卡、标签云、归档、网站资讯
- PJAX 无刷新切页 + instant.page 预加载
- 图片灯箱、原生懒加载、代码复制、目录、阅读模式
- 本地搜索
- 主题自带细腻动效

## 结构

```
source/
├── _posts/spark-ctf/week1.md … week4.md   ← 从原稿导入
├── spark-ctf/index.md                    ← 赛事目录页
├── spark-ctf/images/                     ← 83 张截图
├── img/avatar.jpg / favicon.svg               ← 用户头像与站点图标
├── img/cover/week1.svg … week4.svg         ← 首页/文章封面
├── css/anzhiyu-final.css                   ← 当前注入的收尾样式
├── css/custom.css                        ← 旧 Butterfly 样式，当前未注入
└── js/starry.js / click-fx.js            ← 旧特效，当前未注入
_config.anzhiyu.yml                       ← 当前主题配置
_config.butterfly.yml                     ← Butterfly 配置备份，当前未使用
scripts/helpers/wordcount.js              ← AnZhiYu 所需字数 helper
scripts/filters/remove_top_group.js       ← 删除首页重复“荐”卡片 DOM
tools/import_spark_ctf.py                 ← 一键导入 + 脱敏 + 封面 + 排版
tools/make_covers.py                      ← 生成 4 张 SVG 封面
tools/finalize_posts.py                   ← 统一标题/日期/摘要/层级
FINAL-REVIEW.md                           ← 最终验收与不合理项清单
```

## 重新导入原稿

```powershell
python tools\import_spark_ctf.py
npx hexo clean
npx hexo generate
```

导入脚本会复制图片、把图片路径改成 `/spark-ctf/images/...`，脱敏正文（flag/IP/靶机域名），生成封面，并统一标题、真实日期、摘要和标题层级。图片按用户要求不做脱敏。

最终验收与不合理项见 [FINAL-REVIEW.md](FINAL-REVIEW.md)。

## 上线前还要做

1. 用户确认本地效果；
2. 把 `_config.yml` 的 `url` 改成 `https://nighting-plus.github.io/Writeup`，`root` 改成 `/Writeup/`；
3. 添加 GitHub Actions 构建并部署 Pages；
4. 保留当前 Jekyll 站作为回滚。
