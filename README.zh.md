# japanese-article-writing

[English](README.md) · 中文 · [日本語](README.ja.md)

**写有内容的日语商业文章。** 给 AI 用的 skill，用来写 note、公司 blog、客户案例和新闻稿。

文章空，多半是素材不够，改句子没用。所以这个 skill 先查素材。缺数字、缺经过，它会列出该问的问题，不会自己编。

## 安装

```bash
# 这是 Claude Code 的目录，别的 AI 换成它自己放 skill 的目录
git clone https://github.com/yue-tsukiii/japanese-article-writing.git ~/.claude/skills/japanese-article-writing
```

然后直接说：

- 「写一篇日语 note，讲我们怎么把盘点时间缩短的」
- 「这篇日语稿子读着很空，问题在哪」
- 「帮我改标题和小标题」

## 怎么做

1. **素材**：谁、之前、做法、出错、之后、限度
2. **类型**：一篇只做一种。案例、知识文、观点文、新闻稿，各有自己的顺序
3. **标题和小标题**：只读小标题，也能懂全文
4. **正文**：开头 300 字给数字或具体场面，再说结果，一段一件事，每段有一样具体的东西
5. **检查**：小脚本找出过长的标题和段落，以及没有数字和原话、可能太空的段落

## 常用商务日语

[references/phrases.md](references/phrases.md) 按场景列了常用词汇：销售、会计、审批、人事、会议、项目、合同、数字、新闻稿、邮件等，还有部门、职位和 SaaS。[references/industries.md](references/industries.md) 是 24 个行业的词。

## 检查脚本

只需要 Python 3.9 以上，文章用 UTF-8。输出是中文。

```bash
python3 "$HOME/.claude/skills/japanese-article-writing/scripts/check_article.py" \
  文章.md --type case --avoid "—,24時間"
```

它只给线索，不打分。

## 加自己的规则

写在 `references/house.md`：名字怎么写、哪些词不用、谁来核事实。有这个文件 skill 就会读，git 不会上传它。

## 写法从哪来

2026 年 12 月读的 note 热门文章、PR TIMES 新闻稿和官方写作指南、日经报道，还有日本 SaaS 公司的 blog 和客户案例。样本不多，当成常见做法看，不是证明过的规律。链接在 [references/sources.md](references/sources.md)。

## 许可

说明和脚本用 MIT。引用的文章标题归原作者所有，不在许可范围内。
