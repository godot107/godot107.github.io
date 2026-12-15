---
layout: post
title: "I tried to beat the grid operators' forecasts. The first time I \"won\", the data was wrong."
date: 2027-01-16 09:00:00-0600
description: "Eight classic data-mining techniques rebuilt from scratch on 3.8 million hourly reports from the US power grid (EIA-930): what worked, what didn't, and two wins that weren't real."
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/grid-mining/caiso-forecast-mismatch.png
og_image: https://willieman.com/assets/img/og/i-tried-to-beat-the-grid-operators-forecasts.png
---

*Eight classic data-mining techniques, rebuilt from scratch and tried on 3.8 million hourly reports from
the US power grid. What worked, what didn't, and two wins that weren't real.*

---

Every hour, each of the 67 organisations that keep the US power grid balanced files a report with the
Energy Information Administration. The report covers how much electricity its customers used, what
generated it, and the forecast the operator made a day earlier. The dataset is called **EIA-930**. It's
public, it goes back years, and nobody has to sign anything to download it. Seven years of it
(2019–2025) comes to **3,848,038 reports**.

I used it to relearn the University of Michigan course *Data Mining II* (SIADS 632) from first principles.
The course covers three kinds of data:

- **streams**: data that never stops arriving, so you can't store all of it;
- **time series**: data where the order matters;
- **sequences**: data where you ask what comes next, and what's hidden underneath.

I built eight techniques, each in the same four steps:

1. **A plain-language refresher:** the idea, the one formula, and the common mistake.
2. **Build it from scratch and check it against a known answer.** I simulate data where I know the right
   result and confirm the code finds it. If it can't find a truth I planted, I have no business
   trusting it on real data.
3. **Try it on the grid.**
4. **Say where industry uses it.**

The most useful lesson came from forecasting, so I'll start there.

---

{% include figure.liquid loading="eager" path="assets/img/grid-mining/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">From 3.8 million hourly grid reports to an honest comparison with the operators' own forecasts, with a check on the yardstick before believing any win.</div>

<details><summary>Text version of the diagram</summary>

EIA-930 → clean + check → 8 techniques from scratch → day-ahead forecasts vs operators → check the yardstick → result

</details>

## Can a classic model beat the grid operator's own forecast?

Grid operators forecast tomorrow's demand every day, because they have to decide which power plants
to schedule. Those forecasts are in the data. That gives an unusually honest yardstick: not "my model
beats a naive guess", but "my model beats the professionals".

**The setup.** For every day of 2025, I pretend it's midnight before that day. Each model forecasts the
next 24 hours using only data up to that moment. Then I score it and move forward one day. This is called
**rolling-origin evaluation**. It matters because a random train/test split would let the model "see"
next week while predicting yesterday, which is the time-series form of cheating.

The contenders were:

- **Naive baselines:** "same hour yesterday" and "same hour last week".
- **SARIMA and Holt-Winters:** the two standard textbook families, from the statsmodels library.
- **ARX:** an autoregression I wrote from scratch. For each hour of the day it combines yesterday and
  last week at that hour, last night's final hour, yesterday's average, and the day of the week.
- **The operator's own published forecast.** Operators use weather forecasts. My models don't.

I fixed the headline comparison before scoring anything: **ARX against the operator**, on the four biggest
operators: ERCOT (Texas), PJM (the mid-Atlantic), MISO (the Midwest) and CAISO (California).

### The first result looked great

ARX beat PJM and CAISO by a wide margin. A from-scratch regression on my laptop, beating the
professionals with no weather data at all.

That's exactly the kind of result to distrust. So before believing it, I checked the yardstick.

**PJM's forecast is stamped an hour early.** When I shifted each operator's published forecast by −2 to
+2 hours and re-scored it, PJM's error fell by about a third at a shift of one hour. In EIA-930, its forecast for
3 pm is filed under 2 pm. I hadn't beaten PJM. I'd been grading it against the wrong hour. The fix: the
shift is now chosen on 2024 data and applied to 2025, so the test year never picks its own correction.

**CAISO's forecast measures something different at midday.** At night, California's forecast and its
reported demand agree within a few percent. From late morning to mid-afternoon, reported demand runs 23–28% *above* the forecast,
on every day, all year.

{% include figure.liquid loading="eager" path="assets/img/grid-mining/caiso-forecast-mismatch.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">CAISO 2025: reported demand vs the operator's forecast, by hour</div>

That's too regular to be forecasting error. The two numbers almost certainly count different things in
the middle of the day. I can't beat a forecast of something other than what I'm scoring it on, so CAISO
is shown but left out of the headline.

### The honest result: the operators win

With the yardstick fixed, the picture changes:

{% include figure.liquid loading="eager" path="assets/img/grid-mining/forecast-mase.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Forecast error relative to "same hour last week" (MASE; lower is better)</div>

| Average error, 2025 (MAPE) | naive (last week) | Holt-Winters | SARIMA | **ARX (mine)** | **operator** |
|---|---|---|---|---|---|
| ERCOT (Texas) | 8.7% | 5.0% | 4.2% | 3.2% | **2.5%** |
| PJM (mid-Atlantic) | 8.4% | 4.7% | 4.6% | 2.7% | **2.5%** |
| MISO (Midwest) | 7.5% | 4.1% | 4.0% | **2.3%** | **2.4%** |

Three things stand out.

**The simple model I wrote beat the textbook machinery everywhere.** ARX had 2.3–3.2% error against 4.0–5.0% for
SARIMA and Holt-Winters. Its structure (each hour of the day has its own pattern, and last week is a
strong guide) fits grid demand better than a general-purpose model does.

**The operators still win, and the win is reliable.** I resampled the daily differences to put error bars
on them:

- **ERCOT and PJM:** the operators beat ARX by 466 and 326 MW per day on average, with 95% intervals
  clear of zero. Neighbouring days are alike (a cold week is hard for everyone), so I resampled whole
  weeks rather than single days. That widens the intervals honestly, and they still exclude zero.
- **MISO:** a tie.

**They win where weather moves demand.** On federal holidays and cold snaps, ARX's error jumps and the
operator's barely moves. Weather is the missing input, not a cleverer time-series trick.

I also gave ARX a fairness test. My models see data up to midnight, but operators publish their forecasts
the morning before, hours earlier. A version of ARX that sees *less* than the operator loses everywhere.
So the conclusion is plain: **you don't beat the grid operators with history alone.**

The thing I'd take from this into any job: **when a result looks too good, check the yardstick before
you check the model.** Both of my "wins" were data problems that no amount of modelling would have shown.

---

## The other seven techniques, briefly

### Streams: when you can't keep everything

**1. Reservoir sampling: a fair sample in one pass.** Keep a fixed-size sample of a stream that's too
big to store, so that every item has the same chance of being in it. I streamed all 3.85 million reports
through a 1,000-slot reservoir in 16 seconds. The sample matched the full data on which operators, which
years and what demand levels. A "biased" variant keeps mostly recent data, which is what a live monitoring
dashboard wants.

**2. Bloom filter: "have I seen this before?" in a few bits each.** EIA revises and re-publishes
reports, so a pipeline that pulls them hourly keeps seeing the same ones. A Bloom filter answers "already
loaded?" using a compact array of bits. It can say "yes" by mistake, but never "no" by mistake.

- **Memory:** 0.64 MB did the job of a 49.6 MB Python set, 78 times smaller.
- **Mistakes:** it wrongly skipped 830 new reports. The textbook formula predicted 882.

The useful part is deciding which mistake you can afford. Here a false "yes" means a report quietly isn't
loaded.

**3. Lossy counting and Count-Min: what's most frequent, in fixed memory.** These are the algorithms behind "trending
now" lists and finding the source of a network flood. I counted data-quality problems per operator. The
hot spots were five operators whose published forecasts miss by more than 10% in most hours. One misses
in about 99% of hours, which points to a broken field rather than a bad forecaster. That finding fed directly into the forecasting lesson:
those five were excluded from the comparison.

There was also an honest negative. With only 815 distinct things to count, an exact count used *less*
memory than the sketches. These algorithms pay off with millions of keys, not hundreds. Knowing when not
to use a tool is part of knowing the tool.

### Time series: order matters

**4. Decomposition: what's normal, and what isn't.** Split demand into a slow trend, a daily cycle and a
weekly cycle, then look at what's left over. For ERCOT those three regular patterns explain **96%** of the
hour-to-hour variation. The leftover 4% is where the stories are. Before looking, I named two events that
should stand out: Winter Storm Uri (February 2021) and Winter Storm Elliott (December 2022). Both did.
Elliott is the single most unusual day in ERCOT's seven years.

{% include figure.liquid loading="eager" path="assets/img/grid-mining/uri-residuals.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Uri in the leftover: a surge, then demand that couldn't be served</div>

Uri shows something the raw numbers hide. Demand surged as the cold arrived, then fell *below* normal for
three days while it was still freezing. People didn't stop needing heat. The grid was running rotating
outages, so the data records the demand that was **served**, not the demand that existed.

Two more lessons came out of this one:

- **Clean impossible values before hunting for anomalies.** PJM reported one hour at about
  2,147,480,000 MW, roughly 24,000 times its normal demand. That's 2³¹, the overflow value of a 32-bit
  integer: a software placeholder, not an event.
- **The same value can be normal or an anomaly.** ERCOT's five highest summer days and five highest
  winter days all sit around 70 GW. In August that's expected. In January it's an emergency. Judge a
  value against what was expected *then*.

**5. Dynamic time warping: when timing is noise, and when it's the signal.** Dynamic time warping (DTW)
compares two curves while letting one stretch in time to line up with the other. It's a famous
improvement over plain point-by-point distance. On the grid it **lost**: it was slightly worse at telling
weekdays from weekends and winter from summer, and got worse the more it was allowed to stretch. Grid days run
on the clock. People wake, commute and cook at set hours, so *when* the peak happens is part of what makes
a day what it is. DTW treats that timing as noise and throws it away.

Where DTW did win was finding the same day shifted by an hour, as a timestamp bug or a daylight-saving
mix-up would cause. It found the original 24% of the time. Plain distance found it 0.3% of the time.

Grouping California's days by shape also turned up an unexplained change:

- **The solar "duck" curve took over.** Rooftop solar lowers metered demand at midday, so the day dips in
  the middle and peaks late in the evening. By 2023 that was the most common day shape.
- **Then a "midday bump" shape grew.** It went from rare to the most common shape in 2025, while average
  demand at midday rose by about 2.7 GW in two years, after four flat years.

That rise is the same midday gap that broke the CAISO forecast comparison. One plausible cause is
California's fast-growing battery fleet charging on midday solar and being counted as demand. I haven't
verified that, so it stays an open lead rather than a finding.

### Sequences: what comes next, and what's hidden

**6. Forecasting** is the story above.

**7. N-grams: the "grammar" of grid days.** Turn each day's demand curve into a short word: four
letters, one for each quarter of the day, saying whether demand was low, middle or high. The method is
called SAX. Then predict tomorrow's word from the last few, the way a phone keyboard predicts your next
word. Two results:

- **Smoothing is everything once the model remembers more.** Smoothing means keeping some probability
  for combinations you haven't seen yet. The simple version (add-1) spread probability across all 81
  possible words, most of which never happen, and got *worse* once the model remembered more than a
  day. The smarter version (Kneser–Ney) stayed stable.
- **Whether it beats "same as yesterday" depends on the grid.** On ERCOT the model predicted the next
  day's shape correctly 56% of the time, against 47% for simply guessing "same as yesterday". On
  California it **lost**, 39% to 42%. It learned 2019–2024 habits, and by 2025 California's days had
  changed shape (the solar story above). What changes a day's shape is mostly weather and holidays, and
  those aren't in the letters.

**8. Hidden Markov models: regimes you can't see directly.** Assume the grid is always in some hidden
state (calm, normal or stressed) that you can't observe directly. You only see its symptoms each day: how
far demand strayed from its usual pattern, and how far off the operator's forecast was. I wrote the
standard algorithms from scratch. On simulated data with known hidden states, the model recovered the
true state on 99.2% of days.

On ERCOT it found a clean "stressed" state, about 14% of days and mostly in winter:

- **Uri:** every day of the storm was flagged stressed.
- **Elliott:** every day was flagged stressed.
- **The 30 most surprising days** in seven years were all in the stressed state.

{% include figure.liquid loading="eager" path="assets/img/grid-mining/ercot-regime-calendar.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">ERCOT's hidden regime for every day, 2019–2025 (darker = more stressed)</div>

On PJM, the same model behaved differently. It still flagged Elliott and left Uri alone, which is correct,
since Uri hit Texas and not the mid-Atlantic. But its "stressed" state covered about 45% of all days. That's not "emergency". It's closer to
"the harder half of the year". The method found PJM's structure faithfully; that structure just isn't a
clean emergency state. A model that finds three states will always find three states. Whether they
*mean* anything has to be checked against events you named in advance.

I also made a mistake here first. My first feature set measured demand surprise with its sign. The model
dutifully split days by whether the operator over- or under-forecast, which is a forecast-bias pattern,
not stress. Switching to the *size* of the surprise, whatever its direction, gave the stress regimes above.

---

## What I'd take from this

- **Check the yardstick before celebrating.** My biggest "wins" were a forecast stamped an hour early and
  a forecast that, at midday, almost certainly measures something other than reported demand. Neither would have shown up by improving the model.
- **The fancy method doesn't always win.** DTW lost to plain distance. Sketches lost to exact counting.
  A from-scratch regression beat SARIMA. Each of these has a clear reason, and the reason is what's worth
  learning.
- **Simple baselines are hard to beat.** "Same as yesterday" beat the n-gram model on California, and the
  operators, with weather data, beat every history-only model I built.
- **Name the events before you look.** Uri and Elliott were written down before any anomaly or regime
  method ran. That's what lets me say the methods found them, rather than that I found a story in the
  output.
- **The data has its own bugs.** One overflow placeholder, one misaligned timestamp, one mismatched
  definition and five broken forecast fields, all in an official government dataset. Finding them was
  half the work.
- **So do your own assumptions.** EIA stamps each value at the *end* of its hour. I had read the stamps
  as the start, so every "day" in my analysis began an hour early, until a code review caught it. Fixing
  it moved some numbers (the n-gram result on California flipped from a tie to a loss) and left every
  main conclusion standing. The numbers in this post are the corrected ones.

---

All code, tests and eight executed notebooks are in the
[repo](https://github.com/godot107/grid-mining). Each technique is written from scratch and checked against
a known answer before it touches real data.

*Data: U.S. Energy Information Administration, Form EIA-930 (public domain). Course: University of
Michigan, SIADS 632 Data Mining II.*
