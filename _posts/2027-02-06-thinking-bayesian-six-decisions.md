---
layout: post
title: "Let the Posterior Decide: Six Business Questions, Answered Bayesian-Style (Including Where It Failed)"
date: 2027-02-06 09:00:00-0600
description: "Pricing, A/B tests, job hunting, trading, marketing budgets and the Texas wind grid: six decisions made with a whole distribution instead of a single number, in NumPyro."
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/thinking-bayesian/pricing-shrinkage.png
og_image: https://willieman.com/assets/img/og/thinking-bayesian-six-decisions.png
---

*Pricing, A/B tests, job hunting, trading, marketing budgets and the Texas wind grid: what changes
when you decide with a whole distribution instead of a single number.*

---

Most analytics work ends with a number. Elasticity is −2.3. The new page converts 0.9 points
better. Expected wind tomorrow is 310 GWh. Then someone makes a decision as if that number were
true.

Bayesian statistics replaces the number with a **distribution over everything the number could
be**, given the data and what we knew beforehand. That only pays off if the distribution
changes the decision. So I built six small case studies, each starting from a decision rather
than a model, and followed the same four steps every time:

1. **State the decision.** Set a price, ship a variant, place the next ten job applications,
   fund a strategy, move a budget, schedule wind energy.
2. **Simulate data where I know the right answer**, and check the method recovers it. If it
   can't find a truth I planted, I have no business trusting it on real data.
3. **Fit the posterior, check that the sampler converged, and choose the action with the highest
   expected value over the posterior.** Not the action that's best for the single most likely
   parameter value.
4. **Run it on real data where I can, and say plainly what it can't do.**

Everything is in Python with [NumPyro](https://num.pyro.ai), and every result below comes from an
executed notebook in the [repo](https://github.com/godot107/thinking-bayesian). Several of the
most useful results are failures, so I've kept them in.

---

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The pattern behind all six cases: state the decision first, combine what we knew with the data, and decide on the whole distribution.</div>

<details><summary>Text version of the diagram</summary>

Decision → prior + data → NumPyro model (pooling) → whole distribution → decide on expected value and risk

</details>

## 1. Pricing: borrow strength, but don't expect a prior to fix bad data

**The question.** A retailer has 52 products. Some have two years of sales at several prices; some
have four months at one price. How price-sensitive is each one, and what should it cost?

**The Bayesian idea: partial pooling.** A product with four months of data can't pin down its own
elasticity. So the model assumes products in the same category are *similar but not identical*.
Each product's estimate is pulled toward its category's average, and pulled harder the less data
it has. Richard McElreath's *Statistical Rethinking* calls this "models with memory".

**Check on simulated data.** I simulated 40 products where I set each true elasticity myself:

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/pricing-shrinkage.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Partial pooling vs no pooling against the true elasticities</div>

| Model | Error (RMSE) | Error on sparse products | True value inside the 90% interval |
|---|---|---|---|
| One elasticity for every product | 0.65 | 0.68 | 10% of products |
| Each product on its own | 0.64 | 0.74 | 95% |
| **Partial pooling** | **0.28** | **0.23** | 98% |

Pooling cuts the error by more than half, and the gain is biggest exactly where the data are
thinnest. Notice the first row as well. A single shared elasticity gives very narrow intervals
that contain the truth only 10% of the time. **Narrow intervals mean nothing if the model is
wrong.**

**The failure that matters.** Real sellers raise prices when demand is already strong, so price
and demand surprises move together. When I simulated that, every model became biased by about
+0.85: products looked much less price-sensitive than they were. Partial pooling didn't help, and
the intervals covered the truth only 2.5% of the time. **A prior is not an instrument.** The
fixes for that problem are causal methods (fixed effects, instrumental variables), which I used in
a [companion retail-pricing project](https://github.com/godot107/kaggle). Bayes adds honest
uncertainty *on top of* a sound causal design; it doesn't replace one.

**On real data.** On the public retail panel, the single pooled elasticity is −2.60, very close to
the −2.69 my fixed-effects model found. Per product, though, the intervals are about 4 units wide.
Fitted product by product, some estimates even come out *positive*, meaning demand rises with
price, which is noise. Partial pooling pulls those back.

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/pricing-real.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Per-product elasticities on the real retail panel</div>

The useful output isn't a price list. It's **where to run price tests**: the products whose
probability of being price-sensitive is closest to a coin flip.

---

## 2. A/B testing: "not significant" vs "93% likely better"

**The question.** 5,000 visitors per arm. A converts at 10.0%, B at 10.9%. Ship B?

| Readout | Says |
|---|---|
| Classic two-proportion test | p = 0.14, "not significant" |
| Probability B is better | **0.93** |
| Expected loss if we ship B | 0.02 percentage points |
| Expected loss if we keep A | 0.92 percentage points |

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/ab-posterior.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Posterior conversion rates and the lift</div>

Same data. The Bayesian readout answers the questions a product manager actually asks: how likely
is B better, and what does being wrong cost? Three different priors gave the same answer, because
with 5,000 visitors per arm the data dominate.

**The trap I wanted to test: peeking.** You'll often read that Bayesian tests "let you peek". I
simulated 500 experiments where A and B are *identical*, looked once a day for four weeks, and
stopped the first time the rule fired:

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/ab-peeking.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Share of experiments that shipped B under daily peeking</div>

- "Stop when P(B > A) > 95%" shipped an identical B in **26%** of experiments, five times the
  nominal 5%.
- "Stop when the expected loss falls below 0.1 points" shipped B in 58%. That's by design: if the
  arms are equal, shipping either costs nothing. This rule limits *how much you lose*, not *how
  often you declare a winner*.

The update is coherent whenever you look, but the stopping rule still needs to be chosen and
written down before the test starts.

---

## 3. Job hunting: which channels actually get responses?

**The question.** Applications go out through different channels and role families. One group is
3 responses from 12; another is 16 from 80; three groups are 0 for 5–8. Where should the next ten
applications go?

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/rates-shrinkage.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Raw response rates vs shrunk estimates</div>

A raw rate of 0% from five applications is mostly noise. The hierarchical model says "probably
around 10%, could be 20%". Against the simulated true rates, its estimates have **71% less squared
error** than the raw rates.

For the decision I used **Thompson sampling**: draw one plausible set of rates from the posterior,
send the application to whichever group is best in that draw, and repeat. The best-supported group
got 4 of the 10 applications, and three uncertain groups got 2 each. It keeps exploring groups that
*might* be good instead of over-trusting a lucky 1-for-2. (My real application data stays on my
machine; the published numbers are simulated.)

---

## 4. Trading: is that Sharpe ratio real, or the winner's curse?

**The question.** Twenty strategies paper-traded for 120 days. The best one shows an annualised
Sharpe ratio of 2.06. Fund it?

In the simulation, **none of the 20 has any edge.**

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/edge-winners-curse.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">In-sample Sharpe vs posterior Sharpe for 20 zero-edge strategies</div>

- Fitted on its own record, the posterior agrees with the hype: P(edge > 0) = 0.98.
- Fitted as one of a family of strategies (partial pooling), the winner shrinks to a Sharpe of
  0.24 with P(edge > 0) = 0.69. Not fundable.

That's the winner's curse: pick the best of twenty noisy records and you have mostly selected for
luck. Pooling builds the "best of twenty" correction in.

**The honest cost.** I then gave two strategies a real edge (true Sharpe 0.91). The same model
shrank the real winner to 0.23 as well. A normal hierarchy assumes edges are *similar*; real
edges are rare. The next step is a *horseshoe* prior, which shrinks noise hard but lets genuine
standouts through.

---

## 5. Marketing mix: a posterior that is 98% sure and wrong

**The question.** Three years of weekly spend on TV, search and social, plus weekly sales. What
does each channel return, and should the budget be re-split?

A marketing mix model gives each channel a *carry-over* (an ad keeps working for a few weeks) and
*diminishing returns* (the 100th thousand dollars buys less than the first). It also needs trend
and seasonality. That's a lot of parameters from 156 weeks, and the priors are what make it
estimable at all. Real marketing mix data is proprietary, so I simulated it with one realistic
detail: **TV spend is planned around the peak season.**

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/mmm-roi.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">ROI posteriors with and without seasonality controls</div>

| Model | TV return (true 2.2) | Budget advice |
|---|---|---|
| With seasonality | 1.6 | Small shift, P(better than today) = 0.56: **the data can't tell** |
| Without seasonality | **8.0** | Move 74% more budget into TV, **P(better) = 0.98** |

*(Returns are sales per \\$1k of spend, × 1,000.)*

Without the seasonality term, TV takes credit for the season's sales and the model is 98% sure you
should pour money into it. **A posterior is only as good as the model's story of why spend
varies.** In practice, teams anchor these models with geo lift experiments entered as priors.
That's next on my list.

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/mmm-response.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Channel response curves with uncertainty</div>

---

## 6. Energy: how much of tomorrow's Texas wind should we count on?

**The question.** Every day the Texas grid, and everyone trading in it, has to decide how much of
tomorrow's wind energy to schedule. If too little wind arrives, the gap is covered at scarcity
prices; if too much arrives, it's curtailed or sold cheap. Say a shortfall costs **four times** a
surplus.

This is a classic result from operations research (the *newsvendor problem*): with those costs,
the cheapest schedule is the **20th percentile** of the forecast, not the median. A single-number
forecast can't give you a 20th percentile. A posterior predictive distribution can.

**Real data.** ERCOT daily wind energy from the U.S. EIA's public hourly grid data, January 2024
to October 2026. The model uses month levels pooled toward an annual mean, a capacity-growth
trend, and a day-to-day carry-over term. It was trained on 895 days and tested on the next 120
(15 June to 12 October 2026), which it never saw.

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/wind-forecast.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Held-out forecast for ERCOT wind</div>

| Forecast | Forecast quality (CRPS, GWh, lower is better) | Cost when scheduling the median | Cost when scheduling the 20th percentile |
|---|---|---|---|
| **Bayesian model** | **55.7** | 151 | 139 |
| Tomorrow = today | 57.9 | 174 | **126** |
| This month's history | 77.0 | 184 | 188 |

{% include figure.liquid loading="eager" path="assets/img/thinking-bayesian/wind-cost-quantile.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Cost vs which quantile gets scheduled</div>

Three honest findings:

- **The decision rule beats the model.** Scheduling a low quantile instead of the median cuts
  cost for both day-ahead forecasts: 27% for "tomorrow = today", 8% for the Bayesian model.
- **The Bayesian model has the best overall forecast but doesn't win the decision.** Plain
  "tomorrow = today" wins on cost in this summer-to-autumn window. A forecast that only knows
  yesterday is weak; real grid operators use weather forecasts, and adding them is my next step.
- **The cost curve doubles as a calibration check.** The cheapest quantile is around the 30th
  percentile rather than the theoretical 20th, which says the forecast distributions are a bit too
  wide or too low in this window.

---

## What I'd tell a stakeholder

1. **Ask for the decision first.** Every case here turned on a cost asymmetry (margin, loss,
   scarcity pricing) that a single number hides.
2. **Pooling is the workhorse.** Pricing, response rates, trading edge: whenever there are many
   small groups, sharing strength across them beat analysing each one alone.
3. **Confidence is not correctness.** The single-elasticity pricing model, the marketing model
   without seasonality and the zero-edge strategy fitted alone all produced confident posteriors
   that were wrong. Checking against a simulated truth is how I caught it.
4. **Bayes doesn't replace causal design.** Endogenous prices and season-planned ad spend fool a
   posterior exactly as they fool a regression.
5. **Write the stopping rule down in advance.** Bayesian updating doesn't make peeking free.

## Method notes

- NumPyro's NUTS sampler, 4 chains × 1,000 draws. A result is only read after it passes a
  convergence gate: R-hat ≤ 1.01, effective sample size ≥ 400, no divergences. Runs that fail are
  reported as failing; two of the simulated pricing fits miss the sample-size bar.
- Each hierarchy is written in the "non-centred" form, which avoids sampler problems in
  multilevel models.
- References: McElreath, *Statistical Rethinking* (2nd ed.); Martin, Kumar & Lao, *Bayesian
  Modeling and Computation in Python*.
- Code, notebooks and figures: [github.com/godot107/thinking-bayesian](https://github.com/godot107/thinking-bayesian).
