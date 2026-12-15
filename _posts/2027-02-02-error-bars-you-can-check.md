---
layout: post
title: "Error bars you can check"
date: 2027-02-02 09:00:00-0600
description: "fitcheck: a small tool that fits your data, builds candidate 95% intervals, and runs a thousand simulations to check whether the error bars keep their promise."
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/fitcheck/workflow.png
og_image: https://willieman.com/assets/img/og/error-bars-you-can-check.png
---

*Code, reports and an executed walkthrough notebook: [github.com/godot107/fitcheck](https://github.com/godot107/fitcheck).*

Every chart with error bars makes a quiet promise. A "95% confidence interval" says: if we repeated this
whole exercise many times, the bars would catch the true value 95% of the time. Most software computes the
bars and moves on. Nobody checks the promise.

In a companion project ([stats-lab](https://github.com/godot107/stats-lab)) I measured how often the standard
formulas keep it. It's often, but not for small skewed samples, rare events or data that come in streaks.
There the textbook interval can quietly deliver 60-80% instead of 95%. So I built a small tool, **fitcheck**,
that checks the promise for whatever data you give it.

{% include figure.liquid loading="eager" path="assets/img/fitcheck/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">What fitcheck does with a column of data: fit it, check for streaks, build candidate intervals, then simulate data like yours to see which interval keeps its promise.</div>

<details><summary>Text version of the diagram</summary>

Your data → fit + goodness of fit → check dependence → candidate intervals → 1,000 simulations → recommendation

</details>

## How it works

Give it a column of numbers and it does five things.

1. **Fit.** It tries several distribution shapes (bell curve, heavy-tailed, skewed waiting-time shapes,
   count shapes) and fits each one by *maximum likelihood*: it chooses the settings under which your data
   would have been most probable. A score called AIC ranks them, with a penalty for extra settings.
2. **Check the fit.** The best of a bad bunch can still be bad. A goodness-of-fit test asks whether the
   winner could plausibly have produced your data, and a QQ plot shows where it goes wrong. One detail
   matters: the textbook version of this test almost never complains once the shape has been fitted to the
   same data. In my check it flagged a correct shape 0.3% of the time when it should be 5%. fitcheck simulates
   the test's behaviour instead.
3. **Check for streaks.** If the rows are in time order, it tests whether neighbouring values move together.
   If they do, each new value carries less new information than it appears to, and every interval that
   assumes independence will be too narrow.
4. **Self-check.** This is the core idea. Using the fitted shape, and the streakiness if there is any,
   fitcheck invents hundreds of datasets that look like yours but where it *knows* the true average. It
   applies every candidate interval to each one and counts the hits. If several shapes fit about equally well,
   it does this for each, and grades every interval by its worst result.
5. **Recommend.** It picks the narrowest interval that kept its promise, or says plainly that none did.

## What it found on real data

**Is the Texas grid operator's demand forecast biased?** ERCOT publishes a day-ahead forecast of
electricity demand, and the EIA-930 dataset records it next to actual demand every hour. Over 2024 the
forecast ran **0.45% high** on average. Is that real or noise?

The standard interval says +0.23% to +0.67%. But fitcheck noticed that forecast errors come in streaks:
a hot spell that the forecast misjudges lasts several days. Those 365 days carry about as much
information as 144 independent ones, at most. Simulating data with the same streakiness, the standard
interval caught the truth only **79%** of the time. An interval that allows for the streaks caught it 94.6% of
the time, and it reads **+0.12% to +0.77%**. The over-forecast is real but small, and the honest error bars
are about 50% wider than the naive ones.

**How often does the forecast badly miss?** On average, 1.7 hours a day the forecast was off by more than
5%. But the misses come in bursts: most days have none, a few have many. The usual model for counts
(Poisson) assumes misses are rare and independent. Its "exact" interval caught the true rate **23%** of
the time. A more flexible count model fits far better, but the misses also have *long memory*: bad stretches
last weeks. Even the intervals built for streaky data topped out at 89%. So fitcheck's answer is that **no
interval keeps its promise here**. The closest says 0.7 to 2.7 hours a day, with a warning attached. One
year of such persistent data simply can't pin the average down more tightly.

My first version got this wrong. It simulated streaks as simple one-day-to-the-next correlation, which made
the misses look less persistent than they are, and it happily recommended a much narrower interval that
it claimed was safe. Simulating the data's full correlation pattern exposed the mistake. That's the case for
checking error bars, applied to the checker itself.

**How long between big earthquakes?** Between 2005 and 2024 there were 920 earthquakes of magnitude 6.5
or more, an average of 7.9 days apart. Aftershocks make short gaps more common than random timing would,
and they also make neighbouring gaps correlated. The standard intervals cover 87%. A streak-aware one
covers 93.6%: **7.2 to 8.7 days**.

## Simulated cases where the answer is known

- **Small, skewed sample** (100 values, very lopsided): the t interval caught the true average 85% of
  the time and the bootstrap 89%. An interval built from the fitted shape, a *profile-likelihood* interval,
  caught it 95%.
- **Rare event** (1 conversion in 50 visitors): the textbook formula caught the true rate about 63% of the
  time. Wilson got 91%. The profile-likelihood interval got 98% while being 20% narrower than the
  conservative "exact" interval.

## Limits

fitcheck measures one thing: the noise from having a sample rather than everything. It assumes one of
the candidate shapes is about right, and that the data's own correlation pattern (over about a tenth of
the series) describes its streakiness. Long trends and cycles are not modelled. It can't tell you the data were collected badly or that you asked the
wrong question. Those still need a person.

## What I'd tell a colleague

1. Don't trust a 95% interval you haven't checked. Simulating data like yours is cheap.
2. Small skewed samples, rare events and streaky data are where the textbook intervals fail, often by 10-60 points.
3. If values are in time order, test for streaks before reporting any error bars.
4. When a shape fits well, use it: profile-likelihood intervals are both honest and often narrower.
