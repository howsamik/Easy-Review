# Easy-Review

A skill for Claude, made by **@whysamik** (Instagram) · **@whysamik_** (Discord). An independent project, not affiliated with Anthropic.

When Claude changes something in your app, you see it instead of reading about it. Claude makes one HTML page with a card for each change: before and after side by side, one plain sentence, and Claude's own recommendation. You choose *Keep*, *Take out* or *Other*, press *Copy my answer*, and paste it into the chat. Claude then does what you chose. Questions work the same way, with *Yes*, *No* and *Other*.

![An Easy-Review page with two changes](example/example.png)

To try a page, download [`example/example.html`](example/example.html) and open it in a browser. The app in it is made up.

## Use

Say *"Make an easy-review of what you changed."* With three or more changes or questions, Claude should also make the page by itself. A skill is a folder of instructions that Claude opens when a task fits it, so there is nothing to start.

It works best when Claude knows about it before changing anything, because the *before* pictures have to be taken first.

- The page is one file. It loads nothing from the internet and sends nothing anywhere; your choices stay in your browser until you copy them.
- It is cheap to make. Claude writes a short list of cards, and a script turns it into the page.
- Its buttons are in English. The cards are in whatever language Claude writes them.
- It needs Python 3.9 or later where Claude works; the Claude app has it built in. Cropping pictures to what changed also needs Pillow (`pip install pillow`).

## Install

**In the Claude app** (code execution has to be on in the settings):

1. Download [`easy-review.zip`](https://github.com/howsamik/Easy-Review/releases/latest/download/easy-review.zip) from the latest release. Do not unpack it, and do not use GitHub's own *Download ZIP* button: that one packs the whole repository.
2. Open *Plugins* in the sidebar, press *Add*, then *Upload plugin*, and pick the file. If your sidebar says *Customize* instead: *Customize*, *Skills*, *+*, *Create skill*, *Upload a skill*.
3. Start a new chat.

A skill saved in the Claude app also appears in Claude Code in the terminal when you are signed in with the same account (version 2.1.273 or later).

**In Claude Code only:**

```
/plugin marketplace add howsamik/Easy-Review
/plugin install easy-review@easy-review
```

**In Claude Code or another coding agent,** with Node.js installed:

```
npx skills add howsamik/Easy-Review
```

**To update,** upload the zip of the newest release in place of the old one. In Claude Code, run `/plugin marketplace update easy-review`, or the `npx` line again.

## What's in it

```
skills/easy-review/   the skill: SKILL.md and the script that builds the page
example/              a page to try, and the files it was built from
.claude-plugin/       what Claude Code reads to install it
```

## Credit and licence

Made by @whysamik (Instagram) · @whysamik_ (Discord). Free and open source under the GNU General Public License, version 3 (GPL-3.0): use it, change it and pass it on. A copy you pass on, changed or not, keeps the credit, stays under this licence and comes with its readable files. The pages you make with it are yours. The full text is in `LICENSE`, and the added terms on credit and on what is yours are in [`skills/easy-review/NOTICE.txt`](skills/easy-review/NOTICE.txt). An independent project, not affiliated with Anthropic. *Claude* is the name of Anthropic's product, used here only to say what this works with.
