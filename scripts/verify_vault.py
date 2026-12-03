#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Obsidian vault 体检脚本。

用法：
    python verify_vault.py "E:/Obsidian/神经网络/神经网络"

检查五项：
  1. 0 字节笔记（图谱里的黑色空白节点来源）
  2. 重名文件（[[链接]] 会随机命中其中一个）
  3. 失效 [[wiki 链接]]
  4. 失效的相对 md 链接（[文字](x.md)）—— 常由文件改名后未回修导致
  5. 孤立笔记（无入链且无出链）

注意：代码块 / 行内代码里的 [[...]] 不是链接，必须排除，否则误报一堆
（例如 Python 的 d2l.tensor([[1.0, -1.0]])、文档里的 `[[...]]` 示例）。
本脚本用"剥离代码块后再匹配"的方式避免该误报。
"""
import os
import re
import sys

SKIP_DIRS = {".obsidian", ".stversions", ".trash", "d2l_代码库", "node_modules", ".git"}

# 先剥掉围栏代码块与行内代码，再找链接
FENCE = re.compile(r"```.*?```", re.S)
INLINE = re.compile(r"`[^`\n]*`")
WIKI = re.compile(r"\[\[([^\]\|#]+)(?:[#\|][^\]]*)?\]\]")
MDLINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)\)")


def strip_code(text: str) -> str:
    return INLINE.sub("", FENCE.sub("", text))


def main(root: str) -> int:
    root = os.path.abspath(root)
    notes = {}       # basename(no ext) -> [paths]
    assets = {}      # 附件完整文件名 -> [paths]，供 [[x.pdf]] 判定
    all_md = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.startswith("~syncthing~"):
                continue
            p = os.path.join(dp, fn)
            assets.setdefault(fn, []).append(p)
            if not fn.endswith(".md"):
                continue
            all_md.append(p)
            notes.setdefault(fn[:-3], []).append(p)

    print(f"vault: {root}")
    print(f"笔记总数: {len(all_md)}")

    # 1. 0 字节
    zero = [p for p in all_md if os.path.getsize(p) == 0]
    print(f"\n[1] 0 字节笔记: {len(zero)}")
    for p in zero:
        print("    ", os.path.relpath(p, root))

    # 2. 重名
    dup = {k: v for k, v in notes.items() if len(v) > 1}
    print(f"\n[2] 重名文件: {len(dup)}")
    for k, v in dup.items():
        print(f"     {k}: " + ", ".join(os.path.relpath(x, root) for x in v))

    # 3/4. 链接
    bad_wiki, bad_md, out = [], [], {}
    for p in all_md:
        raw = open(p, encoding="utf-8", errors="ignore").read()
        text = strip_code(raw)
        outs = set()
        for m in WIKI.finditer(text):
            name = m.group(1).strip()
            if name.endswith(".md"):
                name = name[:-3]
            name = name.split("/")[-1]
            if name in notes:
                outs.add(name)
            elif name in assets:                  # [[x.pdf]] 等附件，合法
                pass
            elif not name.startswith("."):        # [[...]] 这类占位不算
                bad_wiki.append((p, name))
        for m in MDLINK.finditer(text):
            tgt = m.group(2)
            if tgt.startswith(("http", "mailto:", "#")):
                continue
            tgt = tgt.split("#")[0]
            if not tgt.endswith(".md"):
                continue
            from urllib.parse import unquote
            tgt = unquote(tgt)
            if os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), tgt))):
                continue
            base = os.path.basename(tgt)[:-3]
            hint = notes.get(base)
            bad_md.append((p, tgt, hint[0] if hint else None))
        out[p] = outs

    print(f"\n[3] 失效 [[wiki 链接]]: {len(bad_wiki)}")
    for p, n in bad_wiki:
        print(f"     {os.path.relpath(p, root)}  ->  [[{n}]]")

    print(f"\n[4] 失效相对 md 链接: {len(bad_md)}")
    for p, t, hint in bad_md:
        tip = f"  (库内有同名文件: {os.path.relpath(hint, root)})" if hint else "  (全库无此文件)"
        print(f"     {os.path.relpath(p, root)}  ->  {t}{tip}")

    # 5. 孤立
    inb = {k: 0 for k in notes}
    for p, outs in out.items():
        for n in outs:
            inb[n] += 1
    iso = [notes[k][0] for k, c in inb.items()
           if c == 0 and not out.get(notes[k][0])]
    print(f"\n[5] 孤立笔记(无入链无出链): {len(iso)}")
    for p in iso:
        print("    ", os.path.relpath(p, root))

    total = len(zero) + len(dup) + len(bad_wiki) + len(bad_md) + len(iso)
    print(f"\n=== 待处理问题合计: {total} ===")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
