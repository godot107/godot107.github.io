---
layout: post
title: "I built an agent that tailors my resume to every job, and it isn't allowed to lie"
date: 2026-12-10 09:00:00-0600
description: Resume-Loop is my agentic job-application pipeline. Claude Code tailors a one-page resume and cover letter to each posting, small Python tools score the fit and check every PDF, and nothing gets claimed that I can't defend in an interview.
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/resume-loop/loop.png
og_image: https://willieman.com/assets/img/og/i-built-an-agent-that-tailors-my-resume-without-lying.png
og_tag: Agentic engineering
---

*Every job-search guide says to tailor each application. Nobody says how tedious that is. I built Resume-Loop, a
workflow for Claude Code that tailors a one-page resume and cover letter to a specific posting in minutes. It
shows what the posting asks for that my resume doesn't say, and it adds only what is true. I use it for my own job
search, it has helped me get interviews, and it's now a skill anyone can install.*

<p style="text-align:center;margin:1.5rem 0">
  <a class="btn btn-primary" href="https://agensi.io/skills/tailor-resume-cover-letter-to-each-job-1-page-pdf" target="_blank" rel="noopener">Get the skill on Agensi ($10)</a>
</p>

## The problem

Most applications are first screened by software that ranks resumes by how well their wording overlaps the job
description. So the same experience, described in different words, can rank very differently. The obvious fix,
rewriting your resume for each job, takes an hour a posting. The obvious shortcut, having an AI rewrite it, has a
worse problem: a language model will happily give you the skills the posting wants, whether you have them or not.

I wanted the speed of the shortcut without the lying.

## The one design rule

**Every step is either a fixed rule or a judgment call, and the two never mix.**

{% include figure.liquid loading="lazy" path="assets/img/resume-loop/loop.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The loop: score the fit, tailor truthfully, build the PDFs, run the ship gate and a final
read, then I submit. The tool never does.</div>

| Step | Kind | What happens |
|---|---|---|
| Score the fit | rule | Word-overlap score between resume and posting, plus the posting's top terms my resume is missing |
| Tailor | judgment | Claude rewords existing bullets toward the posting's language, only where the claim is already true |
| Build | rule | Resume and letter rendered from YAML through a LaTeX template into one-page PDFs |
| Ship gate | rule | Contact details match, no broken characters, no leftover placeholders, exactly one page, nothing past the margins |
| Final read | judgment | Claude reads both PDFs for truthfulness, tone and story before I submit |

The rules are plain Python, so the same input always gives the same answer, and they need no API key. The
judgment belongs to Claude and to me. That split is what I mean by agentic engineering: the agent does the work
that needs judgment, and it gets its facts from tools that can't make things up.

## The architecture

{% include figure.liquid loading="lazy" path="assets/img/resume-loop/architecture.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Claude Code is the only part that makes decisions. The three Python tools it calls are rules:
no model, no API key, and the same answer for the same input every time.</div>

There are three layers:

- **Plain files you own.** The resume, a library of projects, and an answer bank for the questions every
  application asks are YAML files on your machine. Each job gets its own copy of the resume, so the base never
  changes.
- **The agent.** Claude Code reads the posting and the files, decides what to change, edits the YAML and runs the
  tools. It's the only part that uses judgment.
- **The rules.** `match.py` scores the fit, `tailor.py` renders the YAML through a LaTeX template into PDFs, and
  `lint.py` checks the result. Because they're deterministic, the agent can trust what they report instead of
  guessing.

## What the agent actually does

My resume lives in a YAML file, and each project I've built sits in a project library with tags for what it
shows. When a posting comes in, Claude Code:

1. **Scores the fit.** A small script turns the resume and posting into word-count vectors and reports the cosine
   similarity, plus the posting's most important terms that my resume never mentions. It knows that "ML" and
   "machine learning" are the same thing, so synonyms don't count as misses.

   {% include figure.liquid loading="lazy" path="assets/img/resume-loop/score-before.png" class="img-fluid rounded z-depth-1" %}
   <div class="caption">The first score for the example below: 38.9%, with dbt, orchestration and testing among
   the missing terms. All data in these screenshots is made up.</div>
2. **Works the gaps.** Claude reads each requirement next to my closest matching bullet and sorts them into
   covered, partial or missing. For each one that's partial, it suggests a truthful rewording. For each one
   that's missing, it says so.

   {% include figure.liquid loading="lazy" path="assets/img/resume-loop/digest.png" class="img-fluid rounded z-depth-1" %}
   <div class="caption">The digest pairs each requirement with the closest bullet, weakest first. A number this
   low just means the words differ; Claude decides whether the experience is really there.</div>
3. **Picks the projects.** From the library it swaps in the two or three projects that best fit the posting.
4. **Builds and checks.** It renders the PDFs and runs the ship gate. If something fails, it fixes it and runs
   the gate again.
5. **Stops.** I read both PDFs and I click submit.

## A worked example

This example uses a made-up person, "Alex Rivera", and a short made-up posting for a senior data engineer that asks
for Python, SQL, Spark, AWS, orchestration, data-quality testing, dbt and Kafka.

| | Before (base resume) | After (tailored) |
|---|---|---|
| Overlap score | 38.9% | 42.1% |
| Top-25 posting terms covered | 18 | 21 |

What changed, all of it already true of Alex:

- "6+ years building pipelines" became "6+ years **of data engineering experience**, building pipelines", the
  posting's own phrase.
- "Airflow" became "Airflow **(orchestration)**", and "automated tests" became "automated **testing**".
- The Kafka streaming project moved above an older batch project, because the posting mentions Kafka.

What did **not** change: the posting asks for **dbt**, and Alex has never used it, so it stays missing. Raising the
score by adding a tool you don't know is exactly what the loop is built to stop. It's also the one you'd get caught
on in the first interview.

{% include figure.liquid loading="lazy" path="assets/img/resume-loop/score-after.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The re-score after tailoring: 42.1%, 21 of 25 terms. dbt is still missing, on purpose.</div>

<div class="row mt-3">
  <div class="col-sm mt-3 mt-md-0">
    {% include figure.liquid loading="lazy" path="assets/img/resume-loop/before.png" class="img-fluid rounded z-depth-1" %}
  </div>
  <div class="col-sm mt-3 mt-md-0">
    {% include figure.liquid loading="lazy" path="assets/img/resume-loop/after.png" class="img-fluid rounded z-depth-1" %}
  </div>
  <div class="col-sm mt-3 mt-md-0">
    {% include figure.liquid loading="lazy" path="assets/img/resume-loop/cover.png" class="img-fluid rounded z-depth-1" %}
  </div>
</div>
<div class="caption">Base resume, tailored resume, and the matching cover letter.</div>

## The ship gate

The last step before anything goes out is a checklist that runs the same way every time:

{% include figure.liquid loading="lazy" path="assets/img/resume-loop/ship-gate.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The ship gate on the tailored example. Any error blocks sending.</div>

Two of these checks came from real mistakes. A stray `%` in LaTeX silently deletes the rest of a line, so the gate
looks for one. And a long list of tools once ran past the right edge of the page. The PDF looked fine at a glance,
but the typesetting log had recorded it, so now the gate reads that log. One more rule matters for honesty: every
dollar figure or percentage in the cover letter must also appear in the resume, so a number can't be invented in
the letter.

The gate catches made-up *numbers*. Made-up *claims* need judgment, so Claude does a final read of both PDFs and
checks that every claim traces back to my base resume or to something I actually told it.

## One thing that surprised me

One large employer's job portal kept rejecting my PDF with "The system does not allow files with active
contents." The file type was fine. The problem was the clickable links: the portal's upload filter rejects any PDF
that contains link annotations. Now the pipeline has a `--no-links` switch that prints the URLs as plain text, and I
keep the linked version for every other portal and for email.

## What a higher score can't do

The score measures word overlap, which helps a resume show up in keyword search. It can't get past hard filters
(work authorization, years of experience, a required degree), and a three-point gain on a short posting is modest.
In practice the bigger wins are speed (a tailored pair in minutes instead of an hour) and fewer mistakes (the gate
catches a mismatched phone number or a two-page letter before a recruiter does).

## Get the skill

If you're job hunting and use Claude Code, you can have the same pipeline. The skill on Agensi includes the
scoring, build and ship-gate tools, the resume and cover-letter templates, example files to start from, and the
instructions Claude follows to run the loop.

<p style="text-align:center;margin:1.5rem 0">
  <a class="btn btn-primary" href="https://agensi.io/skills/tailor-resume-cover-letter-to-each-job-1-page-pdf" target="_blank" rel="noopener">Get the skill on Agensi ($10)</a>
</p>

Your resume, answers and job list stay on your machine as plain files. There's no server and no API key of its own;
the AI is your own Claude Code session. Set it up once, and each new posting takes minutes.

And yes, the resume I'm sending out this week was tailored with it.
