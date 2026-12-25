# japanese-article-writing

English · [中文](README.zh.md) · [日本語](README.ja.md)

**Write Japanese business articles that have something to say.** A skill for AI, covering note articles, company blogs, customer stories and press releases.

A thin article usually has too little material, and polishing the sentences won't fix that. So this skill checks the material first. If the numbers or the story are missing, it gives you a list of questions to ask instead of making things up.

## Install

```bash
# This is Claude Code's folder. For another AI, use its own skills folder.
git clone https://github.com/yue-tsukiii/japanese-article-writing.git ~/.claude/skills/japanese-article-writing
```

Then ask your AI:

- "Write a Japanese note article about how we cut our stocktaking time"
- "This Japanese draft feels empty. What's wrong with it?"
- "Give me better titles and headings for this article"

The skill's own instructions are in Chinese. You can talk to your AI in any language.

## How it works

1. **Material**: who, before, what was done, what went wrong, after, limits
2. **Type**: one per article. Customer story, search article, opinion piece or press release, each with its own order of sections
3. **Title and headings**: read the headings alone and you should get the whole story
4. **Text**: a number or a concrete scene, then the result, in the first 300 characters, one point per paragraph, something concrete in every paragraph
5. **Check**: a small script flags long titles, long paragraphs and paragraphs with no number or quote, which may be too vague

## Business vocabulary

[references/phrases.md](references/phrases.md) lists common business Japanese by situation: sales, accounting, approvals, HR, meetings, projects, contracts, results, press releases and email, plus departments, job titles and SaaS. [references/industries.md](references/industries.md) covers 24 industries.

## The check script

Needs Python 3.9 or later and nothing else. Articles must be UTF-8. The output is in Chinese.

```bash
python3 "$HOME/.claude/skills/japanese-article-writing/scripts/check_article.py" \
  article.md --type case --avoid "—,24時間"
```

It gives hints, not a score.

## Your own rules

Put them in `references/house.md`: names, words to avoid, who checks the facts. The skill reads that file if it exists, and git ignores it.

## Where it comes from

Patterns from popular note articles, PR TIMES releases and its official writing guides, Nikkei reports, and the blogs and customer stories of Japanese SaaS companies, read in December 2026. The sample is small, so treat them as common practice, not proven rules. Links are in [references/sources.md](references/sources.md).

## License

MIT, for the instructions and the script. Quoted article titles belong to their authors and are not covered.
