"use strict";

// 本地预览 root=/；生产 root=/Writeup/。
// Markdown 里写死的根路径不会被 Hexo url_for 自动加前缀，这里在渲染后统一补。
hexo.extend.filter.register("after_render:html", data => {
  if (typeof data !== "string") return data;
  const root = String(hexo.config.root || "/");
  if (root === "/") return data;
  const prefix = root.replace(/\/$/, "");
  const rootName = prefix.replace(/^\//, "");

  return data.replace(/(href|src)="\/([^"]*)"/g, (match, attr, rest) => {
    // 协议相对链接 //cdn... 不动
    if (rest.startsWith("/")) return match;
    // 主题模板已经用 url_for 加过 root 的不动
    if (rest === rootName || rest.startsWith(rootName + "/")) return match;
    return attr + '="' + prefix + '/' + rest + '"';
  });
});
