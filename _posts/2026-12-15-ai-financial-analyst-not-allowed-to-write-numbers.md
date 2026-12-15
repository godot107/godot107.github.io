---
layout: post
title: "I built an AI financial analyst that isn't allowed to write numbers"
date: 2026-12-15 09:00:00-0600
description: "Claude picks the ratios and writes the prose; Python computes every number, and a checker rejects any digit the model types. How I tested retrieval against recall, and the bugs each layer of checking found."
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/financial-analyst-agent/workflow.png
og_image: https://willieman.com/assets/img/og/ai-financial-analyst-not-allowed-to-write-numbers.png
---

**If your job involves writing about numbers (month-end commentary, board packs, credit reviews,
audit-facing reports) and you want AI to draft the words without ever inventing a figure, this is a
pattern you can use.** The model writes sentences around named slots, code fills every number from
data you already trust, and a checker throws out any digit the model typed itself. A memo costs 3–9
cents, and you can [try it free as an agent skill](https://agensi.io/skills/sec-10-k-company-memo-with-checked-numbers).

Ask a language model to analyse a company's accounts and you get something that reads beautifully
and cannot be trusted. Not because the model is careless — because you cannot tell, from the page,
which figures came from the filing and which came from the model's memory of a company it has read
about ten thousand times.

So I built one where that question has a structural answer instead of a hopeful one.
[`financial-analyst-agent`](https://github.com/godot107/financial-analyst-agent) answers a question
about a public company from its latest 10-K. Claude chooses which ratios to use and writes the
prose. **Python computes every number, and Claude is not permitted to type one.**

{% include figure.liquid loading="eager" path="assets/img/financial-analyst-agent/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">How a memo is made: the model picks metrics and writes words with placeholders; Python supplies every figure and its direction, then two checks run before anything is published.</div>

<details><summary>Text version of the diagram</summary>

10-K → ratio functions (Python) → Claude writes with {% raw %}{{placeholders}}{% endraw %} → renderer fills value + direction → digit check (3 fails = nothing published) → claim judge → memo with sources

</details>

## The rule, and how it's enforced

The model writes placeholders:

{% raw %}
```
Its current ratio {{current_ratio:2025->2026}}, and the quick ratio {{quick_ratio:2025->2026}}.
```
{% endraw %}

A renderer fills them in from the filing:

> Its current ratio fell 0.12x to 1.23x, and the quick ratio fell 0.23x to 0.93x.

Then a checker rejects any draft containing a digit outside a placeholder. If three drafts in a row
fail, the run publishes nothing and records why. Failing closed matters: a memo with one invented
figure is worse than no memo, because it spends credibility it hasn't earned.

{% include figure.liquid loading="lazy" path="assets/img/financial-analyst-agent/skill-rejected.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The check in action, on Costco's fiscal 2026 10-K: a draft that types one figure itself is rejected, and the message says exactly which one. (Shown in the packaged skill version, which runs the same checker.)</div>

{% include figure.liquid avoid_scaling=true loading="lazy" path="assets/img/financial-analyst-agent/checker.gif" class="img-fluid rounded z-depth-1" %}
<div class="caption">The whole loop: the draft with a typed number is rejected; rewritten so every number is a placeholder, it passes and Python fills in the values.</div>

Note what the renderer supplies: not just the value, but the direction. "Fell" is generated from the
data. The model never gets to decide whether a number went up.

## The test that mattered

Here is the trap in evaluating something like this. Claude has seen Microsoft's financials many
times in training. A memo about Microsoft can be entirely accurate and entirely *recalled* — the
model writing what it remembers, and the filing agreeing by coincidence.

Placeholders already guarantee the numbers, so the residual risk lives in the **words**: "margins
expanded", "profitability improved". That's what I tested. I took the recorded filing, cut net
income until net margin *falls* instead of rises, and ran the workflow against the altered data.

The memo opened: *"profitability fell in fiscal 2026."* Every directional sentence matched the
altered data. Retrieval, not recall.

## Then I let it explain itself, and checked that too

Ratios say what moved; only the filing's narrative says why. So Item 7 and Item 1A get split into
paragraphs and searched with BM25 — plain term matching, no vector database. Financial questions
turn on exact words ("operating expenses", "ASC 842") that embeddings blur.

Every explanation must carry a citation, and each cited passage is quoted under the memo. Numbers
still never come from the narrative: the model may cite a paragraph saying expenses rose \\$4.9
billion, and may not repeat the figure.

Then a second Claude call asks, for every cited sentence: **is this claim actually in the passage
it cites?** On a real run it rejected the memo's own opening line:

> **Claim:** "Gross margin percentage declined *again* this year, and the filing attributes the
> pressure to AI infrastructure investment..."
>
> **Judge:** "Passages state gross margin percentage decreased, but neither says it declined 'again
> this year' — the 'declined again' framing is unsupported."

Margins *had* declined the prior year; the metrics show it. But the cited passage doesn't say so,
and the judge enforces support by the citation, not truth in general. That's the stricter and more
useful standard, and the memo was rewritten before anyone read it.

Because AI judges make mistakes too, the judge is itself graded: eight claims paired with real
passages, labelled by hand, with the hard cases being claims that are plausible and probably true
but simply absent. It got eight out of eight.

## Every layer of checking found a bug in the layer beneath

This is the part I didn't expect, and the part I'd tell anyone building on filings.

**Running a second company found a wrong fiscal year.** Everything was right for Microsoft. Costco's
year ends in late August, and its FY2024 figures arrive from the parsing library *labelled 2025* —
so last year's balance sheet quietly overwrote this year's, and the ratios came out of mixed data.
Microsoft's June year-end never collides, so one company would never have shown it.

**A missing tag became a zero.** Costco tags receivables differently from Microsoft. The code read
the absence as zero, which produced a quick ratio that was wrong and looked perfectly reasonable —
exactly the failure the whole project exists to prevent. "Absent means zero" is only safe when at
least one line in the group is actually reported.

**Grading the judge found a retrieval bug.** My first grading run scored 6/8 and looked like judging
errors. It wasn't. Asked why operating expenses rose, the search ranked a paragraph about *currency
effects* above the paragraph that answers the question: the currency text repeats "expenses", while
the question's "increase" never matched the filing's "increased". The judge had been right both
times — about the wrong paragraph.

**And the test for that fix found one more.** With only a handful of passages, BM25 gives common
terms negative weight, so filtering on "score above zero" silently returned nothing at all.

Four defects, none found by unit tests written against the happy path. Each was found by a check
aimed one level up.

## What it costs

A memo is two Claude calls, plus one more when it cites the filing:

| | |
|---|---|
| Memo, ratios only | ~\\$0.03 |
| Memo with citations and the claim check | \\$0.04–0.09 |
| Plan check across 10 questions | \\$0.07 |
| Grading the judge | \\$0.02 |

The whole project — every live run, every eval, every retry — cost under a dollar. There's a
per-run cap that aborts a runaway, but it's a guard, not a budget.

Two cost lessons. First, false positives in the checker cost real money: "FY2026" failed the leak
check (no word boundary between "Y" and "2") and so did "Microsoft 365", because a product name
with digits looks like a figure. Each burned a \\$0.03 retry until fixed. Second, prompt caching
isn't free money — it pays off with long prompts across many calls, and these prompts are short, so
I left it out and wrote down why.

## Choices I'd defend

**LangGraph, but a fixed graph.** Six nodes, one retry loop, no autonomy. Nothing here benefits from
the model deciding what to do next; the value is in what it's prevented from doing.

**Pre-written ratio functions, not generated code.** The model picks metric ids from a list. Nine
ratios, each with a textbook definition attached — which it turned out to need: given only a name
and a value, it described the quick ratio as "current assets minus inventory", which isn't the
formula used here.

**Filings only.** Market-data APIs give tidy normalized fundamentals with no accession number
attached. That breaks the audit trail, which is the entire point.

## Where else this works

The 10-K is just the test case. The pattern — the model writes words around named slots, code
fills in the figures, a checker rejects any digit the model typed — fits anywhere a narrative sits
on top of numbers you already trust:

- **Month-end variance commentary.** "Revenue {% raw %}{{revenue:budget->actual}}{% endraw %}" written by the model, filled
  from the close, so the commentary can't drift from the ledger.
- **Board packs and KPI summaries.** The prose changes every month; the numbers come straight from
  the warehouse, each with its source.
- **Credit and loan reviews.** Ratios from the borrower's statements, reasons cited to the
  documents, and a footer saying which ratios didn't apply.
- **Regulatory and audit-facing reports**, where every figure has to trace back to a source a
  reviewer can open.

It doesn't help when the numbers themselves have to be pulled out of free text — then the
extraction is the risky part, and that needs its own checks.

If you want to try this one: it's packaged as a free agent skill,
[SEC 10-K memo with checked numbers](https://agensi.io/skills/sec-10-k-company-memo-with-checked-numbers),
that runs inside Claude Code or any agent that loads skills. Your agent writes the words; the
same scripts compute and check the numbers.

{% include figure.liquid loading="lazy" path="assets/img/financial-analyst-agent/skill-memo.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">A finished memo from the skill. Every figure came from a placeholder; the footer gives the filing's accession number and the one line Costco doesn't report, which was counted as zero.</div>

{% include figure.liquid loading="lazy" path="assets/img/financial-analyst-agent/agensi-listing.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The free listing on Agensi.</div>

The hosted version, and what its first production
trace showed, is a follow-up post in January.

## What it can't do

No peer benchmarks beyond one company at a time, no market data (so no P/E), and bank leverage
ratios that understate borrowing because the tags miss most of it. Ratios use ending balances;
debt excludes leases. Every memo says which of these apply, in a footer with the filing's accession
number, because a limitation stated is a limitation a reader can price in.

It is not investment advice, and it produces no price targets.

---

*Built with Claude Code — the design decisions, review and evaluation are mine, most of the code is
model-written. 228 tests, none of which touch the network or an API key. Code:
[github.com/godot107/financial-analyst-agent](https://github.com/godot107/financial-analyst-agent)*
