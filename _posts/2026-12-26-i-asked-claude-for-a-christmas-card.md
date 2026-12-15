---
layout: post
title: "I'm not a designer. So I built a private design studio and hired Claude to run it."
date: 2026-12-26 09:00:00-0600
description: Replacing an online design app with a private, local setup for greeting cards. Free image models on a home GPU make the art, GIMP lays out the card, and Claude drives both from a chat window. Family photos never leave the house, and there is no design subscription.
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/local-canva/02-card-outside.jpg
og_image: https://willieman.com/assets/img/og/i-asked-claude-for-a-christmas-card.png
---

*I'm an amateur. I make birthday and holiday cards for family, and for years Canva did the hard parts for me. It
still does them well, and this isn't a post about quitting it. But my cards are built from photos of the people I
love, and I wanted those photos to stay home. So I set up a small design studio on my own desktop: my graphics card
paints, GIMP lays out the card, and Claude runs both from a chat window. The surprise was that learning a little
GIMP made me a much better art director for the AI.*

Here's what it looks like. I typed one sentence: "start a new card called test-xmas and put Merry Christmas on the
front." A minute later GIMP, the free photo editor already open on my desktop, had a new card file with the
greeting set in red script. I asked for cover art next. My own graphics card painted four watercolor winter cabins
in 50 seconds. I picked one, and it was enlarged to print size and slid into place under the greeting. I didn't
click anything in GIMP.

{% include figure.liquid loading="eager" path="assets/img/local-canva/02-card-outside.jpg" class="img-fluid rounded z-depth-1" %}
<div class="caption">The outside of a 5.5 x 8.5 card as it comes off one letter-size sheet. The right half is the
front. The cabin was generated on my own GPU; the greeting is ordinary text in GIMP, so it stays editable.</div>

## The three pieces

| Piece | What it does | Cost |
|---|---|---|
| **GIMP** | The free, open-source photo editor. It holds the card layout: fold line, picture, text, inside message. | Free |
| **ComfyUI + Stable Diffusion XL** | Free image-generating AI models that run on my own graphics card instead of in the cloud. | Free (uses my GPU) |
| **Claude, connected to both** | Turns a sentence into steps in the other two apps: start the card, write the prompt, place the art, export the PDF. | My existing Claude plan |

The piece that ties it together is a small open-source plugin for GIMP. It lets an AI assistant send commands to
the GIMP window you already have open, so Claude can work on the same file while you watch. The image models sit
behind a similar local connection: ComfyUI listens only on my own machine, and Claude sends it the prompt and picks
up the finished pictures from a folder.

## What a card looks like now

{% include figure.liquid loading="lazy" path="assets/img/local-canva/03-workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">The whole flow. Only the top row involves the cloud: my request and Claude's plan. The art,
the photos and the card files are made and kept on my own computer.</div>

<details><summary>Text version of the diagram</summary>

You describe the card → Claude plans the steps (in the cloud) → sends a short prompt to the local AI image model
(ComfyUI + SDXL on the RTX 5060 Ti) → 4 drafts → you pick one → print-size upscale → GIMP lays out the card,
driven by Claude through a plugin → 2-page PDF → home printer. Everything after the prompt happens on this PC.

</details>

1. **I describe the card.** "Christmas card, watercolor cabin in the snow, room at the top for the greeting."
2. **The GPU makes four drafts.** On my RTX 5060 Ti that takes about 12 seconds per image.
3. **I choose.** This is the part I don't hand over. Claude can suggest one, but I'm the art director.
4. **The pick is enlarged to print size** (1650 × 2550 pixels, 5.5 × 8.5 inches at 300 dots per inch) in about 9
   seconds, and placed on the front of the card in GIMP.
5. **I adjust by asking or by hand.** "Make the greeting smaller." "Add a note on the back." Or I just grab the
   text tool myself, because it's a normal GIMP file.
6. **One command makes a two-page PDF** (outside, inside) ready for two-sided printing on cardstock at home.

{% include figure.liquid loading="lazy" path="assets/img/local-canva/01-four-drafts.jpg" class="img-fluid rounded z-depth-1" %}
<div class="caption">The four drafts from one prompt. I picked the third because it had the most open sky for the
greeting. All four took 50 seconds together.</div>

## Privacy, control and cost

Yes, this takes setup: an evening of installing tools, where an online design app takes minutes. What you get back
is control. The cards I make most are for family, built from family photos, and with this workflow those photos
never go to a design platform's servers.

{% include figure.liquid loading="lazy" path="assets/img/local-canva/04-privacy.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Same card, two routes. With an online app your photos go to its servers and the finished card
lives in your account there. Here they stay in a folder on your own computer from start to finish.</div>

One honest caveat: Claude itself runs in the cloud. It sees what I type, and any image I ask it to look at. For
private photos I don't ask it to look. I tell it the file name, and it places the photo in GIMP straight from my
disk, so the picture itself never leaves the PC.

| | Online design app | This workflow |
|---|---|---|
| Subscription | Canva Pro: \\$144 a year for one person ([US price](https://www.canva.com/pricing/)) | \\$0 for the design tools: GIMP, ComfyUI, Krita and the models are free |
| Hardware | Any computer with a browser | A graphics card with 12–16 GB of memory (mine is a 16 GB RTX 5060 Ti) |
| AI help | Built into the app | A Claude plan for the assistant; image generation runs on my own GPU |
| Your photos | Uploaded to their servers | Stay on your PC |
| Your cards | In your account on their site | Standard files in your own folders |
| Setup | Minutes | An evening |

**It also saves AI usage.** Generating pictures is the expensive part of AI design. Here Claude never makes a single
pixel: it sends a prompt of about 30 words to the model on my GPU and gets back a file name. Four drafts cost a
little electricity, not tokens or per-image fees, so I can make twenty drafts to find the right one without
watching a meter.

**The cloud is still there when it earns its place.** Some images are beyond a local model: accurate lettering in
the artwork, or a busy scene with several specific people and objects. For those, a hosted image model such as
Google's Nano Banana does better. I treat that as a deliberate exception for non-private images, not the default.

## Learning the tool still matters

I'm not a trained designer, and Claude doesn't make me one. What changed is how I ask. Once I knew GIMP's basics
(layers, safe margins, a fold line, why a 300 dpi image matters) my requests got short and specific: "put the photo
in a rounded box under the greeting and keep the faces in frame" instead of "make it look nice." Canva taught me
what a good card looks like; a little GIMP taught me the words to ask for one.

## Packaged so it's repeatable

The whole setup is now a Claude Code *skill*: a folder of instructions and small scripts that any future session
picks up. It knows my card sizes (the 5 x 7 I use most, a top-fold version, and the letter-size half fold), my
project folders, and my printer. It also enforces one rule in code: **my family photos never leave this computer.**
Claude runs in the cloud, so it never looks at them. A small face detector running on my own processor reports where
the faces are, Claude places the photo by those numbers, and I check the result in GIMP. The preview command refuses
to export any page that contains one of my photos.

## What it replaced

| The online app's feature | My local version |
|---|---|
| Templates | A folder of card templates with the fold and safe margins already marked |
| AI image generation | Stable Diffusion XL on my GPU, two free models (one for illustrations, one for photo-like images) |
| AI edit and erase | Krita, another free editor, with an AI plugin: select an area, describe the change |
| Upscaling | An upscaling model that runs on the same GPU |
| Download as PDF | One command |
| Print | My home inkjet and a pack of cardstock |

## The parts that need care

**The AI can run code inside GIMP.** That's what makes it useful, and it's also a real permission to give out.
Before installing the plugin I read through its code: it only listens on my own computer, it refuses requests that
look like they came from a web page, and it's off until I start it from GIMP's menu. I start it when I'm making
cards and stop it when I'm done.

**Image models can't spell.** Ask one for "Merry Christmas" and you'll get something close but wrong. Every word on
my cards is ordinary text added in GIMP, and the image prompt always asks for *no* text.

**It takes a capable graphics card.** The models fill about 26 GB of disk, and generating an image uses about 7 GB
of the card's 16 GB of memory. An older card works, just slower.

**It's still my card.** The AI drafts and does the fiddly layout work. I decide what goes out with my name on it.

## Why I like it

The work stays in folders I own, in a standard file format I can open in ten years. Family photos never leave the
house. Nothing costs more per card than ink and paper. And the part I used to dread, nudging text and resizing
pictures to fit a fold line, is now a sentence.

If you'd like to try it, the tools are all free: [GIMP](https://www.gimp.org),
[ComfyUI](https://github.com/comfyanonymous/ComfyUI), [Krita](https://krita.org) with the
[AI Diffusion plugin](https://github.com/Acly/krita-ai-diffusion), and the
[GIMP MCP plugin](https://github.com/gimp-mcp/gimp-mcp) that lets an assistant drive GIMP.
