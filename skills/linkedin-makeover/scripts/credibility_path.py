#!/usr/bin/env python3
"""Turn an export summary into a gap-by-gap path towards the credibility someone wants.

    python3 credibility_path.py ./linkedin-makeover/export-summary.json \
        --focus "AI Tools,Operations" --out ./linkedin-makeover

Reads export-summary.json from analyse_export.py. Writes credibility-plan.md (for the person)
and credibility-plan.json (state that later runs keep).

Run it again with a newer export summary and the same --out: every gap keeps its status and
notes, gets the new score, and closes itself if the score reached the target.

Mark progress with --mark, e.g. --mark "G2=done: added the 2025 award to Honours".
Statuses: open, doing, done, skipped. Standard library only.

The targets are rules of thumb, not LinkedIn's: LinkedIn doesn't document these scores.
"""
import argparse
import difflib
import json
import re
import sys
from datetime import date
from pathlib import Path

STATUSES = ("open", "doing", "done", "skipped")

# Notability categories worth a target, what moves each, and the first step to suggest.
# "profile" = a profile edit can move it once the real thing exists; "world" = needs action off LinkedIn's profile.
NOTABILITY_PATH = {
    "Honors": ("profile", "List every real award, ranking, shortlist and judging role under Honours & awards."),
    "Event speaker": ("world", "Line up one talk, panel or webinar on the focus topic, then list it and run it as a LinkedIn Event."),
    "Media recognition": ("world", "Pitch one podcast or trade publication on the focus topic, then add the piece to Featured."),
    "Thought leadership": ("world", "Post on the focus topic every week for 12 weeks, plus long comments on bigger accounts in it."),
    "Academic contributions": ("world", "A guest lecture, course or published piece on the focus topic, listed under Publications."),
    "Institutional credibility": ("profile", "Add finished certifications with credential links; finish one in the focus topic."),
    "Organizational influence": ("profile", "Make titles and role descriptions state real scope: team, budget, regions."),
}
NOTABILITY_TARGET = 2  # on LinkedIn's 0-5 scale; most shared scores sit at 0-1 for these

EXPERTISE_PATH = {
    "Role and scope": ("profile", "Rewrite the matching role so its description states scope and results."),
    "Content and output": ("both", "Add a dated Project for real work on this, and post about it."),
    "Education and credentials": ("profile", "Add the relevant certification or course with its credential link."),
    "Validation and influence": ("world", "Ask 2-3 people who saw the work for a recommendation that names this skill (you draft, they send)."),
}
EXPERTISE_TARGET = 3  # on LinkedIn's 1-4 scale

TOPIC_FLOOR = 3.0  # on the 1-4 scale; roughly where a profile's strongest topics usually sit
TOPIC_FIRST_STEP = ("both", "Name the topic in the headline, About, the current role and skills, then post on it regularly.")


STOPWORDS = {"in", "of", "for", "and", "the", "to", "on", "with", "an", "my", "be", "known", "at"}


def match_topics(focus, topics):
    names = [t["topic"] for t in topics]
    found, missing = [], []
    def search(term):
        pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(term), re.I)
        return [n for n in names if pat.search(n)]

    for term in focus:
        hits = search(term)
        if not hits:  # a phrase like "AI in finance operations": try its words one by one
            for word in re.findall(r"[A-Za-z0-9&+#]+", term):
                if len(word) >= 2 and word.lower() not in STOPWORDS:
                    hits += [h for h in search(word) if h not in hits]
        if hits:
            found += [h for h in hits if h not in found]
        else:
            close = difflib.get_close_matches(term, names, n=3, cutoff=0.6)
            missing.append({"focus": term, "nearest": close})
    return found, missing


def build_gaps(summary, focus):
    cred = summary.get("credibility") or {}
    if not cred or cred.get("empty"):
        return None, [], []
    topics = cred.get("topics", [])
    top = max((t["latest"] for t in topics), default=TOPIC_FLOOR)
    found, missing = match_topics(focus, topics)
    gaps = []

    for name in found:
        t = next(x for x in topics if x["topic"] == name)
        target = round(max(TOPIC_FLOOR, top) if t["latest"] < top else min(4.0, t["latest"] + 0.3), 2)
        kind, step = TOPIC_FIRST_STEP
        gaps.append({"key": f"topic:{name}", "area": f"Topic: {name}", "scale": "1-4",
                     "now": t["latest"], "target": target, "kind": kind, "first_step": step})

    for n in cred.get("notability", []):
        cat = n["category"]
        if cat in NOTABILITY_PATH:
            kind, step = NOTABILITY_PATH[cat]
            gaps.append({"key": f"notability:{cat}", "area": f"Notability: {cat}", "scale": "0-5",
                         "now": n["latest"], "target": NOTABILITY_TARGET, "kind": kind, "first_step": step})

    for area, dims in cred.get("expertise", {}).items():
        for dim, val in dims.items():
            if dim in EXPERTISE_PATH:
                kind, step = EXPERTISE_PATH[dim]
                gaps.append({"key": f"expertise:{area}:{dim}", "area": f"{area}: {dim}", "scale": "1-4",
                             "now": val, "target": EXPERTISE_TARGET, "kind": kind, "first_step": step})

    order = {"profile": 0, "both": 1, "world": 2}
    gaps.sort(key=lambda g: (order[g["kind"]], -(g["target"] - g["now"])))
    aggregate = next((n for n in cred.get("notability", []) if n["category"] == "Aggregated notability score"), None)
    return {"last_snapshot": cred.get("last"), "aggregate": aggregate and aggregate["latest"]}, gaps, missing


def merge(old, gaps, snapshot):
    """Keep ids, statuses, targets, notes and history from the previous plan.

    `gaps` holds every candidate row. A new row joins the plan only if it is below target;
    a row already in the plan always gets its new score, and keeps its original target.
    """
    prev = {g["key"]: g for g in (old or {}).get("gaps", [])}
    next_id = max([int(g["id"][1:]) for g in prev.values()] + [0]) + 1
    merged = []
    for g in gaps:
        p = prev.pop(g["key"], None)
        if not p and g["now"] >= g["target"]:
            continue
        if p:
            g.update(id=p["id"], status=p["status"], target=p["target"], notes=p.get("notes", []),
                     history=p.get("history", []), baseline=p.get("baseline", p["now"]))
        else:
            g.update(id=f"G{next_id}", status="open", notes=[], history=[], baseline=g["now"])
            next_id += 1
        if not g["history"] or g["history"][-1]["snapshot"] != snapshot:
            g["history"].append({"snapshot": snapshot, "score": g["now"]})
        if g["now"] >= g["target"] and g["status"] != "skipped":
            g["status"] = "done"
            g["closed_by_score"] = True
        merged.append(g)
    for p in prev.values():  # a score that vanished from the export: keep the row as it was
        merged.append(p)
    merged.sort(key=lambda g: int(g["id"][1:]))
    return merged


def apply_marks(gaps, marks):
    by_id = {g["id"].upper(): g for g in gaps}
    for m in marks:
        mm = re.fullmatch(r"\s*(G\d+)\s*=\s*(\w+)\s*(?::\s*(.*))?", m, re.I)
        if not mm or mm.group(2).lower() not in STATUSES:
            sys.exit(f'Bad --mark "{m}". Use e.g. --mark "G2=done: added the award" (statuses: {", ".join(STATUSES)})')
        g = by_id.get(mm.group(1).upper())
        if not g:
            sys.exit(f"No gap called {mm.group(1)} in this plan.")
        g["status"] = mm.group(2).lower()
        if mm.group(3):
            g["notes"].append(f"{date.today().isoformat()}: {mm.group(3).strip()}")


def fmt(v):
    return str(int(v)) if float(v).is_integer() else f"{v:.2f}".rstrip("0").rstrip(".")


def render(plan):
    tick = {"open": "[ ]", "doing": "[~]", "done": "[x]", "skipped": "[-]"}
    kind_label = {"profile": "Profile edit", "both": "Profile + posting", "world": "Off-profile"}
    L = ["# Your credibility path", "",
         f"Focus: {', '.join(plan['focus']) or '(none chosen yet)'}  ",
         f"Scores from LinkedIn's export dated {plan['last_snapshot'] or 'unknown'}. Plan updated {plan['updated']}.", ""]
    if plan.get("aggregate") is not None:
        L += [f"Overall notability: {fmt(plan['aggregate'])} out of 5. It rolls up the rows below, so it moves when they do.", ""]
    for m in plan.get("unmatched", []):
        near = ", ".join(m["nearest"]) or "none close"
        L.append(f"> LinkedIn has no score called \"{m['focus']}\" for you yet. Closest: {near}.")
    if plan.get("unmatched"):
        L.append("")
    L += ["These targets are rules of thumb. LinkedIn doesn't document these scores, and it recomputes them",
          "only every few months, so judge progress on a fresh export about three months after the work.", "",
          "| | ID | Gap | Now | Target | Type | Next step |", "|---|---|---|---|---|---|---|"]
    for g in plan["gaps"]:
        now = fmt(g["now"])
        if g.get("baseline") is not None and g["baseline"] != g["now"]:
            now = f"{fmt(g['baseline'])} → {now}"
        L.append(f"| {tick[g['status']]} | {g['id']} | {g['area']} | {now} | {fmt(g['target'])} ({g['scale']}) "
                 f"| {kind_label[g['kind']]} | {g['first_step']} |")
    noted = [g for g in plan["gaps"] if g.get("notes")]
    if noted:
        L += ["", "## Notes"]
        for g in noted:
            L += [f"- **{g['id']}**: " + "; ".join(g["notes"])]
    done = sum(g["status"] == "done" for g in plan["gaps"])
    L += ["", f"{done} of {len(plan['gaps'])} gaps closed. [ ] open, [~] in progress, [x] done, [-] skipped."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("summary", nargs="?", help="export-summary.json from analyse_export.py (omit to only --mark)")
    ap.add_argument("--focus", default="", help="comma-separated topics they want to be credible for")
    ap.add_argument("--out", default="./linkedin-makeover", help="folder for credibility-plan.md/.json")
    ap.add_argument("--mark", action="append", default=[], help='update a gap, e.g. "G2=done: listed the award"')
    args = ap.parse_args()

    out = Path(args.out)
    plan_path = out / "credibility-plan.json"
    old = json.loads(plan_path.read_text(encoding="utf-8")) if plan_path.exists() else None

    if args.summary:
        p = Path(args.summary)
        if not p.is_file():
            sys.exit(f"file not found: {p}")
        summary = json.loads(p.read_text(encoding="utf-8"))
        focus = [f.strip() for f in args.focus.split(",") if f.strip()] or (old or {}).get("focus", [])
        meta, gaps, missing = build_gaps(summary, focus)
        if meta is None:
            sys.exit("This summary has no credibility scores. It needs the larger archive (the second email, "
                     "about 24 hours after the request).")
        plan = {"focus": focus, "unmatched": missing, "last_snapshot": meta["last_snapshot"],
                "aggregate": meta["aggregate"], "gaps": merge(old, gaps, meta["last_snapshot"])}
    elif old:
        plan = old
    else:
        sys.exit("give an export-summary.json, or run once with one before using --mark")

    apply_marks(plan["gaps"], args.mark)
    plan["updated"] = date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    (out / "credibility-plan.md").write_text(render(plan), encoding="utf-8")
    print(f"Wrote {out / 'credibility-plan.md'}: {len(plan['gaps'])} gaps, "
          f"{sum(g['status'] == 'done' for g in plan['gaps'])} closed.")


if __name__ == "__main__":
    main()
