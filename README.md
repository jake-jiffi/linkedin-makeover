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

This skill has Claude read that file and your profile, tell you plainly where you stand, and ask where you want to be credible. Then it maps the gap for every score that matters to that goal and works through closing them with you, one at a time. Profile gaps get fixed straight away: every section rewritten in your voice, a new banner, and with your browser connected, the edits made while you watch. Gaps that need the real world (recommendations, talks, press) go into a tracked plan that you work through together and re-measure on your next export.

Nothing goes live until you say yes. It never posts, messages or connects with anyone.

The idea comes from [Kyle Poyar's post](https://www.linkedin.com/feed/update/urn:li:activity:7533161018206605312/) (Growth Unhinged), who credits Alina Vandenberghe.

## Start in two minutes

No install, no Claude Code. Open a new chat in Claude (the app or claude.ai) and paste this:

```text
I'd like help building a stronger LinkedIn profile, using the free LinkedIn Makeover guide.

Read the whole guide first and follow it step by step, including its approval steps:
https://raw.githubusercontent.com/jake-jiffi/linkedin-makeover/main/app/linkedin-makeover-guide.md

If you can't open that link, tell me and I'll attach the file instead.
```

Attach your LinkedIn data export zip to the same message if you have it. If you don't, Claude gives you the steps and starts without it. If Claude can't open the link, download [the guide](https://github.com/jake-jiffi/linkedin-makeover/raw/main/app/linkedin-makeover-guide.md) and attach it instead.

**Want to come back to it over a few months?** Put it in a Claude Project, so your plan lives in one place:

1. Create a Project called "LinkedIn makeover" and add [the guide](https://github.com/jake-jiffi/linkedin-makeover/raw/main/app/linkedin-makeover-guide.md) to its files.
2. In the Project's instructions, paste: *Follow linkedin-makeover-guide.md for anything about my LinkedIn profile. Start each chat by asking what's changed since last time.*
3. At the end of each chat, ask Claude for the updated `credibility-plan.md` and add it to the Project's files in place of the old one.

**Or install it as a skill** (Claude then uses it whenever you mention your LinkedIn):

1. Download [linkedin-makeover-skill.zip](https://github.com/jake-jiffi/linkedin-makeover/raw/main/app/linkedin-makeover-skill.zip). Don't unzip it.
2. In Claude, open **Settings → Capabilities** and turn on **Code execution and file creation** (it may be called **Create and edit files**).
3. Open **Customize → Skills**, click **+**, then **Create skill → Upload a skill**, and choose the zip.
4. Start a new chat and say: *"Help me get more credible on LinkedIn."*

Connect [Claude in Chrome](https://claude.com/chrome) if you'd like Claude to make the edits for you. Without it, you get a copy-paste checklist.

**Using Claude Code?** Install the plugin:

```text
/plugin marketplace add jake-jiffi/linkedin-makeover
/plugin install linkedin-makeover@jake-jiffi
```

Start a fresh session, then say: *"Give my LinkedIn a makeover. My export is at ~/Downloads/Complete_LinkedInDataExport.zip"*. Other ways are in [INSTALL.md](INSTALL.md).

## Get your data first

This is the slow bit, so start it now.

1. On LinkedIn, go to **Me** → **Settings & Privacy** → **Data privacy** → **Download your data**.
   Or go straight to `linkedin.com/mypreferences/d/download-my-data`.
2. Choose **Download larger data archive**, then **Request archive**.
3. **Ignore the first email.** It arrives within minutes and the scores aren't in it. The full archive comes in a **second email about 24 hours later**. Use that one.

These steps were checked in December 2026. LinkedIn moves its menus around, so if they don't match, search Settings for "download your data".

You don't have to wait. The skill starts from your live profile and adds the scores when the archive lands.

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

**A straight diagnosis, then a question.** For that person, Claude would say something like:

> LinkedIn rates you on operations, not AI. Your AI score fell this year even though most of your posts were about it, because your headline, About and skills never mention it and nobody else vouches for it. Where do you want to be credible: operations, AI, or both?

**A path to the scores you want.** Say they pick AI in finance operations. `credibility_path.py` turns that into a plan, with a target and a next step for every gap:

> | | ID | Gap | Now | Target | Type | Next step |
> |---|---|---|---|---|---|---|
> | [x] | G1 | Notability: Honors | 1 | 2 (0-5) | Profile edit | List every real award, ranking and judging role |
> | [~] | G2 | Topic: AI Tools & Applications | 1.29 | 3.31 (1-4) | Profile + posting | Name it in the headline, About, role and skills, then post on it |
> | [ ] | G6 | Notability: Event speaker | 0 | 2 (0-5) | Off-profile | Line up one talk on the topic and run it as a LinkedIn Event |
> | [ ] | G8 | Finance Ops: Validation and influence | 1 | 3 (1-4) | Off-profile | Ask 2-3 people for recommendations that name the skill |

Then Claude works through it with you. The profile gaps get fixed in this session. For the rest, it drafts what helps (the recommendation ask, talk pitches with real dates, a post plan) and marks progress. When you come back, or when your next export lands, it updates the plan and shows what moved.

**A proposal doc.** Every section shows the current text and the proposed text, with a character count, where each fact came from, and a flag on any wording Claude wrote that you didn't say. Deletions get their own list and their own yes.

**A banner.** Rendered from an HTML template with your brand colours, and checked against where your profile photo covers it:

<p align="center">
  <img src="assets/example-profile-banner.png" alt="Example LinkedIn banner made with the template" width="100%">
  <br><br>
  <img src="assets/example-profile-banner-guides.png" alt="The same banner with the profile-photo and mobile-crop zones shown" width="100%">
</p>

**The edits, made and checked.** One section at a time. After each save, Claude reloads the page and reads it back, because LinkedIn sometimes shows "saved" when it isn't. At the end you get a changelog and before-and-after screenshots.

**Check-ins that measure.** Re-export in about three months and run the plan again. It keeps every gap's status and target, records the new scores, and closes the gaps that got there. If nothing moved, it says so.

## How it works

| Phase | What happens | If you don't have the tool |
|---|---|---|
| 1. Export | The corrected steps above | Starts from your live profile |
| 2. Analyse | `analyse_export.py` reads the zip and summarises scores, topics, expertise, skills, endorsements and posting | Claude reads the CSVs directly |
| 3. Focus and path | Asks where you want to be credible, then `credibility_path.py` maps every gap with a target and a next step. **You approve the focus and the order** | Claude builds the table by hand |
| 4. Rewrite | Headline, About, experience, honours, projects, Featured, skills, services. **You approve, and approve each deletion separately** | |
| 5. Banner | Your own image tool, or the HTML template via headless Chrome, or Pillow. **You pick it and upload it** | A Canva brief |
| 6. Apply | Claude in Chrome or computer use, one section at a time, each one checked on the live page | A copy-paste checklist you apply |
| 7. Close and track | Works through the off-profile gaps one at a time, drafts what helps, marks progress, re-measures on your next export | |

### What it will never do

- Post, comment, react, message, send or accept connection requests, follow, endorse, or ask anyone for a recommendation. It drafts those for you to send.
- Delete anything without a separate yes for each item.
- Invent facts, numbers, clients or awards.
- Leave "notify network" switched on while it edits.
- Open your messages, emails, phone numbers, logins or receipts. The analyser skips those files.

### What the scripts handle

The model does the reading, judging and writing. Three small Python scripts do the parts that need to be exact:

- **[analyse_export.py](skills/linkedin-makeover/scripts/analyse_export.py)** reads the export as a zip or a folder. It handles LinkedIn's wide, sparse credibility file and the notes block at the top of `Connections.csv`, and tells you if you sent the partial first email. Standard library only, and it never uses the network.
- **[credibility_path.py](skills/linkedin-makeover/scripts/credibility_path.py)** turns the summary and your chosen focus into the gap plan. Run it again on a newer export and it keeps each gap's status, target and notes, and closes the ones whose score reached the target. `--mark "G2=done"` records progress.
- **[render_banner.py](skills/linkedin-makeover/scripts/render_banner.py)** renders a 1584 × 396 banner at 2×. It tries Playwright, then any Chrome, Chromium or Edge it can find, then Pillow, and prints a Canva brief if none of those works. `--guides` overlays the photo and mobile-crop zones.

## How it was tested

- **The method:** a real end-to-end makeover in December 2026. That covered the export, the analysis, rewrites approved through decision cards, more than a dozen banner iterations, and edits applied through Claude in Chrome and checked live. Every problem hit along the way is written into the skill, from LinkedIn's editors ignoring pasted text to a Services list that only saves from inside its own picker.
- **The scripts:** 19 tests in [tests/test_scripts.py](tests/test_scripts.py), on a made-up export. They cover a zip and a folder giving the same result, the credibility-file parsing, a header-only credibility file, an empty folder, unparseable dates, the Connections preamble, message text never reaching the output, oversized banner headlines, bad arguments, the gap plan keeping its state across exports, and the Claude-app files staying in step with the skill.
- **The paste-in prompt, end to end:** a simulated three-turn chat with no skill installed. Claude fetched the guide and the scripts from GitHub, asked where to focus, built the gap plan, and three weeks later updated it from what the person reported. Two snags it hit are fixed: free-text focus like "AI in finance operations" now matches LinkedIn's topic names, and an unanswered approval gets asked again.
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
│   ├── credibility_path.py          maps the gaps and tracks progress
│   └── render_banner.py             renders a banner with no paid tools
├── templates/
│   ├── banner.html                  the banner template, with guides
│   └── proposal.md                  the proposal doc layout
└── references/
    ├── guardrails.md                what it never does, privacy, truthfulness
    ├── 01-export.md … 07-grow.md    one guide per phase
    └── linkedin-editor-gotchas.md   the editor workarounds that make edits stick
app/                                 the one-file guide and the upload-ready zip
tools/build_app_files.py             rebuilds app/ from the skill
tests/                               tests for the scripts and app/
evals/                               behaviour tests (claude plugin eval)
assets/                              images for this README
```

## Credits

- [Kyle Poyar](https://www.growthunhinged.com/) for the post that started it, and Alina Vandenberghe for the original tip.
- Fonts in the README art: [Fraunces](https://fonts.google.com/specimen/Fraunces) and [Plus Jakarta Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans) (SIL Open Font Licence).
- Put together by [Jake Shelley](https://github.com/jake-jiffi). An independent project, not affiliated with or endorsed by LinkedIn or Anthropic.

## Licence

[MIT](LICENSE). Use it, change it, share it.
