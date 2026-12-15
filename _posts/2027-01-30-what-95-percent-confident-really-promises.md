---
layout: post
title: "What \"95% confident\" really promises, and how often it keeps that promise"
date: 2027-01-30 09:00:00-0600
description: "Confidence intervals, distributions and maximum likelihood, tested by simulation where the right answer is known: how often does a 95% interval really catch the truth?"
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/stats-lab/workflow.png
og_image: https://willieman.com/assets/img/og/what-95-percent-confident-really-promises.png
---

*Code, figures and the full walkthrough notebook: [github.com/godot107/stats-lab](https://github.com/godot107/stats-lab).*

Almost every chart in a business report has error bars. Almost every model has parameters fitted by
maximum likelihood. Both rest on a short list of statistical ideas that most of us learned once, as
formulas, and then trusted. I wanted to know how far to trust them, so I tested each one where the
right answer is known.

The method is simple. A computer can invent data from a known truth, say a population whose average
really is 100. We apply a method, say "compute a 95% confidence interval", to thousands of invented
studies and count how often the method catches the truth. If it promises 95% and delivers 64%, we know
it without any argument about assumptions.

{% include figure.liquid loading="eager" path="assets/img/stats-lab/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The test: pick a truth, invent thousands of studies from it, apply the method, and count how often it catches the truth.</div>

<details><summary>Text version of the diagram</summary>

Known truth → thousands of simulated studies → apply method → count catches → promise vs delivery → real earthquake capstone

</details>

## 1. A density is not a probability

For counted things (customers per hour), a distribution gives each count a probability: a bar chart
whose bars add to 1. For measured things (minutes waited), it gives a *density*, a curve where only
the **area** under a stretch of the curve is a probability.

That's why a density can be greater than 1. A value equally likely to fall anywhere between 0 and
half a unit has height 2, and its area is still 1. It's also why the chance of any one exact value is
zero. Only ranges have probability.

## 2. What a 95% confidence interval promises

I simulated 100 studies, each measuring 30 values from a population whose true average is 100, and
gave each study its own 95% interval. Exactly 95 of the 100 contained the truth. That is the promise:
**95% describes the method, over many repetitions.**

It is not a promise about any single interval, and the common shortcuts get it wrong in ways we can measure:

- *"95% of the data are inside the interval."* Only 29% are. The interval is about the average, not about individuals.
- *"If someone repeats the study, their average will land inside my interval 95% of the time."* It's 84%,
  because both studies are noisy.
- *"The two intervals overlap, so there's no real difference."* Almost half (46%) of the differences
  that a proper test called significant had overlapping intervals.
- *"There's a 95% chance the truth is in this interval."* Among intervals that happened to come out
  narrow, only 89% caught the truth; among the widest, 98.5%. The 95% is an average.

## 3. Some intervals don't keep the promise

**Percentages of rare events.** The formula in most textbooks, the *Wald* interval, caught a 2% rate only
**64%** of the time with 50 trials. If no events show up at all, it reports an interval of zero width,
i.e. total certainty that the rate is zero. The *Wilson* interval, a one-line change, gets 92%.
Averaged over every rate from 0.5% to 50% with 20 trials, Wald delivers 85%, Wilson 95%.

**Small samples with an unknown spread.** Using 1.96 (the "z" number) with five values gives 88%. The t
distribution exists to fix exactly this, and it restores 95%.

**Very skewed data**, like incomes or claim sizes. Even with 300 values, the standard interval and two
versions of the popular bootstrap caught the true mean only 88-91% of the time. The bootstrap is not a
cure for small or awkward samples. What worked was using knowledge of the data's shape: an interval
built on the log scale reached 94%.

**Comparing two groups with different noise levels.** The classic pooled formula covered 70% when the
smaller group was noisier. Welch's version covered 95%. Most software already defaults to Welch, for this reason.

## 4. Maximum likelihood: the general recipe for fitting

The *likelihood* of a parameter value is how probable the data you saw would be if that value were
true. Maximum likelihood picks the most favourable value. A general-purpose optimizer finds it for
any model, and reproduced every textbook formula I tried. For a straight line with bell-curve errors,
it gives exactly the least-squares line.

It isn't free of quirks. With five observations, the maximum-likelihood variance averages 80% of the
truth, which is why textbooks divide by n − 1. The rate of a waiting-time distribution comes out 25% too
high. Both biases fade as the sample grows.

For error bars on a fitted value there are three common routes. I scored them the same way, and also
counted *which side* they miss on, since a good 95% interval should miss about 2.5% too high and 2.5% too low:

- The **curvature (Wald)** interval assumes the likelihood is a symmetric hill. When it is lopsided,
  every miss lands on one side.
- The **profile likelihood** interval follows the hill's real shape. It came within a point of the exact answer.
- The **bootstrap** did worst with small samples: 79% with five values.

## 5. The real world: 20 years of earthquakes

The US Geological Survey publishes every earthquake. I took all 37,146 of magnitude 5 or more from
2005 to 2024.

**How much rarer is each magnitude?** The Gutenberg-Richter law says each step up in magnitude is about
10 times rarer. Maximum likelihood gives b ≈ 1.0 (exactly 10×) with a 95% interval of about ±0.02.

Now the uncomfortable part. Change the cut-off from 5.0 to 5.5, or keep only the modern magnitude
scale, and b moves anywhere from **0.86 to 1.13**. That's ten times the width of the confidence interval.
**A confidence interval measures only the noise of sampling.** It says nothing about whether you chose the
right data or the right model, and those choices often matter more.

**Forecasting the big ones.** Carrying b through the formula gives about 28 quakes of magnitude 8+ per 20
years. 22 happened, which is well within chance (a 15% probability of 22 or fewer).

**Do quakes arrive at random?** If they did, the gaps between them would follow the exponential
distribution. In fact 21% of gaps between magnitude-6.5+ quakes were under a day, against 12% expected for
random arrivals: aftershocks cluster. Monthly counts were 3.2 times more variable than a random-arrival
(Poisson) model allows. Using the better-fitting model makes the interval on the monthly rate 55% wider.
The simpler model wasn't just wrong; it was **falsely precise**.

**Is it all aftershocks?** A standard recipe (Gardner and Knopoff's windows) removes every smaller quake that
follows a bigger one closely in time and space. Half the catalog goes. What's left is much closer to random
arrivals, but not all the way: the textbook recipe doesn't remove all the clustering in a worldwide catalog.

## 6. Error bars on a ratio: how good is the vaccine?

Vaccine efficacy compares two risks: 1 − (risk if vaccinated ÷ risk if not). The common shortcut for a ratio's
error bars, the *delta method*, uses a straight-line approximation. With a highly effective vaccine the vaccinated
group has only a handful of cases, and the approximation breaks in a telling way. Computed exactly, the shortcut
covered 92% instead of 95%. Its misses were lopsided: 7.3% of the time the whole interval claimed *more* efficacy
than the truth, and only 0.5% of the time less. The same formula on the log scale fixes it. On the real
Pfizer/BioNTech trial counts (8 vs 162 cases), the log-scale interval reproduces the published 90-97.6%.

## 7. Bayesian intervals: a different promise

A Bayesian *credible* interval makes the promise most people wrongly read into a confidence interval: "given what
we knew before and this data, there's a 95% probability the value is in here". It depends on the prior. With a
vague prior it behaves like a good confidence interval (95.1% coverage). With a confident prior centred on 5%, it's
excellent when the truth is near 5%, and catches a true 20% rate only 56% of the time. Averaged over the rates that
prior expects, it keeps its promise and is the narrowest interval of all. Which verdict is right depends on whether
you trust the prior.

## What I'd tell a colleague

1. "95%" is the long-run hit rate of the method. Check that it's true for your situation.
2. For percentages, use Wilson, not the textbook formula, especially for rare events.
3. The bootstrap is not magic with small or skewed samples.
4. Maximum likelihood is the right default for fitting; profile-likelihood intervals respect its shape.
5. Error bars cover sampling noise only. Model and data choices can move the answer far more.
6. For ratios like efficacy, build the interval on the log scale.
7. A Bayesian interval is as good as its prior, no better.
