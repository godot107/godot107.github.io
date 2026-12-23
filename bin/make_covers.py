#!/usr/bin/env python3
"""Square cover images (1000x1000) for posts: one big, real number or picture, readable at LinkedIn-card size.

Each cover is used as the post's `thumbnail` (blog list) and, via bin/make_og_cards.py, as the right-hand
panel of its 1200x630 LinkedIn card. Every number drawn here is quoted from the post itself.

    python bin/make_covers.py            # all covers
    python bin/make_covers.py great-war  # one
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W = H = 1000
S = 2  # supersample
BG, INK, MUTED = (243, 245, 249), (24, 28, 36), (96, 103, 116)
BLUE, RED, GREEN, ORANGE, GREY = (46, 111, 216), (210, 69, 59), (31, 138, 80), (214, 120, 20), (178, 186, 198)
NOTO = Path("/usr/share/fonts/truetype/noto")


def F(size, bold=True):
    return ImageFont.truetype(str(NOTO / ("NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf")), int(size * S))


def canvas(tag):
    im = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(im)
    d.text((60 * S, 56 * S), tag.upper(), font=F(26), fill=BLUE)
    return im, d


def save(im, rel):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    im.resize((W, H), Image.LANCZOS).save(out)
    print("wrote", rel)


def P(*xy):
    return tuple(v * S for v in xy)


# --------------------------------------------------------------------------- posts
def great_war():
    data = json.loads((ROOT.parent / "family-tree/docs/story/data.json").read_text())["cousins_war"]
    sparse = {s.split(" (")[0] + "|" + s.split("(")[1].rstrip(")") for s in data["sparse"]}
    mons = [m for m in data["monarchs"] if f"{m['name']}|{m['country']}" not in sparse]
    assert len(mons) == 16
    im, d = canvas("1914 · sixteen monarchs")
    cx, cy, r = 500, 540, 300
    pos = {}
    order = [m for m in mons if m["side"] == "Allies"] + [m for m in mons if m["side"] == "Neutral"] + \
            [m for m in mons if m["side"] == "Central Powers"]
    for i, m in enumerate(order):
        a = -math.pi / 2 + 2 * math.pi * i / len(order)
        pos[m["id"]] = (cx + r * math.cos(a), cy + r * math.sin(a))
    side = {m["id"]: m["side"] for m in mons}
    ids = list(pos)
    enemy = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            if {side[a], side[b]} == {"Allies", "Central Powers"}:
                enemy.append((a, b))
            else:
                d.line(P(*pos[a], *pos[b]), fill=GREY, width=2 * S)
    for a, b in enemy:
        d.line(P(*pos[a], *pos[b]), fill=RED, width=4 * S)
    col = {"Allies": BLUE, "Central Powers": RED, "Neutral": MUTED}
    for m in order:
        x, y = pos[m["id"]]
        d.ellipse(P(x - 16, y - 16, x + 16, y + 16), fill=col[m["side"]], outline="white", width=4 * S)
    for name in ("George V", "Wilhelm II", "Nicholas II"):
        m = next(m for m in order if m["name"] == name)
        x, y = pos[m["id"]]
        ang = math.atan2(y - cy, x - cx)
        lx, ly = x + 34 * math.cos(ang), y + 34 * math.sin(ang)
        anchor = ("l" if math.cos(ang) > 0.3 else "r" if math.cos(ang) < -0.3 else "m") + ("b" if math.sin(ang) < -0.5 else "m")
        d.text(P(lx, ly), name, font=F(24), fill=INK, anchor=anchor)
    d.rounded_rectangle(P(330, 455, 670, 625), 24 * S, fill="white")
    d.text(P(500, 515), "120 / 120", font=F(64), fill=INK, anchor="mm")
    d.text(P(500, 580), "pairs related", font=F(28, False), fill=MUTED, anchor="mm")
    for i, (lab, c) in enumerate([("Allies", BLUE), ("Central Powers", RED), ("Neutral", MUTED)]):
        d.ellipse(P(620 + 0, 110 + i * 34, 640, 130 + i * 34), fill=c)
        d.text(P(652, 120 + i * 34), lab, font=F(22, False), fill=INK, anchor="lm")
    d.text(P(60, 935), "Red: the 15 pairs whose countries fought. All related.", font=F(27, False), fill=INK, anchor="lm")
    save(im, "assets/img/family-tree/cover.png")


def congress_417():
    im, d = canvas("U.S. House · energy votes")

    def bar(y, title, yes, no, note):
        d.text(P(60, y), title, font=F(34), fill=INK, anchor="lm")
        x0, x1 = 60, 940
        split = x0 + (x1 - x0) * yes / (yes + no)
        d.rounded_rectangle(P(x0, y + 40, x1, y + 130), 18 * S, fill=RED)
        d.rounded_rectangle(P(x0, y + 40, split, y + 130), 18 * S, fill=GREEN)
        if split < x1 - 30:
            d.rectangle(P(split - 20, y + 40, split, y + 130), fill=GREEN)
        d.text(P(x0 + 26, y + 85), f"{yes} yes", font=F(40), fill="white", anchor="lm")
        d.text(P(x1 + 0, y + 170), note, font=F(27, False), fill=MUTED, anchor="rm")
        d.text(P(x0, y + 170), f"{no} no", font=F(30), fill=RED, anchor="lm")

    bar(190, "GRID Power Act", 216, 206, "a party-line split")
    bar(520, "Data-center power costs", 417, 3, "almost everyone agreed")
    d.text(P(60, 935), "83% of energy votes split on party lines. Not this one.", font=F(27, False), fill=INK, anchor="lm")
    save(im, "assets/img/congress-issues/cover.png")


def factions():
    im, d = canvas("PCA vs the standard ideology scores")
    rows = [("All members", 0.97, GREY), ("Within Republicans", 0.82, RED), ("Within Democrats", 0.52, BLUE)]
    for i, (lab, v, c) in enumerate(rows):
        y = 220 + i * 210
        d.text(P(60, y), lab, font=F(34), fill=INK, anchor="lm")
        d.rounded_rectangle(P(60, y + 40, 940, y + 120), 16 * S, fill=(226, 230, 237))
        d.rounded_rectangle(P(60, y + 40, 60 + 880 * v, y + 120), 16 * S, fill=c)
        d.text(P(60 + 880 * v - 24, y + 80), f"{v:.2f}", font=F(46), fill="white", anchor="rm")
    d.text(P(60, 880), "Separating the parties is the easy part.", font=F(32), fill=INK, anchor="lm")
    d.text(P(60, 932), "Correlation with DW-NOMINATE, 118th House", font=F(26, False), fill=MUTED, anchor="lm")
    save(im, "assets/img/ideology-clusters/cover.png")


def eval_lab():
    im, d = canvas("1 case in 100 is positive")
    for i, (lab, sub, c) in enumerate([("My model", "trained, tuned", BLUE), ("Always says \"no\"", "does nothing", GREY)]):
        x0 = 60 + i * 450
        d.rounded_rectangle(P(x0, 200, x0 + 430, 700), 28 * S, fill="white", outline=(220, 225, 233), width=3 * S)
        d.rounded_rectangle(P(x0, 200, x0 + 430, 226), 0, fill=c)
        d.text(P(x0 + 215, 330), lab, font=F(36), fill=INK, anchor="mm")
        d.text(P(x0 + 215, 380), sub, font=F(26, False), fill=MUTED, anchor="mm")
        d.text(P(x0 + 215, 520), "99.0%", font=F(96), fill=c if i == 0 else MUTED, anchor="mm")
        d.text(P(x0 + 215, 610), "accuracy", font=F(30, False), fill=MUTED, anchor="mm")
    d.text(P(500, 790), "Same score.", font=F(48), fill=INK, anchor="mm")
    d.text(P(500, 860), "Accuracy can't tell your model from doing nothing.", font=F(27, False), fill=MUTED, anchor="mm")
    save(im, "assets/img/eval-lab/cover.png")


def ab_test():
    im, d = canvas("Same real effect, three test runs")
    x0, x1, zero = 120, 900, 120
    scale = (x1 - x0) / 25  # points 0..25
    true_x = x0 + 12 * scale
    runs = [("Run 1", 12.05, 4.6, 19.5, GREEN, "significant"), ("Run 2", 5.6, -1.9, 13.1, ORANGE, "inconclusive (p = 0.14)"),
            ("Run 3", 18.6, 11.1, 26.1, GREEN, "significant, overshoots")]
    d.line(P(true_x, 170, true_x, 760), fill=INK, width=3 * S)
    d.text(P(true_x, 790), "true lift: +12 points", font=F(28), fill=INK, anchor="mm")
    for i, (lab, m, lo, hi, c, note) in enumerate(runs):
        y = 260 + i * 180
        lo_x, hi_x = max(x0 - 60, x0 + lo * scale), min(x1 + 60, x0 + hi * scale)
        d.line(P(lo_x, y, hi_x, y), fill=c, width=8 * S)
        d.ellipse(P(x0 + m * scale - 22, y - 22, x0 + m * scale + 22, y + 22), fill=c, outline="white", width=4 * S)
        d.text(P(60, y - 58), f"{lab}: +{m:g}", font=F(32), fill=INK, anchor="lm")
        d.text(P(940, y - 58), note, font=F(26, False), fill=c, anchor="rm")
    d.text(P(60, 935), "\"Not significant\" means \"too small to measure\", not \"no effect\".", font=F(27, False), fill=INK, anchor="lm")
    save(im, "assets/img/ab-lab/cover.png")


def fpa():
    im, d = canvas("Netflix SEC filings · automated controls")
    d.text(P(500, 330), "$1.83 billion", font=F(120), fill=RED, anchor="mm")
    d.text(P(500, 440), "error, in a number that looked reasonable", font=F(34, False), fill=INK, anchor="mm")
    d.rounded_rectangle(P(140, 540, 860, 700), 24 * S, fill="white", outline=(220, 225, 233), width=3 * S)
    d.text(P(500, 590), "Control: pretax - tax = net income", font=F(32), fill=INK, anchor="mm")
    d.text(P(500, 650), "FAILED: the pipeline stopped", font=F(34), fill=RED, anchor="mm")
    d.text(P(500, 800), "5 defects I would not have found by reading the code", font=F(34), fill=INK, anchor="mm")
    save(im, "assets/img/auditable-fpa-forecast/cover.png")


def bank_warning():
    im, d = canvas("Silicon Valley Bank · 2022 Q4 report")
    cards = [("2008 credit model", "bad loans, capital", "#3,746", "among the safer banks", GREY),
             ("Rates-and-run rule", "bond losses x uninsured deposits", "#70", "riskiest 2%", RED)]
    for i, (lab, sub, rank, note, c) in enumerate(cards):
        x0 = 60 + i * 450
        d.rounded_rectangle(P(x0, 190, x0 + 430, 700), 28 * S, fill="white", outline=(220, 225, 233), width=3 * S)
        d.rounded_rectangle(P(x0, 190, x0 + 430, 216), 0, fill=c)
        d.text(P(x0 + 215, 310), lab, font=F(34), fill=INK, anchor="mm")
        d.text(P(x0 + 215, 358), sub, font=F(24, False), fill=MUTED, anchor="mm")
        d.text(P(x0 + 215, 500), rank, font=F(104), fill=MUTED if i == 0 else c, anchor="mm")
        d.text(P(x0 + 215, 600), f"of 4,773 · {note}", font=F(26, False), fill=MUTED, anchor="mm")
    d.text(P(500, 790), "Same public report.", font=F(48), fill=INK, anchor="mm")
    d.text(P(500, 860), "The warning was in lines the 2008 playbook didn't read.", font=F(27, False), fill=MUTED, anchor="mm")
    save(im, "assets/img/bank-early-warning/cover.png")


def loan_files():
    im, d = canvas("Reading a failed bank's loan files")
    rows = [("Hand-written rules, at the next bank", 0.0, "0%", RED),
            ("Trained model, at banks it never saw", 0.96, "96–99.7%", GREEN)]
    for i, (lab, v, txt, c) in enumerate(rows):
        y = 230 + i * 250
        d.text(P(60, y), lab, font=F(34), fill=INK, anchor="lm")
        d.rounded_rectangle(P(60, y + 45, 940, y + 145), 18 * S, fill=(226, 230, 237))
        if v > 0:
            d.rounded_rectangle(P(60, y + 45, 60 + 880 * v, y + 145), 18 * S, fill=c)
            d.text(P(60 + 880 * v - 26, y + 95), txt, font=F(48), fill="white", anchor="rm")
        else:
            d.text(P(90, y + 95), txt, font=F(48), fill=c, anchor="lm")
        d.text(P(60, y + 185), "of loan values read correctly", font=F(26, False), fill=MUTED, anchor="lm")
    d.text(P(60, 860), "0 wrong values got through.", font=F(40), fill=INK, anchor="lm")
    d.text(P(60, 920), "A person reviewed about 2% of them.", font=F(30, False), fill=MUTED, anchor="lm")
    save(im, "assets/img/failed-bank-docai/cover.png")


def fit(d, text, size, width, bold=True):
    """Largest font up to `size` that keeps `text` inside `width`."""
    while d.textlength(text, font=F(size, bold)) > width * S:
        size -= 1
    return F(size, bold)


def two_cards(tag, cards, head, sub, rel):
    """Two side-by-side cards: (title, subtitle, big word, note, colour) each, plus a takeaway line."""
    im, d = canvas(tag)
    for i, (lab, small, big, note, c) in enumerate(cards):
        x0 = 60 + i * 450
        d.rounded_rectangle(P(x0, 190, x0 + 430, 700), 28 * S, fill="white", outline=(220, 225, 233), width=3 * S)
        d.rounded_rectangle(P(x0, 190, x0 + 430, 216), 0, fill=c)
        d.text(P(x0 + 215, 310), lab, font=fit(d, lab, 42, 390), fill=INK, anchor="mm")
        d.text(P(x0 + 215, 364), small, font=fit(d, small, 28, 390, False), fill=MUTED, anchor="mm")
        d.text(P(x0 + 215, 500), big, font=fit(d, big, 124, 380), fill=c, anchor="mm")
        d.text(P(x0 + 215, 610), note, font=fit(d, note, 30, 390, False), fill=MUTED, anchor="mm")
    d.text(P(500, 790), head, font=fit(d, head, 52, 880), fill=INK, anchor="mm")
    d.text(P(500, 864), sub, font=fit(d, sub, 32, 880, False), fill=MUTED, anchor="mm")
    save(im, rel)


def bars(tag, rows, vmax, head, sub, rel, mark=None):
    """Horizontal bars from zero: (label, value, text, colour) each. `mark` = (value, label) draws a target line."""
    im, d = canvas(tag)
    step = 600 / len(rows)
    for i, (lab, v, txt, c) in enumerate(rows):
        y = 185 + i * step
        d.text(P(60, y), lab, font=fit(d, lab, 38, 880), fill=INK, anchor="lm")
        d.rounded_rectangle(P(60, y + 38, 940, y + 128), 16 * S, fill=(226, 230, 237))
        d.rounded_rectangle(P(60, y + 38, 60 + 880 * v / vmax, y + 128), 16 * S, fill=c)
        d.text(P(60 + 880 * v / vmax - 24, y + 83), txt, font=F(54), fill="white", anchor="rm")
        if mark:
            x = 60 + 880 * mark[0] / vmax
            d.line(P(x, y + 26, x, y + 140), fill=INK, width=5 * S)
            if i == 0:
                d.text(P(940, y), mark[1], font=F(28), fill=INK, anchor="rm")
    d.text(P(60, 832), head, font=fit(d, head, 48, 880), fill=INK, anchor="lm")
    d.text(P(60, 900), sub, font=fit(d, sub, 30, 880, False), fill=MUTED, anchor="lm")
    save(im, rel)


def data_pipeline():
    two_cards("Airflow 3 + dbt · quality gate",
              [("Clean month", "4 of 4 error rules pass", "PASS", "goes on to dbt", GREEN),
               ("Broken month", "5% of zone ids corrupted", "STOP", "never reaches a chart", RED)],
              "Break it on purpose.", "Defenses you have never seen fire are hopes.", "assets/img/airflow-elt/cover.png")


def ai_analyst():
    im, d = canvas("AI financial analyst · one rule")
    rows = [("Claude types a number", "\u201cfell 0.12x to 1.23x\u201d", "REJECTED", RED),
            ("Claude writes a placeholder", "{{current_ratio:2025->2026}}", "PASS", GREEN)]
    for i, (lab, quote, verdict, c) in enumerate(rows):
        y = 150 + i * 310
        d.rounded_rectangle(P(60, y, 940, y + 280), 28 * S, fill="white", outline=(220, 225, 233), width=3 * S)
        d.rectangle(P(60, y + 24, 78, y + 256), fill=c)
        d.text(P(115, y + 55), lab, font=F(36), fill=INK, anchor="lm")
        d.text(P(115, y + 115), quote, font=F(34, False), fill=MUTED, anchor="lm")
        d.text(P(115, y + 205), verdict, font=F(88), fill=c, anchor="lm")
    d.text(P(500, 840), "The AI writes the words.", font=F(50), fill=INK, anchor="mm")
    d.text(P(500, 908), "Python writes every number.", font=F(50), fill=BLUE, anchor="mm")
    save(im, "assets/img/financial-analyst-agent/cover.png")


def drift_alarm():
    two_cards("Same inputs, new meaning",
              [("Drift alarm", "watches inputs (PSI > 0.2)", "0", "alarms in simulation", GREY),
               ("Error alarm", "watches the mistakes", "2\u20135", "batches to catch it", GREEN)],
              "The drift alarm never rang.", "30 simulated runs of each kind of change", "assets/img/retrain-trigger/cover.png")


def partner_gateway():
    two_cards("Partner B changed one field's units",
              [("What the API said", "every single request", "200", "OK", GREEN),
               ("What went wrong", "average price error", "$66k", "per house", RED)],
              "The worst failures return 200 OK.", "No security check can see this one.", "assets/img/partner-gateway/cover.png")


def first_trace():
    two_cards("AI analyst · first production trace",
              [("The checks", "every one of them", "PASS", "memo published", GREEN),
               ("Reading the trace", "start to finish", "4", "mistakes", RED)],
              "I read what it actually did.", "3 of 12 earlier memos had the same problems.",
              "assets/img/financial-analyst-agent/cover-trace.png")


def inbox_keys():
    im, d = canvas("My local AI chief of staff")
    cols = [("CAN", ["Read email", "Read messages", "Read task board", "Write a brief"], GREEN),
            ("CAN'T", ["Send or reply", "Click", "Buy", "Delete"], RED)]
    for i, (lab, items, c) in enumerate(cols):
        x0 = 60 + i * 450
        d.rounded_rectangle(P(x0, 150, x0 + 430, 740), 28 * S, fill="white", outline=(220, 225, 233), width=3 * S)
        d.rounded_rectangle(P(x0, 150, x0 + 430, 176), 0, fill=c)
        d.text(P(x0 + 215, 265), lab, font=F(92), fill=c, anchor="mm")
        for j, t in enumerate(items):
            d.text(P(x0 + 215, 390 + j * 88), t, font=F(42), fill=INK, anchor="mm")
    d.text(P(500, 822), "It gets my inbox, not the keys.", font=F(50), fill=INK, anchor="mm")
    d.text(P(500, 892), "Runs on my own graphics card, not in a cloud.", font=F(32, False), fill=MUTED, anchor="mm")
    save(im, "assets/img/local-chief-of-staff/cover.png")


def grid_operators():
    im, d = canvas("Forecasting 2025 grid demand · average error")
    rows = [("Texas", 3.2, 2.5), ("Mid-Atlantic", 2.7, 2.5), ("Midwest (a tie)", 2.3, 2.4)]
    for i, (lab, me, op) in enumerate(rows):
        y = 200 + i * 205
        d.text(P(60, y), lab, font=F(36), fill=INK, anchor="lm")
        for j, (v, c, who) in enumerate([(me, GREY, "me"), (op, BLUE, "operator")]):
            y0, x1 = y + 32 + j * 66, 60 + 840 * v / 3.2
            d.rounded_rectangle(P(60, y0, x1, y0 + 58), 12 * S, fill=c)
            ink = INK if j == 0 else "white"
            d.text(P(82, y0 + 29), who, font=F(32), fill=ink, anchor="lm")
            d.text(P(x1 - 20, y0 + 29), f"{v}%", font=F(38), fill=ink, anchor="rm")
    d.text(P(60, 840), "The grid operators win.", font=F(50), fill=INK, anchor="lm")
    d.text(P(60, 906), "My first two \u201cwins\u201d were data problems.", font=F(34, False), fill=MUTED, anchor="lm")
    save(im, "assets/img/grid-mining/cover.png")


def tiny_llm():
    bars("Tiny GPT on Shakespeare · lower is better",
         [("Just counting letters", 2.57, "2.57", GREY), ("My GPT, last snapshot", 2.54, "2.54", RED),
          ("Same GPT, best snapshot", 2.16, "2.16", GREEN)], 2.75,
         "Same model. I kept the best snapshot.", "Bits per character on text it never saw", "assets/img/tiny-llm/cover.png")


def keyword_spotting():
    two_cards("Small speech models",
              [("One tidy clip", "words recognised", "97%", "looks finished", GREY),
               ("Listening nonstop", "commands caught", "75%", "misses one in four", RED)],
              "Test it the way it will be used.", "Quiet room, at most 10 false alarms an hour", "assets/img/audio-kws/cover.png")


def confidence():
    bars("How often does a \u201c95%\u201d interval work?",
         [("Textbook formula (Wald)", 64, "64%", RED), ("One-line change (Wilson)", 92, "92%", GREEN)], 100,
         "Some 95% intervals don't deliver 95%.", "Catching a true 2% rate with 50 trials", "assets/img/stats-lab/cover.png",
         mark=(95, "promised: 95%"))


def error_bars():
    im, d = canvas("Is the Texas demand forecast too high?")
    x = lambda v: 100 + 800 * v / 0.9
    d.line(P(x(0), 180, x(0), 700), fill=GREY, width=4 * S)
    d.text(P(x(0), 725), "0", font=F(28), fill=MUTED, anchor="mm")
    rows = [("Standard error bar", 0.23, 0.67, "79%", RED), ("Allows for streaks", 0.12, 0.77, "94.6%", GREEN)]
    for i, (lab, lo, hi, cov, c) in enumerate(rows):
        y = 360 + i * 265
        d.text(P(125, y - 135), lab, font=F(36), fill=INK, anchor="lm")
        d.text(P(940, y - 135), cov, font=F(76), fill=c, anchor="rm")
        d.line(P(x(lo), y, x(hi), y), fill=c, width=12 * S)
        for v in (lo, hi):
            d.line(P(x(v), y - 32, x(v), y + 32), fill=c, width=12 * S)
        d.ellipse(P(x(0.45) - 24, y - 24, x(0.45) + 24, y + 24), fill=c, outline="white", width=4 * S)
    d.text(P(500, 725), "forecast bias, %", font=F(28, False), fill=MUTED, anchor="mm")
    d.text(P(500, 822), "Both promise 95%. I checked.", font=F(50), fill=INK, anchor="mm")
    d.text(P(500, 892), "How often each one catches the truth", font=F(32, False), fill=MUTED, anchor="mm")
    save(im, "assets/img/fitcheck/cover.png")


def posterior():
    im, d = canvas("Bayesian marketing model · no seasonality")
    d.text(P(500, 270), "98%", font=F(230), fill=RED, anchor="mm")
    d.text(P(500, 425), "sure. And wrong.", font=F(64), fill=INK, anchor="mm")
    for i, (lab, v, c) in enumerate([("TV return, model", 8.0, RED), ("TV return, truth", 2.2, GREEN)]):
        y = 540 + i * 135
        d.text(P(60, y), lab, font=F(34), fill=INK, anchor="lm")
        x1 = 60 + 880 * v / 8.0
        d.rounded_rectangle(P(60, y + 30, x1, y + 96), 14 * S, fill=c)
        d.text(P(x1 - 22, y + 63), f"{v}", font=F(44), fill="white", anchor="rm")
    d.text(P(500, 890), "Confidence is not correctness.", font=F(46), fill=INK, anchor="mm")
    save(im, "assets/img/thinking-bayesian/cover.png")


COVERS = {"great-war": great_war, "congress-417": congress_417, "factions": factions, "eval-lab": eval_lab,
          "ab-test": ab_test, "fpa": fpa,
          "bank-warning": bank_warning, "loan-files": loan_files,
          "data-pipeline": data_pipeline, "ai-analyst": ai_analyst, "drift-alarm": drift_alarm,
          "partner-gateway": partner_gateway, "first-trace": first_trace, "inbox-keys": inbox_keys,
          "grid-operators": grid_operators, "tiny-llm": tiny_llm, "keyword-spotting": keyword_spotting,
          "confidence": confidence, "error-bars": error_bars, "posterior": posterior}

if __name__ == "__main__":
    for name in (sys.argv[1:] or COVERS):
        COVERS[name]()
