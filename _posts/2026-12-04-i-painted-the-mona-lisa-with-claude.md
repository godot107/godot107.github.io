---
layout: post
title: "I painted the Mona Lisa with Claude. It never generated a single image."
date: 2026-12-04 09:00:00-0600
description: No image generator, no copy and paste. A program on my graphics card worked out 4,432 brush strokes, a critic checked them against the original, and Claude replayed every stroke live in GIMP while OBS recorded. Here's how it knows where to put a brush.
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/stroke-painter/painted-vs-original.jpg
og_image: https://willieman.com/assets/img/og/i-painted-the-mona-lisa-with-claude.png
---

*When people hear "AI made a picture," they picture an image generator: type a sentence, get a picture. This is
the other kind. I asked Claude to paint the Mona Lisa the way a person would: big blocks of colour first, then
shapes, then the face, one brush stroke at a time, in real painting software. It never generated a single image.
It wrote a painter, checked its work, held GIMP's brush for 4,432 strokes, and fixed a bug on camera when the
canvas went black.*

<video src="/assets/video/stroke-painter/clean-timelapse.mp4" controls muted playsinline loop
       style="width:100%;max-width:420px;display:block;margin:0 auto;border-radius:8px"></video>
<div class="caption">42 seconds, 4,432 strokes. At the end, a wipe compares it with Leonardo's original.</div>

## The question

I'd been making greeting cards with Claude driving GIMP, the free photo editor. That made me wonder: could the
same setup *paint*? Not paste in a picture, not ask an image model for one, but lay down brush strokes, with
colours and layers, the way an artist builds a painting?

The short answer is yes, but not by having Claude place each stroke by hand. Claude places things by typing
coordinates and then looking at the result. That's like painting blindfolded and peeking after every stroke. It
can get the composition right, but not a face. The face needs a few thousand precise strokes, and those need
maths.

## The cast

{% include figure.liquid loading="lazy" path="assets/img/stroke-painter/architecture.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Who does what. Claude Code runs a painter and a critic on my graphics card. They write a list
of strokes, and that list is filmed two ways: as a clean render, and live in GIMP while OBS records the screen.</div>

| Who | Job |
|---|---|
| **The painter** (a Python program on my GPU) | Decides where every stroke goes. |
| **The critic** (part of the same program) | Compares the canvas with the original and points at what's most wrong. |
| **Claude Code** | Wrote both, ran them, checked the results, sent the strokes to GIMP, fixed what broke, cut the video. |
| **GIMP + a plugin** | Paints each stroke for real, on named layers you can open afterwards. |
| **OBS Studio** | Records the GIMP window. |

## How does a program know where to put a brush?

This is the part I wanted to understand, so here it is without the maths.

**A stroke is eleven numbers.** Three points (start, bend, end), a width, a colour (red, green, blue) and how
see-through it is. The painter's whole job is to find good values for those numbers, 4,432 times.

**It draws softly, so it can learn.** Each stroke is drawn with a slightly fuzzy edge: a pixel near the edge is a
little painted, not just painted or not. That small choice means that for every number of every stroke, the
computer can ask: "if I nudged this a little, would the canvas look more like the original, or less?" It's the same
trick that trains neural networks. Here there's no network; the strokes themselves are what gets learned.

**Then it loops.**

{% include figure.liquid loading="lazy" path="assets/img/stroke-painter/painter-loop.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">One round of the painter. It runs 76 rounds in all, about 10 minutes on my RTX 5060 Ti.</div>

1. The critic subtracts the canvas from the original. The biggest differences light up: that's where the next
   strokes go.
2. The painter drops 64 new strokes there. Each starts with the original's colour at that spot and lies along the
   nearest edge, the way your hand follows a contour.
3. It draws them, scores the result, nudges every number toward a better score, and repeats that 60 times.
4. It keeps the strokes, writes them to a list, and starts the next round.

**Big brushes first.** A painter doesn't start with eyelashes, and neither does this. There are five phases, each
with a smaller brush. In the first two, the critic compares against a *blurred* original, so the big brushes chase
shapes and tone instead of detail they could never draw.

{% include figure.liquid loading="lazy" path="assets/img/stroke-painter/phases.jpg" class="img-fluid rounded z-depth-1" %}
<div class="caption">After each phase, and the original. Underpainting (144 strokes), block-in (576), modelling
(1,152), detail (1,536), finishing (1,024).</div>

## Was it trained on other paintings?

No. There's no neural network here at all, so nothing was pre-trained and nothing was borrowed from other art. The
only things learned are the stroke numbers, and every batch of strokes starts fresh. They don't start from nothing,
though. The canvas starts as one flat, warm brown, the way painters prime a canvas, and each new stroke starts where
the critic says the canvas is most wrong, in the original's colour at that spot, lying along the nearest edge. The
nudging does the rest. That's also why it can only copy a picture it's shown. It can't invent one.

## Wait, isn't this a GAN?

I asked that too. A GAN pairs an artist with a critic that *learns* to spot fakes, and the artist gets better by
fooling it. That's the right tool when there's no single right answer, like "paint a new portrait in Leonardo's
style." Copying one painting *does* have a right answer, so the critic can just measure the difference directly.
That's steadier and faster. (My earlier GAN experiments found the same thing: the learned critic on its own didn't
help.)

## Not deep learning, but the same principles

The painter is written in PyTorch, the library behind most deep learning. There's no neural network here, so why?
Because what PyTorch really does is "optimise any numbers through any calculation you can write down." It does three
things this project needs:

- **It works out the nudges.** To improve 64 strokes at once, the computer needs to know which way to move each of
  their 704 numbers, through curves, tapering, soft edges and layers of paint. PyTorch records the drawing and
  calculates all of that automatically. A neural network is a big pile of numbers nudged the same way; here the
  pile is brush strokes.
- **It uses the graphics card.** Billions of small calculations per round, run in parallel: minutes, not hours.
- **It brings a good nudging rule** (an optimiser called Adam) that adapts how big each step is.

That matters because art is a non-linear problem. Move a stroke one pixel and the result has no simple formula:
edges fade in curves, and every layer of paint mixes with the one below. Worse, there are many "decent but wrong"
answers, like a stroke that settles halfway across an eye in the cheek's colour. Deep learning fights the same
problem, and this project borrows its two fixes: **start with good guesses** (the original's colour, along its edges)
and **go from coarse to fine** (big brushes on a blurred target first), so the early strokes find the right answer
before the detail work begins. It's the same way a painter blocks in shapes before touching the eyes.

## Into GIMP, and the bug that made the video

The painter's output is a plain list: stroke 1, stroke 2, … stroke 4,432. Claude sends GIMP a small program through
the GIMP MCP plugin, a connector that lets an AI assistant run commands in the GIMP window you already have open.
For each stroke, GIMP selects the stroke's outline, fills it with the stroke's colour and opacity on that phase's
layer, and refreshes the screen. You can watch it paint.

The first attempt went dark.

<div class="row mt-3">
  <div class="col-sm mt-3 mt-md-0">
    {% include figure.liquid loading="lazy" path="assets/img/stroke-painter/gimp-false-start.jpg" class="img-fluid rounded z-depth-1" %}
  </div>
  <div class="col-sm mt-3 mt-md-0">
    {% include figure.liquid loading="lazy" path="assets/img/stroke-painter/gimp-painting.jpg" class="img-fluid rounded z-depth-1" %}
  </div>
</div>
<div class="caption">Left: the false start. Right: the second run, painting correctly.</div>

Claude looked at the canvas, checked the layers, and found it. A few strokes had drifted entirely off the edge of
the picture. Their outline selected nothing, and **in GIMP, filling an empty selection fills the whole layer**. 50
of the first 720 strokes did that. The fix was one check (skip any stroke that selects nothing), then a fresh
canvas. I kept the mistake in the recording. Watching it go wrong and then recover is the most honest part of the
video.

<video src="/assets/video/stroke-painter/gimp-timelapse.mp4" controls muted playsinline
       style="width:100%;max-width:420px;display:block;margin:0 auto;border-radius:8px"></video>
<div class="caption">The live GIMP recording: 15 minutes cut to 66 seconds, with the false start and the fix kept.</div>

## How close did it get?

{% include figure.liquid loading="lazy" path="assets/img/stroke-painter/painted-vs-original.jpg" class="img-fluid rounded z-depth-1" %}
<div class="caption">Painted (left) and original (right).</div>

Close enough to recognise across a room. The average pixel is off by about 4 levels out of 255. Up close, the face
is softer than Leonardo's and the eyes are the weakest part. Leonardo worked on his, on and off, for about 16 years. This took about
ten minutes of GPU time and eleven minutes of GIMP.

## What I'd tell someone trying this

- **Use Claude for what it's good at.** It was excellent at building the painter, spotting the black-canvas bug
  from a screenshot, and doing the video edit. It's the wrong tool for deciding 4,432 stroke positions; maths does
  that better.
- **"Watch it paint" needs real software.** Rendering the strokes myself gives a cleaner video. Replaying them in
  GIMP gives a file with real layers and a recording people trust.
- **Record at the size you'll post.** My OBS capture was the whole 1280×720 screen, so the vertical crop came out
  soft. Next time: OBS at 1080×1920, with the GIMP canvas filling the window.

## Try it

The code, setup steps and the full explanation are on GitHub:
[github.com/godot107/stroke-painter](https://github.com/godot107/stroke-painter). You need an NVIDIA graphics card,
Python and ffmpeg. It doesn't have to be a big card: painting needs about 5 GB of graphics memory by default, and
with a smaller batch it ran on my 2019-era GTX 1660 in 2.5 GB (three times slower, same result). GIMP 3, the
[gimp-mcp plugin](https://github.com/gimp-mcp/gimp-mcp) and OBS are only needed for the live version.

Next up: a second pass on the face with tiny brushes, and the GAN version, a brand-new portrait "in the style of,"
where the learned critic finally earns its keep.

*Mona Lisa by Leonardo da Vinci, public domain; scan by C2RMF via Wikimedia Commons. Ideas from Hertzmann (1998),
"Learning to Paint" (Huang et al., 2019) and "Stylized Neural Painting" (Zou et al., 2021); the code is my own.*
