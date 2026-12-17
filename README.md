# Vernissage

A painting every morning, by email, and a website that keeps every one of them.

**Website:** https://cazzidy007.github.io/vernissage/

Each day has one painting, what it shows, the story behind it, and one thing to look for. The painting fills the screen. Arrows, dots or a swipe move the view across it, from close-up to close-up, with a little more of the story at each stop. The colors around it come from the picture.

## How it works

| Piece | What it does |
|---|---|
| `data/paintings.json` | The library: facts, text, colors and credits for each painting |
| `data/queue.json` | The order. Sundays take the next modern work, other days the next from the main list |
| `config.json` | Start date, sending time, sign-up form and sender |
| `scripts/vernissage.py` | Works out the painting for any date. The same date always gives the same painting, so nothing repeats |
| `scripts/build_site.py` | Builds the website. Only paintings whose day has come are included |
| `scripts/send_brevo.py` | Emails subscribers, at most once a day |
| `scripts/check.py` | Stops the run if there's a repeat, a missing image or a gap |
| `tools/` | Used once to build the library |

A GitHub Action runs all of it every morning. There's no server, database or tracking.

**Try it locally:** `python scripts/build_site.py --start 2026-11-07 --today 2026-12-16`, then open `dist/index.html`. It needs Python 3.11 or later and nothing else. On Windows, also run `python -m pip install tzdata`.

**Add paintings:** add entries to `data/paintings.json`, put images in `images/full` and `images/thumb` (`tools/process_images.py` makes both), render the email panels with `tools/render_mail.py`, and add the ids to the **end** of the queue. Reordering days that have already passed would break the no-repeat promise, and `check.py` will refuse it.

## Images and text

Images here are of works in the public domain in the United States, from Wikimedia Commons and Wikipedia. Works still in copyright are described and linked, and never shown.

Descriptions were written for this project with Claude, and checked against each painting's Wikipedia article, which every page links to. Facts on the labels come from Wikidata, with corrections. Fonts are Italiana and Figtree, both under the SIL Open Font License.
