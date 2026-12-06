# Phase 2: Analyse

## Run the analyser

```bash
python3 "<skill folder>/scripts/analyse_export.py" ~/Downloads/Complete_LinkedInDataExport_*.zip \
  --out ./linkedin-makeover --focus "AI,Marketing"   # topics they want to be known for
```

On Windows use `py` instead of `python3`.

Standard library only. Accepts the zip or an unzipped folder. Writes `export-summary.md` and `export-summary.json`. If it reports `basic-or-partial`, they sent email 1. Ask for the second email and carry on.

No Python available? Read the CSVs directly. The credibility file is wide: one row per score, one column per snapshot date, mostly blank. Take the latest non-blank value in each row.

## How to read the credibility file

LinkedIn doesn't document these scores or how it uses them. Present them as LinkedIn's own inferences, useful as a diagnostic, not proof of how the algorithm ranks posts.

- **Notability (0-5 per category):** event speaker, honours, media recognition, academic contributions, thought leadership, public reach, visibility, organisational influence, institutional credibility, plus an aggregate (0-5 continuous) and a tier (1-4). The aggregate in the posts people share is usually 1-2.
- **Topic normalized score (1-4, about 120 topics):** what LinkedIn thinks they know about. These seem to recompute rarely (in the exports we've seen, months apart), so a profile change can take weeks to show.
- **Expertise areas (1-4 on five dimensions):** role and scope, tenure, content and output, education and credentials, validation and influence. Validation is very commonly stuck at 1. It moves with recommendations, endorsements, awards and talks.

## Then read the live profile

Data goes stale; the live page is the truth. Read top to bottom: banner, photo, headline, About, Featured, Experience, Projects, Skills, Recommendations, Honours, Services, Activity. Note the custom URL, the Open to / Providing services set-up, and the primary button.

## The diagnosis (keep it to one screen)

1. **What LinkedIn thinks they are:** top 3-5 topics and expertise areas.
2. **The gap:** what they post or want to be known for vs what LinkedIn credits them for. A common one: dozens of posts on a topic and a low score for it, because the profile text never names it and nobody else vouches for it.
3. **Movable by profile edits:** missing honours, empty role descriptions, a headline and About that don't name the topic, stale skills, missing Projects or certifications.
4. **Needs the real world:** speaking, media, recommendations, reach. These go to Phase 7.
5. **Quick wins:** e.g. pending invitations, an award they haven't listed.

Common patterns:
- About written in third person, or still about a previous employer.
- Current role has no description.
- Top-endorsed skills are a decade old and pull the profile towards an old identity.
- Awards and talks exist in real life but not on the profile, so Honours and Event speaker score 0-1.
- Projects without dates sort below an old synced project.

If they have run this before, compare against the earlier summary JSON and say what moved.
