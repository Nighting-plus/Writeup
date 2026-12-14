"use strict";

const parse5 = require("parse5");

function hasClass(node, className) {
  const attrs = node.attrs || [];
  return attrs.some(
    attr =>
      attr.name === "class" &&
      String(attr.value || "")
        .split(/\s+/)
        .includes(className)
  );
}

function removeTopGroup(node) {
  if (!node) return null;
  if (node.tagName === "div" && hasClass(node, "topGroup")) {
    return null;
  }
  if (node.childNodes) {
    node.childNodes = node.childNodes.map(removeTopGroup).filter(Boolean);
  }
  return node;
}

hexo.extend.filter.register("after_render:html", data => {
  if (typeof data !== "string" || !data.includes("topGroup")) return data;
  const fragment = parse5.parseFragment(data);
  removeTopGroup(fragment);
  return parse5.serialize(fragment);
});
