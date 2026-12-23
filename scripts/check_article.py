#!/usr/bin/env python3
"""日语文章的机械检查。只给线索，不打分。用法: check_article.py 文章.md --type case|knowledge|opinion|press [--avoid 词1,词2]"""
import argparse, re

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("--type", choices=["case", "knowledge", "opinion", "press"], default="case")
ap.add_argument("--avoid", default="", help="不想出现的词，用逗号分开")
a = ap.parse_args()

t = open(a.file, encoding="utf-8").read()
title = ""
m = re.match(r"---\n(.*?)\n---\n", t, re.S)
if m:
    x = re.search(r"^title:\s*(.+)$", m.group(1), re.M)
    title = x.group(1).strip().strip("\"'") if x else ""
    t = t[m.end():]
m = re.search(r"^# (.+)$", t, re.M)
if m:
    title = m.group(1).strip()
    t = t.replace(m.group(0), "", 1)

lines = [l.strip() for l in t.split("\n")]
SKIP = re.compile(r"^(#|[-*・>|]|\d+[.．]|【(画像|図)|!\[|\[.*\]\(.*\)$|キャプション|タグ|\*\*.*\*\*$|https?://)")
paras = [l for l in lines if l and not SKIP.match(l)]
h2 = [l[3:] for l in lines if l.startswith("## ")]
text = "\n".join(l for l in lines if l)
NUM = re.compile(r"[0-9０-９]")
out = []

n = len(title)
hi = 65 if a.type == "press" else 60
if not title: out.append("标题：没找到（用「# 标题」或 front matter 的 title）")
elif n > hi: out.append(f"标题：{n} 字，超过 {hi} 字")
if title and a.type in ("case", "press") and not NUM.search(title):
    out.append("标题：没有数字。用当事人的话当标题可以不管，否则补上前后数字")

head = "".join(paras)[:300]
if a.type in ("case", "press") and not NUM.search(head):
    out.append("开头：前 300 字没有数字")
if re.search(r"近年|昨今|注目を集めて|と言われて久しい", head):
    out.append("开头：用了谁都知道的套话（近年、昨今…）")

for p in paras:
    if len(p) > 200: out.append(f"段落太长 {len(p)} 字：{p[:28]}…")
run = 0
for l in lines:
    if not l: continue
    short = not SKIP.match(l) and len(re.findall(r"[。！？]", l)) <= 1 and len(l) < 45
    run = run + 1 if short else 0
    if run == 3: out.append(f"连着 3 段都是一句话：…{l[:28]}")
KATA = re.compile(r"[A-Za-z]{3,}")
for p in paras:
    if KATA.search(p): continue  # 有具体名字
    if len(p) >= 50 and not NUM.search(p) and "「" not in p and "【要素材" not in p:
        out.append(f"没有数字也没有原话，确认有别的硬东西：{p[:32]}…")

if a.type != "knowledge":
    for h in h2:
        if re.fullmatch(r"(はじめに|背景|概要|課題|効果|結果|実施内容|取り組み|まとめ|おわりに|最後に)", h.strip()):
            out.append(f"小标题是栏目名：「{h}」")
if "架空" in text:
    for p in paras:
        if re.search(r"以前|かつて|これまで|従来", p) and len(re.findall(r"[0-9０-９]+(?:時間|分|割|人|名|件|％|%)", p)) >= 2 or re.search(r"[0-9０-９]+(?:時間|分|割|％|%)[^。]{0,20}(?:減|短縮|削減)", p):
            out.append(f"虚构公司写了像效果的数字，读者会当真：{p[:32]}…")
da, desu = len(re.findall(r"(?:だ|である|(?<!ま)(?<!で)した|する|(?<!はい)ない|った)。", text)), len(re.findall(r"(です|ます|ました|ません)。", text))
if min(da, desu) >= 4: out.append(f"文体可能混用：である系 {da} 句，です・ます系 {desu} 句（引语不算）")
for w in filter(None, a.avoid.split(",")):
    if w in title + text: out.append(f"不想用的词：{w}")

L = [len(p) for p in paras]
print(f"标题 {n} 字 / 正文 {sum(L)} 字 / 段落 {len(L)} 个，平均 {sum(L)//max(1,len(L))} 字 / 小标题 {len(h2)} 个")
print("小标题连读：" + " → ".join(h2))
print(f"\n线索 {len(out)} 条" + ("" if out else "：没有"))
for o in out: print("- " + o)
