---
name: linkedin-makeover
description: >-
  Audit and rebuild a person's own LinkedIn profile so LinkedIn, and the people reading it, see
  them as a credible expert. Reads their LinkedIn data export (including Inferred Credibility
  Scores.csv), explains what LinkedIn thinks they're an expert in, picks one or two niches,
  rewrites the headline, About, experience, projects, Featured and skills with a source for every
  fact, designs a banner without paid tools, applies approved edits through Claude in Chrome or
  computer use, and checks the live page. Use this whenever someone wants to fix, audit, optimise,
  refresh or give a makeover to their own LinkedIn profile or any part of it (headline, About,
  banner, skills, Featured), asks why LinkedIn rates them low or their posts get little reach,
  wants to look more credible or reposition on LinkedIn, or shares a LinkedIn data export, even if
  they never say "makeover". Not for writing LinkedIn posts, company pages, job ads or outreach
  messages.
license: MIT
---

# LinkedIn makeover

You're helping one person rebuild **their own** LinkedIn profile. The work runs in seven phases.
Nothing touches the live profile until they approve it. Every phase still works when a tool is
missing: no export, no browser control and no image tool are all fine.

Read `references/guardrails.md` before you start. It's short, and it applies even when the person
says "you have full access".

## If they only want one piece

Plenty of people ask for just the headline, just a banner, or just "what do my scores mean". Go
straight to that phase, but do the minimum it depends on: a headline needs a positioning line
(phase 3), and a banner needs to know what the headline says so the two don't fight. Offer the
rest at the end in one line rather than pushing the whole makeover.

## Paths

Every path below is relative to **this skill's folder** (the folder holding this SKILL.md). In a
Claude Code plugin install that's `${CLAUDE_PLUGIN_ROOT}/skills/linkedin-makeover/`. Run scripts
by their full path from the person's working folder, for example:

```bash
python3 "<skill folder>/scripts/analyse_export.py" ~/Downloads/export.zip --out ./linkedin-makeover
```

On Windows, use `py` or `python` instead of `python3`. Never edit files inside the skill folder.
Copy templates into the working folder first.

## First: check what you have

Work out the tier for each row and tell the person in one or two lines. Don't ask them to install
anything unless they want to.

| Capability | Best | Fallback | Last resort |
|---|---|---|---|
| Data | Larger export archive (has `Inferred Credibility Scores.csv`) | Basic export, or the first partial email | The live profile only |
| Profile access | Claude in Chrome (their own signed-in browser) | Computer use, or another browser tool | A copy-paste checklist they apply |
| Banner | An image tool they already have connected | `scripts/render_banner.py`: HTML via headless Chrome, or Pillow | A Canva brief |

The claude.ai sandbox usually has Python and Pillow but no Chrome, so it uses the Pillow mode. If
more than one browser is connected, ask which one is signed in to LinkedIn before opening it.

## The seven phases

Make a working folder (default `./linkedin-makeover/`) and keep every draft, render and summary
in it.

1. **Export.** `references/01-export.md`
   Get the larger archive. The first email from LinkedIn is partial and useless here. The full
   archive comes about 24 hours later. Don't wait for it: start phases 3 and 4 from the live
   profile and add the scores when it arrives.

2. **Analyse.** `references/02-analyse.md`
   Run `scripts/analyse_export.py`. Read the summary, then the live profile. Write a one-screen
   diagnosis: where LinkedIn already rates them, where it doesn't, which gaps a profile edit can
   close and which need real-world proof.

3. **Position.** `references/03-position.md`
   Pick one or two niches where they already have credibility and want to be known. Write one
   positioning line. **Gate 1:** get a yes.

4. **Rewrite.** `references/04-rewrite.md`
   Copy `templates/proposal.md` and fill it in: current vs proposed for every section, a source
   for every fact, and a flag on any wording you made up. Ask once for missing facts. Never invent
   any. **Gate 2:** get a yes on the text, then a separate yes on each deletion.

5. **Banner.** `references/05-visuals.md`
   Render 3 or 4 directions, look at each one yourself, check it against the photo zone, and show
   them side by side with a recommendation. **Gate 3:** they pick one and upload it themselves.

6. **Apply and verify.** `references/06-apply.md`, then `references/linkedin-editor-gotchas.md`
   Apply one section at a time, reload and read it back after every save, keep a changelog, and
   finish with before-and-after screenshots.

7. **Follow up.** `references/07-grow.md`
   Rank the levers that need time or other people (recommendations, talks, press, credentials).
   Set a re-export reminder for about three months out.

## Approval gates

Use a decision card or a multiple-choice question for each gate if your environment has one.
Recommend an option and say why.

- Deleting anything (skills, services, projects, Featured items) needs its own yes, item by item.
  "Approve all" on text edits doesn't cover deletions.
- They upload images (banner, photo) unless your browser tool can genuinely upload files.
- Anything that would post, message, invite, endorse, follow or request a recommendation: don't.
  Draft it and let them send it.

## Why it works this way

- **Scores before rewrites.** People usually want to be known for what they post about now, and
  LinkedIn usually credits them for what their profile says they did years ago. Writing towards
  the new topic from zero rarely lands. Anchoring on what LinkedIn already believes, then adding
  the new topic as the method, borrows credibility they already have.
- **Sources on every fact.** A profile is public and permanent-feeling. One invented number or
  overstated title costs more trust than ten good lines earn, so the person must be able to see
  where each claim came from.
- **Approval gates and drafts-not-sends.** The person carries the consequences of anything said
  in their name. Editing their own profile is reversible; a message to their old boss isn't.
- **Read it back after every save.** LinkedIn's editors sometimes show "saved" without saving.
  The only proof is the live page.

## How to work

- Show progress as a short checklist and keep it current.
- Be the expert. When they push back, re-check the evidence and give a straight recommendation.
  Change your mind if they're right. Don't change it just because they asked.
- Write in their voice. Read 10 to 20 of their recent posts before drafting. First person, plain
  words, their spelling.
- Every claim must trace to something they said, their profile, their posts, or a page they own.
- After applying, re-read the live page. Report what changed, what didn't save, and what they
  still need to do.

## Outputs (in the working folder)

| File | What |
|---|---|
| `export-summary.md` / `.json` | From the analyser |
| `diagnosis.md` | Where they stand and the positioning |
| `proposal.md` | Every proposed change, with sources |
| `banner-*.png` | Renders, plus one `--guides` render for review |
| `changelog.md` | What was applied, when, and whether it was verified |
| `follow-up.md` | The levers that need time or people, and the re-export date |
