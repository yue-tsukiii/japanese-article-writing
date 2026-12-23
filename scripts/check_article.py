#!/usr/bin/env python3
"""日语文章的机械检查。只给线索，不打分。需要 Python 3.9 以上，文章用 UTF-8。
用法: check_article.py 文章.md --type case|knowledge|opinion|press|story [--avoid 词1,词2]"""
import argparse
import re
import sys

ap = argparse.ArgumentParser(description="日语文章的机械检查")
ap.add_argument("file")
ap.add_argument("--type", choices=["case", "knowledge", "opinion", "press", "story"], default="case")
ap.add_argument("--avoid", default="", help="不想出现的词，用逗号分开")
a = ap.parse_args()

try:
    with open(a.file, encoding="utf-8-sig") as f:
        t = f.read()
except (OSError, UnicodeError) as e:
    sys.exit(f"读不了 {a.file}：{e}")

# 标题：front matter 里单行的 title，或第一个「# 」
title = ""
m = re.match(r"---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", t, re.S)
if m:
    x = re.search(r"^title:[ \t]*(.*)$", m.group(1), re.M)
    title = x.group(1).strip().strip("\"'") if x else ""
    t = t[m.end():]
t = re.sub(r"^[ \t]*(`{3,}|~{3,})[^\n]*\n.*?(?:^[ \t]*\1[`~]*[ \t]*$|\Z)", "", t, flags=re.S | re.M)  # 代码块不算正文
t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
m = re.search(r"^# (.+)$", t, re.M)
if m:
    title = m.group(1).strip()
    t = t[:m.start()] + t[m.end():]

SKIP = re.compile(r"^(#{1,6}\s|[-*+]\s+|・|(?:[-*_]\s*){3,}$|>|\d+[.．)]\s+|【(?:画像|図)|!\[|\[[^\]]*\]\([^)]*\)$|キャプション|タグ[：:]|\*\*[^*]+\*\*$|https?://)")
TABLE_RULE = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$")

# 空行分段；段落里的换行接起来。表格、列表、小标题不算正文
paras, h2 = [], []
for block in re.split(r"\n\s*\n", t):
    lines = [l.strip() for l in block.split("\n") if l.strip()]
    table = any(TABLE_RULE.match(l) for l in lines)
    buf = ""
    for l in lines:
        h = re.match(r"##\s+(.+)$", l)
        if h:
            h2.append(re.sub(r"\s+#+$", "", h.group(1)).strip())
        if SKIP.match(l) or l.startswith("|") or (table and "|" in l):
            if buf:
                paras.append(buf)
            buf = ""
        else:
            buf += l
    if buf:
        paras.append(buf)

# 数字：阿拉伯数字，或汉字数字加单位（三件、二十人）。「一人ひとり」「一日中」「十分な」这类不算
NUM = re.compile(r"[0-9０-９]|(?!一人ひとり|一人一人|一日中|一人前|一人暮らし|万人|(?<![一二三四五六七八九])十分)[一二三四五六七八九十百千万]+(?:件|人|名|社|日|時間|分|割|円|年|か月|カ月|週間|倍|回|台|枚|点)")
body = "".join(paras)
out = []

n = len(title)
hi = 65 if a.type == "press" else 60
if not title:
    out.append("标题：没找到（用「# 标题」或 front matter 里单行的 title）")
elif n > hi:
    out.append(f"标题：{n} 字，超过 {hi} 字")
if title and a.type in ("case", "press", "story") and not NUM.search(title):
    out.append("标题：没有数字。用当事人的话当标题可以不管，否则补上前后数字")

if not paras:
    out.append("正文：没有找到段落")
elif a.type in ("case", "press", "story") and not NUM.search(body[:300]):
    out.append("开头：前 300 字没有数字。用具体场面开头的话可以不管")
if re.search(r"近年|昨今|注目を集めて|と言われて久しい", body[:300]):
    out.append("开头：用了谁都知道的套话（近年、昨今…）")

run = 0
for p in paras:
    if len(p) > 200:
        out.append(f"段落太长 {len(p)} 字：{p[:28]}…")
    run = run + 1 if len(p) < 45 and len(re.findall(r"[。！？]", p)) <= 1 else 0
    if run == 3:
        out.append(f"连着 3 段都是一句话：…{p[:28]}")
    if len(p) >= 50 and not NUM.search(p) and "「" not in p and "【要素材" not in p:
        out.append(f"没有数字也没有原话，自己看有没有具体的东西：{p[:32]}…")

if a.type != "knowledge":
    for h in h2:
        if re.fullmatch(r"はじめに|背景|概要|課題|効果|結果|実施内容|取り組み|まとめ|おわりに|最後に", h):
            out.append(f"小标题是栏目名：「{h}」")

# 只在写明是虚构例子时查；「架空請求」这类词不算
FICTION = re.compile(r"架空の(?:会社|企業|店|事務所|工場|病院|人物|例|事例|設定|話|ケース|シナリオ|[^。、\n]{0,12}(?:会社|社|店|事務所))|(?:会社|人物|例|事例|設定|話|内容)[^。\n]{0,8}架空|架空の例")
QTY = r"[0-9０-９一二三四五六七八九十百]+(?:[.．][0-9０-９]+)?(?:時間|分|日|週間|か月|割|人|名|件|％|%)"
EFFECT = re.compile(
    rf"{QTY}(?:かかって|だった|あった)?[^。、]{{0,8}}から、?[^。、]{{0,12}}{QTY}[^。]{{0,6}}(?:に|へ|まで)"
    rf"|{QTY}[^。]{{0,20}}(?:減|短縮|削減)|(?:減|短縮|削減)[^。]{{0,12}}{QTY}")
told = "\n".join(l for l in t.split("\n") if not re.search(r"キャプション|画面|画像|動画|図[はの]", l))  # 图和视频的说明不算
if FICTION.search(title + "\n" + told):
    for p in paras:
        before = re.search(r"以前|かつて|これまで|従来", p) and len(re.findall(QTY, p)) >= 2
        if before or EFFECT.search(p):
            out.append(f"虚构的例子里有像效果的数字，读者会当真：{p[:32]}…")

plain = re.sub(r"「[^」]*」|『[^』]*』", "", "\n".join(paras))  # 引语不算文体
desu = len(re.findall(r"(?:です|ます|ました|ません|でした|でしょう|ください)。", plain))
da = len(re.findall(r"(?:だ|である|(?<!ま)(?<!で)した|する|ない|った|いる)。", plain))
if min(da, desu) >= 4:
    out.append(f"文体可能混用：である系 {da} 句，です・ます系 {desu} 句")

for w in filter(None, (w.strip() for w in a.avoid.split(","))):
    if w in title + t:
        out.append(f"不想用的词：{w}")

print(f"标题 {n} 字 / 正文 {len(body)} 字 / 段落 {len(paras)} 个，平均 {len(body) // max(1, len(paras))} 字 / 小标题 {len(h2)} 个")
print("小标题连读：" + (" → ".join(h2) or "（没有）"))
print(f"\n线索 {len(out)} 条" + ("" if out else "：没有"))
for o in out:
    print("- " + o)
