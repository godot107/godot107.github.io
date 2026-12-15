---
layout: post
title: "I built a tiny ChatGPT from the 2017 paper. The paper's choices didn't matter; when I stopped training did."
date: 2027-01-23 09:00:00-0600
description: "A small GPT-style language model written from scratch from Attention Is All You Need, trained at home and graded honestly: does it beat a baseline, which 2017 design choices still matter, and how does quality grow with size?"
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/tiny-llm/overfitting.png
og_image: https://willieman.com/assets/img/og/i-built-a-tiny-chatgpt-from-the-2017-paper.png
---

*A small language model written from scratch, trained on a six-year-old graphics card, and graded honestly.*

ChatGPT, Claude and Llama are all built on the same idea, the **transformer**, from a 2017 Google paper
called *Attention Is All You Need*. Underneath the chat window, each of them does one thing: given some
text, guess what comes next. Do that over and over and it writes.

I wanted to understand that machine by building one, small enough to train at home: every piece written
by hand and checked against a trusted reference. Then I asked it three questions. Does it beat a simple
baseline? Which of the 2017 paper's design choices still matter? And how does quality grow with size?
Code, results and an executed walkthrough notebook: [github.com/godot107/tiny-llm](https://github.com/godot107/tiny-llm).

{% include figure.liquid loading="eager" path="assets/img/tiny-llm/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Built piece by piece from the 2017 paper, trained at home, then asked three questions.</div>

<details><summary>Text version of the diagram</summary>

Paper → every piece by hand → train at home → next-token generation → beats a 4-gram? / which choices matter? / bigger = better?

</details>

## How do you know a homemade model is right?

A model full of small bugs still trains. It produces text, the loss goes down, and nothing crashes. So
before training anything, I checked each part against something I trust:

- **Attention**, the core trick where each word looks back at earlier words and decides which ones
  matter, matches PyTorch's built-in version to within 0.0000003.
- **An untrained model** should be maximally unsure: with 65 possible characters its starting loss should
  be ln(65) = 4.17. It was 4.16.
- **The big one:** OpenAI's real GPT-2 (124 million parameters) loads into my code unchanged and gives the
  same scores as the standard Hugging Face version, to within 0.00006 on scores up to 185, and writes the
  same text word for word. If my attention, positions or layer order were wrong anywhere, GPT-2 would
  produce garbage in my code.

Only then did the experiments start.

## The ruler: bits per character

Models that read text in different-sized pieces (single letters versus whole word-chunks) can't be
compared on their usual score. So every model here is graded the same way: on text it never saw during
training, how surprised is it, on average, by each next character? That surprise is measured in **bits per
character**. Lower is better. A model that knew nothing about English would need about 6 bits per
character; a perfect mind-reader would need 0.

Every model also faces a **baseline** that involves no neural network at all: an *n-gram* counter, which
predicts the next letter from how often each letter followed the previous few in the training text. If a
transformer can't beat counting, it hasn't learned anything worth the electricity.

## Experiment 1: Shakespeare, one letter at a time

The first real model has 3.2 million parameters and reads a million characters of Shakespeare's plays
(the standard "TinyShakespeare" set), one character at a time. It trained for 5,000 steps on a GTX 1660, a
mid-range 2019 graphics card.

It finished at **2.54 bits per character. The 4-gram counter scored 2.57.** An hour of GPU training,
and it barely beat counting.

The training curve shows why:

{% include figure.liquid loading="eager" path="assets/img/tiny-llm/overfitting.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Train vs held-out loss</div>

The grey line is the model's error on the text it trains on; the blue line is its error on held-out text
it never sees. For the first 1,500 steps both fall: the model is learning how English and Shakespeare
work. After that, the grey line keeps falling but the blue one rises. The model has stopped learning
English and started **memorising these particular plays**. A million characters is small: 5,000 steps
showed the model each passage about 80 times.

The fix is old and simple: check the held-out score as you go, and keep the weights from the best
check, not the last one. Retrained that way (three times, to rule out luck), the same model scores about
**2.16 bits per character, 16% fewer than counting**. Same model, same data, same number of steps. The
only change is which snapshot I kept.

## Experiment 2: Was the 2017 paper right?

The original transformer made several choices that later models quietly replaced:

- **Where to put the normalisation** (a step that keeps numbers in a sensible range): after each layer in
  the paper ("post-LN"), before it in modern models ("pre-LN").
- **How to tell the model word order**: fixed sine waves in the paper; a rotation trick called RoPE today.
- **How fast to learn over time**: the paper's own "Noam" schedule versus today's smooth cosine decay.
- **Whether the input and output word tables share weights.**

My code has a switch for each, so I trained seven versions: today's recipe, the paper's full recipe, and
today's recipe with one of the paper's choices swapped back in. Each was trained three times with
different random starting points, keeping the best snapshot every time.

{% include figure.liquid loading="eager" path="assets/img/tiny-llm/recipes.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Seven recipes, three runs each</div>

**It's a tie.** All seven land between 2.14 and 2.18 bits per character. For every swap, the 95% range of
the difference from the modern recipe includes zero; the run-to-run noise from the random starting point
is as large as any difference between recipes. The paper's own recipe came second, 0.02 bits *ahead* of
the modern one, well within the noise.

That doesn't mean the modern choices are pointless. They were adopted for training models thousands of
times bigger, for much longer, where the paper's choices can make training unstable. At 3 million
parameters and a million characters, none of that shows up. What showed up was the thing in Experiment 1:
when you stop.

My first attempt at this comparison got it wrong in an instructive way. It used the step-5,000 weights,
and the recipes spread out from 2.18 to 2.68 bits, with the paper's learning-rate schedule last, worse
than counting. That looked like a finding. It was actually measuring **how fast each recipe memorises**:
the schedule that keeps the learning rate high for longer, and the version with extra free weights,
overfit fastest. Same data, opposite conclusion, from one detail of how the run was saved.

## Experiment 3: Does bigger help?

For the last experiment I switched to **TinyStories**, a collection of simple children's stories written
by a larger AI for exactly this kind of research, and to word-pieces instead of single letters (a
vocabulary of 4,096 common chunks like "the", "ing" and " once"). There's far more text here (about 50
million word-pieces), so memorising isn't a problem. I trained five sizes on the same amount of text:

{% include figure.liquid loading="eager" path="assets/img/tiny-llm/scaling.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Bits per character vs model size</div>

| Model | Size | Bits per character | Training time |
|---|---|---|---|
| 2-gram counting | | 1.32 | seconds |
| 3-gram counting | | 1.23 | seconds |
| Transformer, 2 layers | 0.9M | 0.81 | 43 min |
| Transformer, 4 layers | 4.2M | 0.65 | 2.6 h |
| Transformer, 6 layers | 12.2M | 0.59 | 7.5 h |
| Transformer, 8 layers | 27.3M | 0.56 | ~25 min* |
| Transformer, 12 layers | 88.2M | **0.53** | ~1.5 h* |

Even the smallest transformer leaves counting far behind. Bigger is better, but each step up costs 3-4
times the parameters for a smaller gain (0.16 bits, then 0.06). Part of that is the fixed budget: every
size saw the same text, and the 12M model was still improving when it stopped. That matches the "scaling
laws" big labs use: a bigger model needs proportionally more data, or it's wasted.

When a faster graphics card arrived I added two bigger models on the same text. They confirm it: seven
times the parameters of the 12-million model buys only 0.06 bits. A common rule of thumb is about 20
word-pieces of training text per parameter; these models saw fewer than 2. (*Those two trained on the
newer card with mixed precision, so their times aren't comparable to the rows above.)

Here's the 12-million-parameter model, given only a blank line:

> Once upon a time, there was a little girl named Lily who loved to play. She had a toy sheet that she
> used to make forts and tunnels. One day, Lily's mom asked her to clean up her toys before dinner. [...]
> Lily ran to her neighbor's house and knocked on her door. Her neighbor opened it and asked, "What
> happened, Lily?" Lily replied, "I lost my toy and it's my favorite toy." Her neighbor smiled and said,
> "Don't worry, I'll help you find it." They searched high and low until they found the toy under a big
> bush.

Grammatical, on topic, with a beginning, a problem and a resolution. It isn't perfect (Lily tidied
her toys away a few sentences earlier, so why is one lost?), and the 4-million-parameter model writes
sentences like "He had eaten the lion!". But this is twelve million numbers, trained overnight on a home PC.

## Things that surprised me on a home graphics card

- **"Faster" half-precision was three times slower.** Modern GPUs speed up training by doing maths in
  16-bit numbers instead of 32. My card has no special hardware for that, so turning it on cut speed to a
  third (0.78 versus 0.27 seconds per step). Measure; don't assume.
- **The card is shared.** The 12M model crashed twice, out of GPU memory: once at the start, and
  once an hour and a half in, when another program woke up and grabbed a gigabyte. The cause wasn't the model: a
  voice-dictation app and two copies of a document-search tool were holding between a third and half of
  the card's 6 GB. The fix was *gradient accumulation*: process each batch in four smaller pieces and add
  up the results. It's the same maths, with a quarter of the memory for intermediate results.
- **Generating text is fast because of a cache.** Without remembering its earlier work, a model
  recomputes the whole passage for every new word. Keeping that work (the "KV-cache") made generation 2.8
  times faster, with identical output.

## What I'd tell someone evaluating a language model

1. **Beat a dumb baseline first.** A counting model takes seconds and sets the bar. My first Shakespeare
   result looked fine until it was compared against one.
2. **Watch held-out loss, and keep the best snapshot.** On small data, "trained longer" can mean "worse".
3. **Fluent text is not evidence.** Every model here produced plausible-looking text. Only the held-out
   score separated them.
4. **One run is an anecdote.** With one run per recipe, my first comparison found differences that
   three runs showed were noise.
5. **Check a design choice at your own scale.** What matters for a 100-billion-parameter model may not
   matter for yours, and the reverse.

## Limits

These are small models on small data. The Shakespeare comparison can detect differences of about 0.05 bits
per character, not smaller. Choosing the best snapshot with the same held-out text that is then scored
flatters every model slightly, though equally, so the comparison stands. The scaling experiment has
five sizes and one run each. None of this says anything about chat, reasoning or facts: these models
only continue text.

*Built in PyTorch. Every model, score and figure in this post is reproducible from the repository:
`scripts/train_gpu.sh`, `scripts/rerun_shakespeare.sh`, then `scripts/blog_figures.py`.*
