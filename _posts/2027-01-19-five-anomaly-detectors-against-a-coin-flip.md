---
layout: post
title: "I tested five anomaly detectors against a coin flip"
date: 2027-01-19 09:00:00-0600
description: "Five anomaly detectors on the Numenta Anomaly Benchmark, scored the way an on-call engineer would experience them, against a coin flip and a one-line rule."
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/stream-anomaly/chance_band.png
og_image: https://willieman.com/assets/img/og/five-anomaly-detectors-against-a-coin-flip.png
---

*The fancy ones mostly won, until I scored them the way an on-call engineer would experience them. Then a
one-line rule caught up, and one headline number turned out to hinge on a setting I barely thought about.*

In 2022, studying for an AWS machine-learning certification, I built a small lab. A Python script pushed
fake sensor readings into Amazon Kinesis, and a SQL query ran Kinesis's built-in `RANDOM_CUT_FOREST`
function over the stream. Out came a column of anomaly scores. I took screenshots, ticked the card off, and
moved on.

What I never found out was whether those scores were any good. Nothing in the lab said which readings were
*actually* anomalous, so there was nothing to check against. This project goes back and does the check, on
real data where people marked the real incidents, with the algorithm from that lab and four others. Code,
results and two executed notebooks: [github.com/godot107/stream-anomaly](https://github.com/godot107/stream-anomaly).

{% include figure.liquid loading="eager" path="assets/img/stream-anomaly/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Every detector, from a coin flip to an LSTM, runs on the same benchmark streams and is graded twice: by the benchmark's score and by what an on-call engineer would experience.</div>

<details><summary>Text version of the diagram</summary>

NAB streams → coin flip / rolling z-score / Random Cut Forest / LSTM and others → two scorecards (benchmark, on-call)

</details>

## The setup

The [Numenta Anomaly Benchmark](https://github.com/numenta/NAB) (NAB) is a standard test set: 58 streams of
real and synthetic data, including AWS server metrics, ad-exchange prices, a failing industrial machine,
highway traffic and Twitter mention counts. Each incident has a labelled moment and a **window** around it,
and an alarm anywhere in the window counts as catching it.

I compared five detectors:

- **A rolling z-score:** "how many standard deviations is this reading from the last day's average?" It
  takes one line of pandas.
- **Isolation Forest:** strange patterns can be singled out with fewer random cuts than normal ones.
- **Random Cut Forest:** the same idea, but the forest keeps updating as data streams in. It is the
  algorithm from my 2022 lab, and the one in Kinesis and SageMaker.
- **An LSTM autoencoder:** a small neural network learns to compress and rebuild normal patterns. When it
  rebuilds a pattern badly, the pattern is strange.
- **A random detector:** pure noise. This is the one that matters most.

The ground rules were strict, because anomaly detection is easy to fool yourself with:

- **No detector may see the future.** The score at 3:05 pm uses data up to 3:05 pm only. A test changes
  future values and checks that past scores don't move.
- **Detectors learn only from a warm-up period** at the start of each stream, which is never scored.
- **Thresholds are chosen on one third of the streams and reported on the other two thirds.** Tuning on the
  streams you report on is a common shortcut that flatters every result.

## Surprise one: random alarms are a tough opponent

NAB sizes its windows so they add up to about 10% of each stream. A typical window is about 240 readings
long, nearly a day of 5-minute data. So a detector that alarms on just 1 reading in 1,000, completely at
random, still catches about a fifth of all incidents.

One random run is not a fair yardstick, because it might be lucky or unlucky. So I reran the random detector
with 200 different seeds, each tuned and tested exactly like a real detector, and asked whether the real
detectors beat **all** of them. These are the grey bars below; the coloured lines are the real detectors.
Each panel scores them a different way.

{% include figure.liquid loading="eager" path="assets/img/stream-anomaly/chance_band.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Chance band</div>

## Surprise two: the score papers report can't see any of this

Many anomaly-detection papers report **point-adjusted F1**. Under it, if any single point in a window is
flagged, the whole window counts as detected, point by point. Researchers have warned for a few years that
this lets random guessing look good (Kim et al., 2022).

The bottom-left panel shows how bad it is on NAB. Across 200 seeds, the random detector scores anywhere from
0.08 to 0.78. Every real detector sits inside that range or below it. If I had only reported point-adjusted
F1, I would have had no way to tell the useful detectors from noise.

## Surprise three: scored like a pager, the simple rule catches up

On the plainest honest score (top left: each incident caught or missed, each burst of false alarms counted
once), only the LSTM clearly beats luck. The rolling z-score and Isolation Forest sit among the random runs.

But that still isn't how anomaly alerts are lived with. On call, two things matter:

- **Was I warned *before* the incident?** An alarm after the fact is not much use.
- **How often did my phone go off for nothing?** And when the system alarms continuously for an hour, I
  don't get sixty pages. A sensible pager sends one and then stays quiet for a while.

So I added a strict mode (top right). An incident only counts as caught if a page arrived between the start
of its window and the labelled moment. After a page, the pager stays quiet for a day, then pages again if the
alarm is still on.

My first version of that rule was wrong in an instructive way. Instead of a cooldown, I merged alarm bursts
that were close together. The random detector promptly scored **0.98**. At a low enough threshold, its
alarms covered the whole stream and merged into one giant burst. That burst overlapped every window, so it
"caught" every incident and never counted as a false alarm. A scoring rule that rewards an always-on alarm
is broken. The cooldown version fixes it, because an always-on alarm now sends a page every day, and every
page outside an incident counts against it. There is a test for exactly that case now.

With the corrected strict scoring:

| Detector | Event-level F1 | Strict (pager) F1 |
|---|---|---|
| Random, best of 200 seeds | 0.17 | 0.13 |
| Rolling z-score | 0.13 | **0.22** |
| Isolation Forest | 0.13 | 0.15 |
| Random Cut Forest | 0.03 | **0.23** |
| LSTM autoencoder | 0.27 | **0.22** |

Every detector now beats luck, and the one-line rule ties the forest and the neural network. To check that
this isn't noise, I resampled the 39 test streams 2,000 times and recomputed each difference. Every gap
between those three straddles zero; the data can't tell them apart.

Why the change? The rolling z-score **chatters**. Near anything unusual it fires many short, separate bursts
of alarms, and incident-level scoring counts every burst outside a window as a false alarm. A one-day
cooldown collapses that chatter into a single page. Much of what made the learned detectors look better was
simply that they raise fewer duplicate alarms, and a cooldown rule gives the simple detector that for free.

## What NAB's own scoreboard says

NAB ships its own scoring function. It gives credit for early detection inside a window and charges a small
cost for **every alarm point** outside one. I ported it from NAB's source and checked it against NAB's
anchors: a perfect detector scores 100, a silent one 0. Recreating NAB's own random detector lands inside the
range NAB publishes for it.

On raw alarms, NAB's score flattens everything here; the LSTM scores −289. Its reconstruction error stays high
for hours after something odd, and NAB charges each of those points. With the same page cooldown (bottom
right), the picture is clearer:

- **Random Cut Forest (32.8), the LSTM (30.9) and Isolation Forest (30.5) beat all 200 random runs** (best
  28.8).
- **The rolling z-score (23.5) sits at the edge of luck.** About 7% of random runs score higher.

So the official score keeps a modest edge for the learned detectors that the pager F1 doesn't show. Both are
reasonable ways to score; they weigh early detection and false alarms differently.

For context: NAB's published scoreboard has Random Cut Forest at 51.7. Tuned on the whole corpus as the
scoreboard is, ours scores 36.3. The scoreboard entries were built with their own settings and
post-processing; mine use defaults and one cooldown rule.

## Surprise four: one setting flipped a headline

My first full run used a warm-up of the first 15% of each stream. NAB's actual rule caps that at 750
readings, which for the long Twitter streams is a third as much data. When I aligned with NAB's rule so the
official score would be comparable, one result moved a lot:

| | Event F1, uncapped warm-up | Event F1, NAB warm-up | Strict F1, uncapped | Strict F1, NAB |
|---|---|---|---|---|
| Random Cut Forest | **0.24** | **0.03** | 0.21 | 0.23 |
| LSTM autoencoder | 0.25 | 0.27 | 0.19 | 0.22 |
| Rolling z-score | 0.11 | 0.13 | 0.20 | 0.22 |

On event-level F1, Random Cut Forest went from tying the LSTM to scoring worse than random. Its scores are
normalized against the warm-up, and with a short warm-up that normalization is noisy, so the threshold tuned
on one set of streams no longer fits the others. Tuned on the test streams themselves, it still scores 0.23.
Meanwhile the strict pager scores barely moved, and neither did the three-way tie.

I could have tuned the normalization until Random Cut Forest looked good again. I didn't, because that would
just be shopping for a result. The honest finding is that the event-level number is fragile and the pager
result is not.

## One stream, up close

The walkthrough notebook follows one stream end to end: a temperature sensor on a large industrial machine
that eventually failed.

{% include figure.liquid loading="eager" path="assets/img/stream-anomaly/detector_trace.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">One stream</div>

It shows the problems in miniature:

- **Random "catches" three of four incidents, by paging 61 times**, 54 of them false.
- **The rolling z-score clearly reacts to the December crash**, but one threshold has to serve all 58
  streams, and a jump that is huge here is ordinary noise elsewhere. So it never pages.
- **The LSTM gives early warning of three of the four incidents** with four false pages. At least one of
  those false pages is on a dip that looks real but has no label.

## What the benchmark itself taught me

- **Most incidents are the most extreme point in their stream.** In 43 of 52 streams, the highest value, the
  lowest value or the biggest jump falls inside a labelled window, against about 30% by chance. Finding the
  incident is not the hard part; staying quiet through ordinary noise is. This echoes Wu & Keogh's (2021)
  argument that many benchmark anomalies are trivial.
- **Some labels look wrong.** A few windows contain nothing visible, and some obvious dips are unlabelled.
  That puts a ceiling on every detector's score.
- **Incidents are not bunched at the end of streams.** Some benchmarks have that bias, which lets a detector
  win by alarming late. NAB doesn't.

## Back to AWS

The project ends where it started: a stream on AWS. The SQL flavour of Kinesis Data Analytics that my 2022
lab used was retired in January 2026. The repo now has a small CloudFormation stack instead:

- **Kinesis Data Streams** carries the readings.
- **A Lambda function** runs the rolling z-score with the same page cooldown as the strict scoring.
- **SNS** sends the pages by email.
- **A budget alarm** watches the cost.

A replay script streams a NAB file through it, and a verify script checks that the cloud's pages match the
offline pipeline's. It costs a few cents for a demo session, and about \\$11 a month only if the stream is
left running.

## What I'd tell a team choosing an anomaly detector

1. **Score against a random detector, over many seeds.** If you can't say how often luck would match your
   number, you don't know what the number means.
2. **Don't accept point-adjusted F1 on its own.** On this benchmark it ranks a coin flip alongside
   everything else.
3. **Dedupe alarms before you compare detectors.** A cooldown between pages changed every ranking here.
4. **Try the simple baseline with a cooldown first.** On pager scoring it matched a streaming forest and a
   neural network; on NAB's official score the learned detectors kept a modest edge.
5. **Report more than one reasonable setup.** One setting moved a detector from good to worse than random.

**Limits, plainly:**
- This is one benchmark with 88 test incidents.
- Each detector used one threshold for all streams; per-stream thresholds would help every detector.
- The detectors used default settings.

*References:*
- Lavin & Ahmad (2015), the Numenta Anomaly Benchmark.
- Ahmad et al. (2017), "Unsupervised real-time anomaly detection for streaming data".
- Guha et al. (2016), Robust Random Cut Forest.
- Liu, Ting & Zhou (2008), Isolation Forest.
- Malhotra et al. (2016), LSTM encoder-decoder anomaly detection.
- Wu & Keogh (2021), "Current Time Series Anomaly Detection Benchmarks are Flawed".
- Kim et al. (2022), "Towards a Rigorous Evaluation of Time-series Anomaly Detection".
