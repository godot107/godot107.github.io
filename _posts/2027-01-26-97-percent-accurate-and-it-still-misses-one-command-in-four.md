---
layout: post
title: "97% accurate, and it still misses one command in four"
date: 2027-01-26 09:00:00-0600
description: "Small neural networks that recognise spoken words (RNN, CNN, transformer), tested the way a device would use them instead of on a leaderboard."
tags: data-science
categories: project
giscus_comments: true
related_posts: true
thumbnail: assets/img/audio-kws/results_accuracy_vs_params.png
og_image: https://willieman.com/assets/img/og/97-percent-accurate-and-it-still-misses-one-command-in-four.png
---

*Small neural networks that recognise spoken words, tested the way a device would use them.*

Say "Hey Google" or "Alexa" and a small model on the device has to decide, many times a second, whether you
just said its word. That model can't be big: it runs all the time, on a cheap chip, on battery. So the question
I wanted to answer sounds simple. **How far does a small recurrent network get at recognising spoken words, and
what do bigger or different models really buy you?**

The usual way to answer that is a leaderboard: one test set, one accuracy number, and the bigger model wins by
a point. I wanted the parts the leaderboard skips. Does the model really use the order of the sounds? Does it
cope with background noise it never heard? And, most of all, does a model that is 97% accurate on neat
one-second clips still work when it has to listen to a continuous stream of ordinary talk?

Code, results and an executed notebook: [github.com/godot107/audio-kws](https://github.com/godot107/audio-kws).

{% include figure.liquid loading="eager" path="assets/img/audio-kws/workflow.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Three kinds of model hear the same spoken words, and each is tested the way a device would use it, not only on one accuracy number.</div>

<details><summary>Text version of the diagram</summary>

Speech → features → small RNN / CNN / transformer → tested like a device

</details>

## The setup

The data is Google's **Speech Commands** (Warden, 2018): 105,835 one-second recordings of 35 words ("yes",
"no", "up", "down", the digits, a few names and nouns) from 2,618 people. The official test list holds
11,005 clips from 250 people who never appear in training, so every score below is for **voices the model has
never heard**.

Every model gets the same input: a *log-mel spectrogram*, which is a picture of the sound with time going
across (101 slices of 10 milliseconds) and pitch going up (40 bands). Three small models, each trained on a
GTX 1660 graphics card in a few minutes:

- **GRU** and **LSTM**: two kinds of *recurrent* network, which read the 101 slices one at a time, in order,
  like reading a sentence word by word. About 440,000 and 580,000 numbers to learn.
- **Small CNN**: a *convolutional* network that looks at the whole picture at once, the way image models do.
  About 290,000 numbers.

For scale I also scored a published **Audio Spectrogram Transformer** (Gong et al., 2021), a large model
already trained on this dataset by its authors: 85 million numbers, about 300 times bigger. As a floor, a
**logistic regression** sees only the average of each pitch band, with no sense of order at all.

## 1. On clean clips, the small models tie

| Model | Accuracy on new voices | Size | CPU time per clip |
|---|---|---|---|
| Guessing | 2.9% | | |
| Logistic regression (no time order) | 39.3% | 1k | |
| GRU | 96.7% | 436k | 9.1 ms |
| LSTM | 96.8% | 579k | 2.9 ms |
| Small CNN | 97.1% | 291k | 4.3 ms |
| Transformer (published) | 98.0% | 85,395k | 342 ms |

{% include figure.liquid loading="eager" path="assets/img/audio-kws/results_accuracy_vs_params.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Accuracy against model size</div>

The three small models land within half a point of each other. The transformer adds about one point, for
150 to 300 times the size and 40 to 120 times the computing time on one CPU core.

So, is a recurrent network enough? On clean audio, yes.

## 2. They really do listen in order

A fair suspicion: maybe the model just recognises the *mix* of sounds in a word, not their order. To check, I
took every test clip and shuffled its 101 time slices, so the same sounds come in random order.

{% include figure.liquid loading="eager" path="assets/img/audio-kws/results_frame_shuffle.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Frame shuffle</div>

Every trained model collapsed, from about 97% to 20–26%. That is *below* the 39% of the logistic regression,
which never used order in the first place. The models depend on order. "Tree" and "three", or "four" and
"forward", contain nearly the same sounds; when to expect each one is part of what the model learned.

## 3. No leak this time

In an earlier project ([pet-cnn](https://github.com/godot107/pet-cnn)) and a sister one on facial expressions, a careless
split, with the same people in training and test, made the model look far better than it was. So I trained the
same models on a random split, where 2,281 of 2,294 test voices also appear in training.

The scores did not move: 96.5% for the GRU and 96.4% for the CNN, no higher than on new voices (on a different
test set, so this is not a paired comparison). With
thousands of speakers each saying short single words, the models learn the words, not the voices. Worth
checking every time; not always a problem.

## 4. Noise is where the models differ

The dataset ships six recordings of background noise: running water, dishes, a cat, an exercise bike, white
and pink noise. I mixed them into the test clips at increasing loudness, up to "as loud as the speech" (0 dB).

{% include figure.liquid loading="eager" path="assets/img/audio-kws/results_noise.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Noise sweep</div>

Here the tie breaks. At equal loudness the CNN keeps 76% on average; the GRU keeps 57% and the LSTM 50%. White
noise, a hiss across all pitches, is the worst case for the recurrent models.

None of the models had heard noise during training. So next I trained each one with noise, but only three of
the six recordings (dishes, the bike, white noise). The other three (the cat, the tap, pink noise) stayed
locked away as the test. To check that differences between models weren't luck, each model was trained three
times from different random starting points.

| Model | Clean | Clean, noise-trained | Unseen noise at 0 dB | Same, noise-trained |
|---|---|---|---|---|
| GRU | 96.8% | 96.4% | 62.5% | **85.7%** |
| LSTM | 96.7% | 96.4% | 56.7% | **85.9%** |
| Small CNN | 97.2% | 96.2% | 78.0% | **88.2%** |

{% include figure.liquid loading="eager" path="assets/img/audio-kws/results_noise_training.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Noise training</div>

Training with noise was the biggest improvement in the project: +23 points for the GRU and +29 for the LSTM, in
noise they had never heard, for less than a point on clean audio. It even helped on the cat (59% to 80% for the
GRU), which sounds like nothing in the training noise.

The three repeats also sharpened the comparison. Run-to-run variation on clean audio is only about 0.1 points,
so the CNN's 0.4-point lead is real (95% interval 0.2 to 0.6 points), and it is 2 to 2.5 points ahead in noise.
The GRU and LSTM can't be told apart.

## 5. The test that matters: listening all the time

Everything so far hands the model one tidy clip, with the word roughly in the middle. A device doesn't get
that. It hears a continuous stream and has to decide *when* a word was said. The dataset's own paper made
this point and ran a ten-minute streaming check. Leaderboards kept the one-clip number anyway.

So I built that. Every test clip was laid end to end, with half-second to two-second pauses, over one of the
three unseen noises: about 6.8 hours of audio per condition, at two noise levels. A one-second window slides
along it every tenth of a second, and the model scores each window. Ten words count as **commands** (yes, no,
up, down, left, right, on, off, stop, go); the other 25 are things the device should ignore. When a command's
score passes a threshold, the device "fires". If that firing doesn't match the command actually being said,
it is a **false alarm**.

Raising the threshold means fewer false alarms but more missed commands. This chart shows the whole trade-off:

{% include figure.liquid loading="eager" path="assets/img/audio-kws/results_streaming.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Streaming</div>

Share of commands caught, if false alarms are held to 10 per hour (mean of three runs):

| Model | Quiet room (speech 20 dB above noise) | Noisy (5 dB above) |
|---|---|---|
| GRU, clean-trained | 80% | 36% |
| LSTM, clean-trained | 76% | 32% |
| CNN, clean-trained | 86% | 50% |
| GRU, noise-trained | **90%** | 66% |
| LSTM, noise-trained | **90%** | 66% |
| CNN, noise-trained | 89% | **69%** |

Four things stand out.

**97% on clips is not 97% on a stream.** Even ten false alarms an hour, which would drive you mad in real life,
costs the best model one command in ten in a quiet room and a third of them in noise. At one false alarm per
hour, about two-thirds of commands get through in quiet. The one-second-clip accuracy says almost nothing
about this.

**The false alarms come from speech, not from noise.** At usable thresholds, the model almost never fires
during the pauses, even with a cat meowing. It fires while someone says a *different*, similar-sounding word.
For the noise-trained GRU in a quiet room, the most common were "left" heard in "learn", "stop" in "dog",
"off" in "on" or "up", and "no" or "go" in "down". The clip test counts these confusions too, but a stream
gives each one many chances to fire, as the window slides across the word.

**The CNN's advantage seemed to have been hidden.** On clean clips it led by 0.4 points. In the stream, trained on clean
audio, it catches 5.5 points more than the GRU in quiet and 15 points more in noise. My guess is that looking at the whole
picture at once copes better with a word sitting off-centre than reading it in order, but I haven't tested that.
Hold that thought; section 7 turns it around.

**Noise training closes that gap.** After noise training the three models are within noise of each other in
the stream (−0.8 points in quiet, 95% interval −3.3 to +1.7). And noise training adds even more here than on
clips: +31 points for the GRU in noise.

## 6. A fix that didn't work

The obvious next step: if the stream is the real test, train on the stream. I re-trained every model (three
times each) on one-second windows with the word *anywhere* in them, not just near the middle. I also gave
each model a 36th answer, "none", trained on windows holding at most a fifth of a word, or only noise.

It didn't help. At ten false alarms an hour, the stream-trained models caught between 0.8 points more and 5
points fewer commands than plain noise training. Only one gap, the GRU in a quiet room (−2.0 points), was
clearly outside run-to-run noise, and that one went the wrong way. They also lost about half a point on clips.
The new training *did* cut false alarms at the loosest thresholds, from 371 to 254 an hour during other words for the GRU.
But nobody would run a device at that setting.

In hindsight the diagnosis above predicted this. The fix targeted words cut in half and noise, and those
weren't what caused the false alarms. The ones that survive at usable settings are whole, similar-sounding words. A
"none" answer doesn't teach a model to tell "left" from "learn". That would take training on those confusable
pairs, or on real conversation full of words the device doesn't know.

## 7. Words it has never heard

Everything so far had a hidden kindness. The "other words" in the stream were the 25 non-command words of the
dataset, and the models had trained on all of them. A real device mostly hears words it has never been taught:
"the", "kitchen", "Tuesday".

So I added that. LibriSpeech (Panayotov et al., 2015) is a collection of people reading audiobooks aloud. I
took 7.2 hours of it and removed every sentence containing a command or a word that sounds like one ("know",
"write"). I set it to the same loudness, over the same unseen noises, with the same pauses. Here nothing should
ever fire, so every firing is a false alarm.

At the setting that gave 10 false alarms an hour on the known words, this ordinary speech set them off **48 to
113 times an hour** in a quiet room: 5 to 11 times more. The known-word test had badly understated the
problem.

Choose the threshold so that unfamiliar speech triggers at most 10 false alarms an hour, and see how many
commands still get through (noise-trained models, mean of three runs):

| Model | Quiet room | Noisy |
|---|---|---|
| GRU | **75%** | **49%** |
| LSTM | 72% | 46% |
| CNN | 59% | 32% |

**The ranking flips.** The CNN, which led or tied on every known-word test, is now 15 points behind the GRU in
quiet (95% interval 11 to 20 points) and 18 behind in noise. It is quicker to mistake unfamiliar words for
commands. The recurrent models, reading the sound in order, seemed better at saying "that wasn't one of
mine". (Section 9 tells a different story.) The "none" answer from section 6 still didn't help.

Or is it? The audiobooks differ from Speech Commands in two ways at once. The words are new, and so is the
recording: whole sentences with the words running together, read into other microphones in other rooms. To pull
these apart, I re-trained every model without 10 of its 25 non-command words (*bed, bird, dog, forward, house,
marvin, seven, six, three, two*). Then I played it those 10 words, recorded exactly like the rest.

New words are expensive for every model. At the 10-an-hour setting, 3 to 6 in every 100 held-out words set off a
command, about ten times as many as for the non-command words the models had trained on. But this time **the CNN
was no worse than the GRU**: 3.4 false alarms per 100 new words against the GRU's 4.0, and with new words held
to 10 false alarms an hour it caught 75% of commands against 67% in quiet and 52% against 53% in noise.
The intervals are wide, but they rule out a gap anywhere near the 15 to 18 points of the audiobook test.

So the CNN isn't bad at unknown words as such. It is thrown by something about how the audiobook speech sounds.
These tests can't say which part (the running speech, the microphones, the rooms), and a real device faces all
of them.

As a last look inside, here is where the GRU's attention goes. The attention layer gives each tenth of a second
a weight for how much it counts toward the answer:

{% include figure.liquid loading="eager" path="assets/img/audio-kws/results_attention.png" class="img-fluid rounded z-depth-1" %}
<div class="caption">Attention</div>

It locks onto a short stretch, a tenth to a fifth of a second, inside each word, and ignores the silence. (Because
the GRU reads in both directions, that stretch already carries the whole word; it is where the model gathers
its evidence, not all that it hears.)

## 8. Teaching it what to ignore

Section 6's "none" answer failed because it taught the models to ignore the wrong things: half-words and
noise. The audiobook test showed what they really need to ignore, which is other people talking.

So I tried "none" once more, this time meaning *ordinary speech*. For a quarter of the training clips, I swapped
in a one-second piece from a different set of audiobooks (other readers, other books, never used in the test)
and labelled it "none". Same models, same noise training, three runs each:

| Model | Commands caught, audiobooks held to 10 false alarms/hour, quiet: before → after | Noisy: before → after |
|---|---|---|
| GRU | 75% → **92%** | 49% → **76%** |
| LSTM | 72% → 91% | 46% → 72% |
| CNN | 59% → 90% | 32% → 70% |

This is the biggest improvement since noise training: 17 to 38 points, all well outside the run-to-run
variation. At the setting that gives 10 false alarms an hour on known words, the audiobooks now set off 3 to 5
an hour instead of 68 to 79.

It has a price. The models lose about half a point on single clips, and in loud noise the recurrent models
catch about 6 points fewer commands on the known-word stream. Saying "none" more often costs some real
commands. The CNN gains the most and nearly closes the gap: it ends 3 points behind the GRU in quiet and 6 in
noise.

A caution: the training pieces and the test are both audiobooks. Some of the gain may be the models learning
what audiobooks sound like. The next section checks.

## 9. Real conversation

Audiobooks are tidy: one careful reader, a good microphone, no interruptions. Meetings are not. So I ran the
same test on 5.9 hours of real meetings from the AMI corpus (Carletta et al., 2005): four people around a table
with headset microphones, talking over each other, laughing, saying "yeah" constantly. I cut out every command,
sound-alike and half-finished word, which removed about 2,800 of them. (People say "on", "no", "right" and "go"
all the time. A device in a real room hears its own commands not meant for it, which is a problem this test
doesn't even count.)

Meetings set off more false alarms than audiobooks: 108 to 121 an hour, against 68 to 79, at the same setting.
And the "ignore speech" training helped about half as much:

| Model | Commands caught, meetings held to 10 false alarms/hour, quiet: before → after | Noisy: before → after |
|---|---|---|
| GRU | 54% → 63% | 33% → 51% |
| LSTM | 53% → 66% | 30% → 44% |
| CNN | 55% → **78%** | 30% → 48% |

At the setting that gives 10 false alarms an hour on known words, meetings still trigger 31 to 42 an hour after
the training, where audiobooks dropped to 3 to 5. So part of section 8's gain was the models learning what
audiobooks sound like.

And the ranking from section 7 doesn't hold. On meetings, the noise-trained CNN and GRU are tied, and after the
"ignore speech" training the CNN is ahead in quiet (78% against 63%, though the interval is wide). The GRU's edge
was an audiobook effect. (One honest wrinkle: meetings push the threshold so high that one step of my threshold
grid moves the GRU's result by up to 20 points, so its three runs disagree: 48% to 70%. The CNN's runs agree.)

## 10. Listening one frame at a time

Every model so far re-reads a whole second of sound every tenth of a second, so each moment of audio gets
processed ten times. A recurrent network doesn't have to work that way. Run it in one direction only, and it
can carry its memory forward and give an answer after every 10 ms frame, doing each piece of sound once. That
is roughly 17 times less arithmetic per decision, which matters on a battery.

My first attempt failed badly: it caught 10% of commands. I had trained it on two-second snippets with one word
each, and on a continuous stream its memory drifted somewhere it had never been, because it had never heard
one word follow another. Wiping its memory every second or two brought most of the performance back, which
confirmed the diagnosis. So I retrained it on six-second snippets with three items in a row (words, audiobook
pieces, silences).

That worked much better, but not well enough. At 10 false alarms an hour it caught **50%** of commands in quiet
and 19% in noise, against 88% and 61% for the windowed GRU with the same training. It almost never fired on the
audiobooks, but mostly because it rarely fired at all; what held it back was confusing similar commands and
words. Making it competitive would take more work (a bigger network, a different way of scoring its answers),
and I've left that as an open question. The cheap version is not free.

## What I'd tell someone building one

1. **Diagnose before you fix.** Counting *which* words caused false alarms would have told me in ten minutes
   that the three-hour stream-training run was aimed at the wrong problem. Once I knew the problem was other
   speech, the fix aimed at it gained 17 to 38 points.
2. **Test the way the product runs, including what it should ignore, and with more than one kind of it.** The
   ranking changed three times: the CNN pulled ahead on a stream of known words, fell well behind on audiobooks, then
   caught up again on meetings. The scale changed too: from three commands in a hundred missed to about one in four.
3. **Teach it what to ignore, with the kind of sound it will meet.** A "none" answer for half-words and noise did
   nothing. A "none" answer built from audiobooks gained 17 to 38 points on audiobooks, but only about half that
   on meetings.
4. **Train with noise, and test with different noise.** Holding back half the noise recordings is cheap, and it
   is the only way to know whether the improvement will carry over.
5. **Repeat runs before you believe a small gap.** Three repeats turned "tied" into "the CNN is 0.4 points
   ahead, for sure", and turned "15 points ahead in the stream" into "tied, once both are noise-trained".
6. **Train a streaming model on streams.** A frame-by-frame model that only ever saw one word at a time came
   apart on a continuous stream.
7. **A recurrent network is enough, but not better.** The GRU matched the CNN on known words, beat it on
   audiobooks and tied it on meetings. Neither design wins everywhere, so choose by what the device will hear. The
   big transformer's extra point on clips costs 300 times the size.

## Limits

- **One kind of conversation.** The meetings were recorded on headset microphones; a TV or a far-off voice across
  a room could be different again. The "caught" numbers in sections 7 to 9 count only the false alarms from that
  test's speech; a device would also have the known-word ones.
- **The "ignore speech" training used audiobooks** (other readers and books); training it on varied speech might
  carry over to conversation better.
- **One dataset, single words on cue.** Speech Commands was recorded by volunteers saying single words into their own
  microphones. Far-field audio across a room would be harder.
- **One false alarm per hour is a coarse number here:** each 6.8-hour condition allows only about seven.
- **Three repeats is the minimum** for an interval, and the intervals are correspondingly wide.
- **CPU speed depends on the software.** The GRU was three times slower than the larger LSTM in repeated
  measurements, which points at PyTorch's CPU code rather than the design.

## Data and credit

Pete Warden, *Speech Commands: A Dataset for Limited-Vocabulary Speech Recognition* (2018), CC BY 4.0.
Vassil Panayotov, Guoguo Chen, Daniel Povey and Sanjeev Khudanpur, *LibriSpeech: an ASR corpus based on public
domain audio books* (ICASSP 2015), CC BY 4.0; dev-clean and test-clean as unfamiliar speech, train-clean-100 for
the "ignore speech" training.
Jean Carletta et al., *The AMI Meeting Corpus* (2005), CC BY 4.0; the 16 test meetings, used only as conversation
to ignore.
Yuan Gong, Yu-An Chung and James Glass, *AST: Audio Spectrogram Transformer* (Interspeech 2021); checkpoint
`MIT/ast-finetuned-speech-commands-v2`, scored, not retrained.
