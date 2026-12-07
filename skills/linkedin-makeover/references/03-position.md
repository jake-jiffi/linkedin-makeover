# Phase 3: Choose the focus and map the path

The goal is that a stranger, and LinkedIn's classifier, can say in one breath what this person is the go-to for, and that the person can see exactly what stands between them and that.

## Ask where they want to be credible

Don't assume. Ask one question, with options built from the export:

- their 2-3 strongest topics (LinkedIn already believes these),
- the topics they post about most (often scored low),
- "something else" in their own words.

Let them pick one or two. If they pick something LinkedIn has no score for yet, say so plainly and suggest the nearest topic it does score.

## Map the gaps

```bash
python3 "<skill folder>/scripts/credibility_path.py" ./linkedin-makeover/export-summary.json \
  --focus "AI Tools,Operations" --out ./linkedin-makeover
```

It writes `credibility-plan.md` and `credibility-plan.json`. Each row is one gap: a focus topic, a notability category (honours, speaking, media, thought leadership…) or an expertise dimension (validation is the usual one) that sits below its target, with the score now, the target, whether a profile edit can move it, and a first step. Profile-edit gaps come first, because they're quick.

The targets are rules of thumb: a focus topic aims for the level of their strongest topic (at least 3 of 4), notability categories for 2 of 5, expertise dimensions for 3 of 4. Say so. LinkedIn doesn't publish how the scores work.

No Python? Build the same table by hand from the summary: area, now, target, type (profile edit, profile + posting, off-profile), next step, status.

Walk them through it briefly: the two or three gaps that matter most for their focus, which ones you can close together today, and which need them to do something in the world. Agree the order. Let them skip any gap (`--mark "G7=skipped: not doing press"`).

## Pick 1-2 niches

Score candidate niches on three things:

1. **Existing credibility:** high topic or expertise scores, years in role, real results.
2. **What they actually post about**, or will keep posting about.
3. **Who they want to reach:** buyers, hirers, peers.

The best niche sits where all three overlap. If they want to be known for something LinkedIn rates low, the move is usually to **anchor on the strong topic and make the new one the method**. A nurse unit manager who now posts about rostering software might lead with "ward operations, with better rostering as the method". That borrows credibility LinkedIn already gives them instead of starting from zero.

## Write the positioning line

Format: **I help [who] [get what outcome] [by/with what]**, plus one proof.

Then three derivatives used later:
- Headline keywords (role + who + topic + one credential)
- About opening (the problem their audience feels, in the audience's words)
- Banner idea (one short line, can be playful)

## Interview for facts (ask once, in one message)

You'll need these for Phase 4. Ask for whatever the export and profile don't show:

- 3-5 results with numbers (revenue, %, time saved, team size, members)
- Clients or employers they're allowed to name publicly
- Awards, rankings, judging, talks, podcasts, press, guest lectures (with dates)
- Certifications in progress
- One or two human details (where they live, what they do outside work), only if they want them
- A call to action they actually want: booking link, newsletter, website

Gate 1: show the focus, the plan and the positioning line, recommend an order, and get a yes.
