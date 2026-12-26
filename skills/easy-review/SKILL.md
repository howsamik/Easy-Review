---
name: easy-review
description: "Use when Claude has changed or built something in code and the user should judge it, or has several questions for them: one HTML page with a card for each, before and after side by side, Keep / Take out / Other, and an answer to copy. Also when they say easy-review, review page, or before and after."
license: GPL-3.0-only, see LICENSE.txt and NOTICE.txt
metadata:
  author: "@whysamik"
---

# Easy-Review

One HTML page on which the user judges work by looking at it. Each change or question is a card; a button copies their answers, they paste them into the chat, and you carry them out.

Make the page for three cards or more, or when they ask for it. With one or two, put the pictures and the question straight into the reply. Work nobody can see or notice (tidied code, tests) gets one line in the reply, no card.

## 1. Before touching the code

Photograph each spot that will change. Shoot *before* and *after* with the same script: same window size, theme, data and scroll position. If the code is already changed, run the old version from a separate folder (`git worktree add`). If there is none, show only *after* and say so; never imitate a *before*. Motion is a short GIF. Wording, and behaviour a still cannot show, are text.

Make each change its own commit or patch, so that *Take out* removes that one and nothing else. Two that only work together share a card.

## 2. Write the cards, build the page

```json
{"title": "Atlas 1.4: what changed", "cards": [
  {"change": "The search bar is at the top", "text": "It stays in view while you scroll.", "why": "Finding a trip took a scroll back up.",
   "before": "shots/1a.png", "after": "shots/1b.png"},
  {"change": "The empty list says what to do", "text": "New people are told how to begin.", "why": "The old text left them stuck.",
   "before": "No trips.", "after": "No trips yet. Press New trip."},
  {"question": "Show the year?", "text": "The list shows only day and month.", "say": "Yes", "why": "Two summers look the same."},
  {"question": "Which order?", "text": "Newest or oldest trip first.", "choices": ["Newest", "Oldest"], "say": "Newest", "why": "It is the one you look for."}]}
```

- `change` or `question` is the title, in words the user sees on the screen. `text` is one plain sentence on what is different for them.
- `say` is your honest recommendation, `why` its reason. Without `say` a change is *Keep*; if it came out worse than before, say *Take out*. A question's *Yes* means doing it, *No* leaving things as they are.
- A decision you made without asking is a card too, with what it costs if you were wrong.
- `before` and `after` are picture files (png, jpg, webp, gif, svg) or text. Two pictures are cropped to what changed by themselves; `"crop": false` keeps them whole, `[left, top, right, bottom]` sets the part.
- Optional for the page: `intro`, and `first`, the number of the first card. A later page goes on counting, so that a number never means two things.

Then run `python scripts/review_page.py cards.json review.html` from this skill's folder (Python 3.9 or later; Pillow for cropping). There is no need to read the script: it lists what is wrong and warns when two pictures look the same. Look at one screenshot of the whole page, not one per card.

## 3. Hand it over

Give the page as a file and open it if you can. Do not publish or commit it: its pictures can show private data. Say in a line or two what it holds and what was not checked, without repeating the cards. Then wait: nothing is merged, published or built further on a change they have not judged.

## 4. Carry out the answer

It begins with `Review:` and the page's title.

- **Keep:** the change stays. **Take out:** undo that one, then check that the rest works.
- **Yes / No, or a choice:** do it, or leave it as it is.
- **Their own words:** do what they wrote; ask only if it can be read two ways.
- **Not answered** is not a yes. Leave it and ask again next time.

Report card by card, with the check that shows it. What they redirected comes back the same way, its *before* being what they saw as *after*. If the project keeps a record of decisions, add these.
