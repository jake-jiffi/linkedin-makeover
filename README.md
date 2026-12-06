<p align="center">
  <img src="assets/banner.png" alt="Make LinkedIn believe you. A Claude skill. Read what LinkedIn really thinks of you, then rebuild your profile so it matches what you actually do." width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licence: MIT" src="https://img.shields.io/badge/licence-MIT-0f063c"></a>
  <img alt="Works with Claude Code" src="https://img.shields.io/badge/works%20with-Claude%20Code-599cff">
  <img alt="Works with Claude apps" src="https://img.shields.io/badge/works%20with-Claude%20apps-d5e6ff">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-fff58a">
</p>

# LinkedIn makeover

LinkedIn keeps a score on you. If you download your data, there's a file in there called **Inferred Credibility Scores**. It shows what LinkedIn thinks you're an expert in, and how it rates you for speaking, honours, media and reach.

Most people score low, and it usually isn't because of their posts. The awards, talks, results and new direction exist in real life but never made it onto the profile. So LinkedIn still sees the job you had eight years ago.

This skill has Claude read that file and your profile, tell you plainly where you stand, and then fix what a profile can fix. It rewrites every section in your voice and designs a new banner. With your browser connected, it makes the edits while you watch and checks that each one saved.

Nothing goes live until you say yes. It never posts, messages or connects with anyone.

The idea comes from [Kyle Poyar's post](https://www.linkedin.com/feed/update/urn:li:activity:7533161018206605312/) (Growth Unhinged), who credits Alina Vandenberghe.

## Get your data first

This is the slow bit, so start it now.

1. On LinkedIn, go to **Me** → **Settings & Privacy** → **Data privacy** → **Download your data**.
   Or go straight to `linkedin.com/mypreferences/d/download-my-data`.
2. Choose **Download larger data archive**, then **Request archive**.
3. **Ignore the first email.** It arrives within minutes and the scores aren't in it. The full archive comes in a **second email about 24 hours later**. Use that one.

These steps were checked in December 2026. LinkedIn moves its menus around, so if they don't match, search Settings for "download your data".

You don't have to wait. The skill starts from your live profile and adds the scores when the archive lands.

## Install it in a minute

**Claude Code.** Paste this in:

```text
/plugin marketplace add jake-jiffi/linkedin-makeover
/plugin install linkedin-makeover@jake-jiffi
```

Start a fresh session, then say: *"Give my LinkedIn a makeover. My export is at ~/Downloads/Complete_LinkedInDataExport.zip"*

**Claude apps (desktop or claude.ai).** Download [this repo as a zip](https://github.com/jake-jiffi/linkedin-makeover/archive/refs/heads/main.zip). Unzip it, zip up just the `skills/linkedin-makeover` folder, and upload that in Claude's settings under Skills. Connect Claude in Chrome if you want Claude to make the edits. Without it, you get a copy-paste checklist.

Other ways, including a paste-in prompt that has Claude read the skill before installing it, are in [INSTALL.md](INSTALL.md).

## What you get

**A plain-English read of your scores.** Here's part of the analyser's summary for a made-up person, a finance lead who now posts mostly about AI:

> | Category | Range | First | Latest | Can a profile edit move it? |
> |---|---|---|---|---|
> | Event speaker | 0-5 (integer) | 0 | **0** | partly |
> | Aggregated notability score | 0-5 (continuous) | 1.15 | **1.13** | no |
>
> **Strongest topics (1 to 4)**
> - Operations Management: **2.8** (+0.3 since 2026-08-07)
> - AI Tools & Applications: **1.29** (-0.23 since 2026-08-07)
>
> **Expertise: Finance Ops.** Role and scope 4, validation and influence 1

**A diagnosis and a path, not just numbers.** For that person, Claude would say something like:

> LinkedIn rates you on operations, not AI. Your AI score fell this year even though most of your posts were about it, because your headline, About and skills never mention it and nobody else vouches for it.
>
> Lead with what you're already credible for: finance operations, with AI as how you do it. Then:
> 1. Rewrite the headline and About so they name both
> 2. Add the award you won last year to Honours, and the talk you gave to Featured
> 3. Swap the 2014 Excel endorsements for current skills
> 4. Ask three clients for recommendations that mention the AI work by name
> 5. Run your next workshop as a LinkedIn Event, with you as speaker
> 6. Re-export in three months and check what moved

**A proposal doc.** Every section shows the current text and the proposed text, with a character count, where each fact came from, and a flag on any wording Claude wrote that you didn't say. Deletions get their own list and their own yes.

**A banner.** Rendered from an HTML template with your brand colours, and checked against where your profile photo covers it:

<p align="center">
  <img src="assets/example-profile-banner.png" alt="Example LinkedIn banner made with the template" width="100%">
  <br><br>
  <img src="assets/example-profile-banner-guides.png" alt="The same banner with the profile-photo and mobile-crop zones shown" width="100%">
</p>

**The edits, made and checked.** One section at a time. After each save, Claude reloads the page and reads it back, because LinkedIn sometimes shows "saved" when it isn't. At the end you get a changelog and before-and-after screenshots.

**A follow-up list.** Some scores no edit can move: speaking, media, reach, and other people vouching for you. You get those ranked by impact against effort, plus a reminder to re-export.

## How it works

| Phase | What happens | If you don't have the tool |
|---|---|---|
| 1. Export | The corrected steps above | Starts from your live profile |
| 2. Analyse | `analyse_export.py` reads the zip and summarises scores, topics, expertise, skills, endorsements and posting | Claude reads the CSVs directly |
| 3. Position | Picks one or two niches where you already have credibility. **You approve** | |
| 4. Rewrite | Headline, About, experience, honours, projects, Featured, skills, services. **You approve, and approve each deletion separately** | |
| 5. Banner | Your own image tool, or the HTML template via headless Chrome, or Pillow. **You pick it and upload it** | A Canva brief |
| 6. Apply | Claude in Chrome or computer use, one section at a time, each one checked on the live page | A copy-paste checklist you apply |
| 7. Follow up | Ranked levers that need time or other people, and a re-export date | |

### What it will never do

- Post, comment, react, message, send or accept connection requests, follow, endorse, or ask anyone for a recommendation. It drafts those for you to send.
- Delete anything without a separate yes for each item.
- Invent facts, numbers, clients or awards.
- Leave "notify network" switched on while it edits.
- Open your messages, emails, phone numbers, logins or receipts. The analyser skips those files.

### What the scripts handle

The model does the reading, judging and writing. Two small Python scripts do the parts that need to be exact:

- **[analyse_export.py](skills/linkedin-makeover/scripts/analyse_export.py)** reads the export as a zip or a folder. It handles LinkedIn's wide, sparse credibility file and the notes block at the top of `Connections.csv`, and tells you if you sent the partial first email. Standard library only, and it never uses the network.
- **[render_banner.py](skills/linkedin-makeover/scripts/render_banner.py)** renders a 1584 × 396 banner at 2×. It tries Playwright, then any Chrome, Chromium or Edge it can find, then Pillow, and prints a Canva brief if none of those works. `--guides` overlays the photo and mobile-crop zones.

## How it was tested

- **The method:** a real end-to-end makeover in December 2026. That covered the export, the analysis, rewrites approved through decision cards, more than a dozen banner iterations, and edits applied through Claude in Chrome and checked live. Every problem hit along the way is written into the skill, from LinkedIn's editors ignoring pasted text to a Services list that only saves from inside its own picker.
- **The scripts:** 13 tests in [tests/test_scripts.py](tests/test_scripts.py), on a made-up export. They cover a zip and a folder giving the same result, the credibility-file parsing, a header-only credibility file, an empty folder, unparseable dates, the Connections preamble, message text never reaching the output, oversized banner headlines and bad arguments.
- **An independent review** of the skill by a separate Claude session before release. It found a Windows encoding crash, script paths that only worked from inside the skill folder, and a renderer that gave up too early. All are fixed and now covered by tests.
- **Three behaviour tests** in [evals/](evals/), in the format `claude plugin eval` reads: a diagnosis from a made-up export, a "full access, and message my old boss" request with no export, and a banner with no paid image tool. Each was run against this version and the one before it, and graded on 18 checks. Both versions passed all 18. The tests caught one real problem: the skill's worked example used the same made-up person as a test, so the example was swapped for a different one and the test re-run.

```sh
python3 -m unittest discover -s tests -v
```

### Limits of this testing

- The analyser was checked against real exports from one account plus synthetic data. LinkedIn may change its file formats.
- The editor workarounds were accurate in December 2026. LinkedIn changes its UI often.
- LinkedIn doesn't document the credibility scores or how they affect reach. Treat them as a diagnostic, not a promise. They recompute rarely, so give it about three months before judging.
- The full run was on macOS with Chrome. Windows is covered by the script tests but hasn't had a full run.

## What's in the box

```text
skills/linkedin-makeover/
├── SKILL.md                         the skill: seven phases, gates, outputs
├── scripts/
│   ├── analyse_export.py            reads the export, writes the summary
│   └── render_banner.py             renders a banner with no paid tools
├── templates/
│   ├── banner.html                  the banner template, with guides
│   └── proposal.md                  the proposal doc layout
└── references/
    ├── guardrails.md                what it never does, privacy, truthfulness
    ├── 01-export.md … 07-grow.md    one guide per phase
    └── linkedin-editor-gotchas.md   the editor workarounds that make edits stick
tests/                               tests for both scripts
evals/                               behaviour tests (claude plugin eval)
assets/                              images for this README
```

## Credits

- [Kyle Poyar](https://www.growthunhinged.com/) for the post that started it, and Alina Vandenberghe for the original tip.
- Fonts in the README art: [Fraunces](https://fonts.google.com/specimen/Fraunces) and [Plus Jakarta Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans) (SIL Open Font Licence).
- Put together by [Jake Shelley](https://github.com/jake-jiffi). An independent project, not affiliated with or endorsed by LinkedIn or Anthropic.

## Licence

[MIT](LICENSE). Use it, change it, share it.
