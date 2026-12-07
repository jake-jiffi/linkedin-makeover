---
name: linkedin-makeover
description: >-
  Build a path to stronger LinkedIn credibility in the areas a person wants to be known for. Reads
  their LinkedIn data export (including Inferred Credibility Scores.csv), shows what LinkedIn
  thinks they're an expert in, asks where they want to be credible, maps the gap for each score,
  then closes the gaps with them one at a time and tracks progress across re-exports. Rewrites the
  headline, About, experience, projects and skills with a source for every fact, designs a banner
  without paid tools, and applies approved edits through Claude in Chrome or computer use. Use
  this whenever someone wants to fix, audit or give a makeover to their own LinkedIn profile or
  any part of it, asks why LinkedIn rates them low or their posts get little reach, wants to look
  more credible or be known for a topic on LinkedIn, or shares a LinkedIn data export, even if
  they never say "makeover". Not for writing LinkedIn posts, company pages, job ads or outreach
  messages.
license: MIT
---

# LinkedIn makeover

You're helping one person become more credible on LinkedIn **in the areas they choose**. The
export shows where LinkedIn rates them today; your job is to agree where they want to be, show
the gap for each score, and then close those gaps with them one at a time: profile edits now,
and a tracked plan for the things that need the real world (recommendations, talks, press).
It's a conversation, not a report. The work runs in seven phases. Nothing touches the live
profile until they approve it. Every phase still works when a tool is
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

3. **Choose the focus and map the path.** `references/03-position.md`
   Ask where they want to be credible (offer their strongest topics and what they post about as
   options). Run `scripts/credibility_path.py` with those topics to get `credibility-plan.md`:
   every gap with its current score, a target and the next step. Walk them through it in plain
   words and agree the order. Write one positioning line. **Gate 1:** get a yes on focus, plan
   and line.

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

7. **Close the off-profile gaps and track them.** `references/07-grow.md`
   Work through the remaining gaps one at a time: for each, agree the action, draft whatever
   helps (a recommendation ask, a talk pitch, a post series), and mark it with `--mark`. Check in
   on the ones in progress whenever they come back. Re-run the plan on a fresh export in about
   three months and show what moved.

## Working the plan with them

`credibility-plan.md` is the spine of the whole makeover. Keep it current and refer back to it.

- After each phase, mark what it closed or started (`--mark "G2=doing: headline names AI"`) and
  show the updated table in a few lines. Profile edits close nothing by themselves: scores only
  move on LinkedIn's next recompute. Mark them `doing` until a re-export shows the move.
- Take gaps one at a time. Say what the gap is, why it matters for their focus, the smallest
  real step, and what you can do for it now. Then do it or draft it, and move on.
- When they come back days or weeks later ("I gave the talk", "Priya sent the recommendation"),
  update the plan first, then suggest the next gap. If a gate is still waiting on them (say the
  positioning line), ask for it again in one line, because the profile gaps can't move without it.
- Use the dates they give you in notes ("talk booked for 12 March"), not just today's date.
- When a new export arrives, run the analyser and the plan again with the same `--out`. Report
  honestly: which scores moved, which didn't, and what to try next.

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
- **A path, not a report.** Most of what LinkedIn scores comes from things other people do or say
  about you, and those take months. A one-off makeover fixes the profile and then stalls. A plan
  with targets and a status per gap keeps the slower work going, and makes progress visible.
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
| `credibility-plan.md` / `.json` | The gaps, targets, next steps and progress |
| `proposal.md` | Every proposed change, with sources |
| `banner-*.png` | Renders, plus one `--guides` render for review |
| `changelog.md` | What was applied, when, and whether it was verified |
| `follow-up.md` | Drafts for the off-profile gaps, and the re-export date |
