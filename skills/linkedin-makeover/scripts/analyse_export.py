#!/usr/bin/env python3
"""
Analyse a LinkedIn data export (zip or unzipped folder) and write a
markdown summary plus a JSON file that Claude can reason over.

Standard library only. Works on the Basic export and the larger archive.
The "Inferred Credibility Scores.csv" file is only in the larger archive.

Usage:
    python3 analyse_export.py path/to/Complete_LinkedInDataExport.zip --out ./makeover
    python3 analyse_export.py path/to/unzipped-folder --out ./makeover

Outputs:
    <out>/export-summary.md    human-readable findings
    <out>/export-summary.json  the same data, structured

Privacy: everything stays on this machine. The script never reads
messages.csv, emails, phone numbers, logins, receipts or search history.
"""
import argparse
import collections
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import zipfile

# Files we deliberately never open, even if present.
SKIP = {
    "messages.csv", "Email Addresses.csv", "PhoneNumbers.csv",
    "Whatsapp Phone Numbers.csv", "Logins.csv", "Receipts_v2.csv",
    "SearchQueries.csv", "Security Challenges.csv", "Registration.csv",
    "guide_messages.csv", "learning_coach_messages.csv",
    "learning_role_play_messages.csv", "LearningCoachMessages.csv",
}

# Which notability categories a profile edit can plausibly move, and what does.
# These are inferences from how the scores behave, not LinkedIn documentation.
NOTABILITY_LEVERS = {
    "Event speaker": ("partly", "List real talks: Honours, Experience or Featured, and run talks as LinkedIn Events with you as speaker. Needs actual speaking."),
    "Honors": ("yes", "Add every real award, ranking and judging role to Honours & awards."),
    "Media recognition": ("partly", "Add press and podcast appearances to Featured or Publications. Needs real coverage."),
    "Academic contributions": ("partly", "Add Publications, guest lectures, teaching. Needs real output."),
    "Thought leadership": ("no", "Moves with original posts, articles, newsletter and long comments on your niche."),
    "Public reach": ("no", "Moves with followers and reach over time, not profile text."),
    "Visibility": ("no", "Moves with activity and being seen, not profile text."),
    "Organizational influence": ("partly", "Clear senior titles and role descriptions help. Mostly reflects real scope."),
    "Institutional credibility": ("partly", "Education, certifications and known employers. Add verified certifications."),
    "Notability": ("no", "Summary of the above."),
    "Aggregated notability score": ("no", "Rolls up the categories above. Moves when they do."),
    "Discrete notability tier": ("no", "Bucket of the aggregate score."),
}

EXPERTISE_LEVERS = {
    "Role and scope": "Experience entries: title and a description that states scope (team size, regions, revenue).",
    "Tenure and experience": "Accurate dates; mostly fixed by history.",
    "Content and output": "Posts, articles and Projects on the topic.",
    "Education and credentials": "Education, Licenses & certifications.",
    "Validation and influence": "Recommendations, endorsements, awards and talks. Usually the weakest and fastest to fix, but needs other people.",
}

THIRD_PERSON_HINT = re.compile(r"\b(he|she|they|his|her|their)\b", re.I)
FIRST_PERSON_HINT = re.compile(r"\b(I|I'm|I've|my|me)\b")


class Export:
    """Reads CSVs from a zip or a folder by base filename (case-insensitive)."""

    def __init__(self, path):
        self.path = path
        self.files = {}
        if os.path.isdir(path):
            for root, _, names in os.walk(path):
                for n in names:
                    self.files.setdefault(n.lower(), ("dir", os.path.join(root, n)))
        elif zipfile.is_zipfile(path):
            self.zf = zipfile.ZipFile(path)
            for n in self.zf.namelist():
                base = n.rsplit("/", 1)[-1]
                if base:
                    self.files.setdefault(base.lower(), ("zip", n))
        else:
            sys.exit(f"Not a zip or folder: {path}")

    def has(self, name):
        return name.lower() in self.files

    def names(self):
        return sorted(v[1].rsplit("/", 1)[-1] for v in self.files.values())

    def text(self, name):
        if name in SKIP or not self.has(name):
            return None
        kind, ref = self.files[name.lower()]
        raw = open(ref, "rb").read() if kind == "dir" else self.zf.read(ref)
        return raw.decode("utf-8-sig", errors="replace")

    def rows(self, name, header_hint=None):
        """Return list of dicts. Skips preamble lines (Connections.csv has notes on top)."""
        t = self.text(name)
        if t is None:
            return []
        lines = t.splitlines(keepends=True)
        start = 0
        if header_hint:
            for i, line in enumerate(lines):
                if line.startswith(header_hint):
                    start = i
                    break
        return list(csv.DictReader(io.StringIO("".join(lines[start:]))))


def parse_date(s):
    s = (s or "").strip()
    if not s:
        return None
    s = s.replace(" UTC", "")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S", "%d %b %Y", "%b %d, %Y",
                "%m/%d/%y, %I:%M %p", "%m/%d/%y", "%b %Y", "%Y-%m-%d", "%Y"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def month_key(d):
    return d.strftime("%Y-%m") if d else None


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(v, rng):
    if v is None:
        return ""
    return str(int(v)) if rng and "integer" in rng else f"{v:.2f}"


def analyse_credibility(rows, present=False):
    """The file is wide: one column per snapshot date, sparse values."""
    if not rows:
        return {"empty": True} if present else None
    date_cols = sorted([c for c in rows[0].keys() if re.fullmatch(r"\d{4}-\d{2}-\d{2}", c or "")])

    def series(r):
        return [(d, to_float(r[d])) for d in date_cols if to_float(r.get(d)) is not None]

    out = {"snapshots": len(date_cols), "first": date_cols[0] if date_cols else None,
           "last": date_cols[-1] if date_cols else None,
           "notability": [], "topics": [], "expertise": {}}

    for r in rows:
        s = series(r)
        if not s:
            continue
        first, last = s[0], s[-1]
        st, cat, topic, rng = r.get("ScoreType"), r.get("Category"), r.get("Topic"), r.get("Range")
        if st == "Notability":
            can, how = NOTABILITY_LEVERS.get(cat, ("?", ""))
            out["notability"].append({"category": cat, "range": rng, "latest": last[1],
                                      "latest_date": last[0], "first": first[1],
                                      "first_date": first[0], "profile_edit_can_move": can,
                                      "lever": how})
        elif st == "Knowledge" and cat == "Topic normalized score":
            out["topics"].append({"topic": topic, "latest": last[1], "first": first[1],
                                  "change": round(last[1] - first[1], 2),
                                  "first_date": first[0], "latest_date": last[0]})
        elif st == "Knowledge" and rng and "integer" in rng and topic:
            out["expertise"].setdefault(topic, {})[cat] = last[1]

    out["topics"].sort(key=lambda x: -x["latest"])
    return out


def analyse(exp):
    now = dt.datetime.now()
    year_ago = now - dt.timedelta(days=365)
    res = {"generated": now.isoformat(timespec="seconds"), "files_present": exp.names()}

    # Archive type
    full = exp.has("Inferred Credibility Scores.csv") or exp.has("Shares.csv")
    res["archive"] = "larger" if full else "basic-or-partial"

    # Profile
    prof = (exp.rows("Profile.csv") or [{}])[0]
    summary = prof.get("Summary") or ""
    first = prof.get("First Name") or ""
    res["profile"] = {
        "headline": prof.get("Headline"),
        "headline_chars": len(prof.get("Headline") or ""),
        "about_chars": len(summary),
        "about_first_person_hits": len(FIRST_PERSON_HINT.findall(summary)),
        "about_third_person_hits": len(THIRD_PERSON_HINT.findall(summary)) + (summary.count(first) if first else 0),
        "industry": prof.get("Industry"),
        "location": prof.get("Geo Location"),
        "websites": prof.get("Websites"),
    }
    p = res["profile"]
    p["about_voice"] = ("empty" if not summary else
                        "third person" if p["about_third_person_hits"] > p["about_first_person_hits"] else
                        "first person")

    # Positions
    pos = exp.rows("Positions.csv")
    res["positions"] = [{"company": r.get("Company Name"), "title": r.get("Title"),
                         "start": r.get("Started On"), "end": r.get("Finished On") or "present",
                         "description_chars": len(r.get("Description") or "")} for r in pos]
    res["positions_without_description"] = [f'{x["title"]} @ {x["company"]}' for x in res["positions"]
                                            if x["description_chars"] == 0]

    # Skills & endorsements
    skills = [r.get("Name") for r in exp.rows("Skills.csv") if r.get("Name")]
    endo = exp.rows("Endorsement_Received_Info.csv")
    by_skill = collections.Counter(r.get("Skill Name") for r in endo)
    by_year = collections.Counter(getattr(parse_date(r.get("Endorsement Date")), "year", "unknown") for r in endo)
    old_cut = now.year - 8
    res["skills"] = {"count": len(skills), "list": skills,
                     "endorsements_total": len(endo),
                     "endorsements_by_skill": by_skill.most_common(25),
                     "endorsements_by_year": sorted(by_year.items(), key=lambda kv: str(kv[0])),
                     "share_older_than_8y": round(sum(v for y, v in by_year.items() if isinstance(y, int) and y < old_cut) / len(endo), 2) if endo else None}

    # Recommendations
    recs = exp.rows("Recommendations_Received.csv")
    vis = [r for r in recs if (r.get("Status") or "").upper() in ("VISIBLE", "")]
    dates = sorted(d for d in (parse_date(r.get("Creation Date")) for r in vis) if d)
    res["recommendations"] = {"visible": len(vis), "total": len(recs),
                              "latest": dates[-1].date().isoformat() if dates else None,
                              "last_12_months": sum(1 for d in dates if d > year_ago)}

    # Other sections
    res["certifications"] = [r.get("Name") for r in exp.rows("Certifications.csv")]
    res["projects"] = [{"title": r.get("Title"), "start": r.get("Started On")} for r in exp.rows("Projects.csv")]
    res["honors"] = [r.get("Title") for r in exp.rows("Honors.csv")]
    res["publications"] = [r.get("Name") for r in exp.rows("Publications.csv")]
    res["languages"] = [r.get("Name") for r in exp.rows("Languages.csv")]
    res["volunteering"] = [r.get("Role") for r in exp.rows("Volunteering.csv")]
    res["education"] = [r.get("School Name") for r in exp.rows("Education.csv")]

    # Posting
    shares = exp.rows("Shares.csv")
    sm = collections.Counter(month_key(parse_date(r.get("Date"))) for r in shares)
    res["posting"] = {"posts_total": len(shares),
                      "posts_last_12_months": sum(1 for r in shares if (parse_date(r.get("Date")) or dt.datetime.min) > year_ago),
                      "by_month_last_24": sorted((k, v) for k, v in sm.items() if k and k >= month_key(now - dt.timedelta(days=730))),
                      "comments_total": len(exp.rows("Comments.csv")),
                      "reactions_total": len(exp.rows("Reactions.csv"))}
    # Recent post texts for topic analysis (first 300 chars each, newest 40)
    recent = sorted(shares, key=lambda r: r.get("Date") or "", reverse=True)[:40]
    res["recent_post_openers"] = [{"date": (r.get("Date") or "")[:10],
                                   "text": re.sub(r'\s+', ' ', (r.get("ShareCommentary") or "").replace('""', ''))[:300]}
                                  for r in recent]

    # Connections
    conns = exp.rows("Connections.csv", header_hint="First Name")
    cm = collections.Counter(month_key(parse_date(r.get("Connected On"))) for r in conns)
    res["connections"] = {"total": len(conns),
                          "last_12_months": sum(1 for r in conns if (parse_date(r.get("Connected On")) or dt.datetime.min) > year_ago),
                          "by_month_last_12": sorted((k, v) for k, v in cm.items() if k and k >= month_key(year_ago)),
                          "has_company_and_title": any((r.get("Company") or r.get("Position")) for r in conns)}
    inv = exp.rows("Invitations.csv")
    res["invitations"] = {"incoming": sum(1 for r in inv if (r.get("Direction") or "").upper() == "INCOMING"),
                          "outgoing": sum(1 for r in inv if (r.get("Direction") or "").upper() == "OUTGOING")}

    # Inferences
    res["inferences"] = [{"category": r.get("Category"), "type": r.get("Type of inference"),
                          "value": r.get("Inference")} for r in exp.rows("Inferences_about_you.csv")]

    # Credibility
    res["credibility"] = analyse_credibility(exp.rows("Inferred Credibility Scores.csv"),
                                            present=exp.has("Inferred Credibility Scores.csv"))
    return res


def md(res, focus=()):
    L = []
    a = L.append
    a("# LinkedIn export summary\n")
    a(f"Generated {res['generated']}. Archive type: **{res['archive']}**.\n")
    if not res["files_present"] or not res["profile"]["headline_chars"] and not res["positions"]:
        a("> This doesn't look like a LinkedIn export: no Profile.csv or Positions.csv found. Check you sent the zip from LinkedIn's email.\n")
    if res["archive"] != "larger":
        a("> This looks like the Basic export or the early partial email. The credibility scores, posts, "
          "comments and reactions only arrive in the larger archive, usually about 24 hours after you request it. "
          "Carry on with the profile work, and rerun this when the second email arrives.\n")

    p = res["profile"]
    a("## Profile")
    a(f"- Headline ({p['headline_chars']}/220): {p['headline'] or '(empty)'}")
    a(f"- About: {p['about_chars']}/2600 characters, written in **{p['about_voice']}**")
    if res["positions_without_description"]:
        a(f"- Roles with no description: {', '.join(res['positions_without_description'][:6])}")
    a(f"- Honours: {len(res['honors'])} · Certifications: {len(res['certifications'])} · Projects: {len(res['projects'])} · "
      f"Publications: {len(res['publications'])} · Languages: {len(res['languages'])} · Volunteering: {len(res['volunteering'])}")
    undated = [x["title"] for x in res["projects"] if not x["start"]]
    if undated:
        a(f"- Projects with no start date (they sort below dated ones): {', '.join(undated[:6])}")
    a("")

    s = res["skills"]
    a("## Skills and endorsements")
    a(f"- {s['count']} skills, {s['endorsements_total']} endorsements received")
    if s["share_older_than_8y"] is not None:
        a(f"- {int(s['share_older_than_8y'] * 100)}% of endorsements are more than 8 years old")
    if s["endorsements_by_skill"]:
        a("- Most endorsed: " + ", ".join(f"{k} ({v})" for k, v in s["endorsements_by_skill"][:10]))
    a("")

    r = res["recommendations"]
    a("## Recommendations")
    a(f"- {r['visible']} visible, latest {r['latest'] or 'never'}, {r['last_12_months']} in the last 12 months\n")

    po = res["posting"]
    a("## Activity")
    a(f"- Posts: {po['posts_total']} total, {po['posts_last_12_months']} in the last 12 months")
    a(f"- Comments: {po['comments_total']}, reactions: {po['reactions_total']}")
    if po["by_month_last_24"]:
        a("- Posts by month: " + ", ".join(f"{k} {v}" for k, v in po["by_month_last_24"]))
    c = res["connections"]
    a(f"- Connections: {c['total']} total, {c['last_12_months']} added in the last 12 months")
    if not c["has_company_and_title"] and c["total"]:
        a("- Connection companies and titles are blank in this export (LinkedIn's download page says it stopped including them in December 2026), so the audience mix can't be read from it")
    a("")

    cr = res["credibility"]
    if cr and cr.get("empty"):
        a("## Inferred credibility scores\nThe file is in this export but has no scores in it. LinkedIn sometimes ships it empty. Try requesting the larger archive again in a few weeks.")
    elif cr:
        a(f"## Inferred credibility scores ({cr['snapshots']} snapshots, {cr['first']} to {cr['last']})\n")
        a("These are LinkedIn's own inferences. LinkedIn doesn't document how they're used, so treat them as a diagnostic, not a target.\n")
        a("| Category | Range | First | Latest | Can a profile edit move it? | Lever |")
        a("|---|---|---|---|---|---|")
        for n in cr["notability"]:
            a(f"| {n['category']} | {n['range']} | {fmt(n['first'], n['range'])} | **{fmt(n['latest'], n['range'])}** | {n['profile_edit_can_move']} | {n['lever']} |")
        a("\n### Strongest topics (1 to 4)")
        for t in cr["topics"][:12]:
            a(f"- {t['topic']}: **{t['latest']}** ({'+' if t['change'] >= 0 else ''}{t['change']} since {t['first_date']})")
        if focus:
            a("\n### Your focus topics")
            for f in focus:
                pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(f), re.I)
                hits = [t for t in cr["topics"] if pat.search(t["topic"] or "")]
                for t in hits[:5]:
                    a(f"- {t['topic']}: **{t['latest']}** (was {t['first']} on {t['first_date']})")
                if not hits:
                    a(f"- No topic matching '{f}'")
        movers = sorted(cr["topics"], key=lambda t: t["change"])
        falls = [t for t in movers if t["change"] < 0][:5]
        if falls:
            a("\n### Biggest falls")
            for t in falls:
                a(f"- {t['topic']}: {t['first']} → {t['latest']}")
        if cr["expertise"]:
            a("\n### Expertise areas (1 to 4 per dimension)")
            dims = list(EXPERTISE_LEVERS)
            a("| Area | " + " | ".join(dims) + " |")
            a("|---" * (len(dims) + 1) + "|")
            for area, d in cr["expertise"].items():
                a(f"| {area} | " + " | ".join(str(int(d[k])) if d.get(k) is not None else "" for k in dims) + " |")
            a("\nWhat moves each dimension:")
            for k, v in EXPERTISE_LEVERS.items():
                a(f"- **{k}:** {v}")
    else:
        a("## Inferred credibility scores\nNot in this export. Request the larger archive and wait for the second email (about 24 hours).")

    if res["inferences"]:
        a("\n## What LinkedIn infers about you")
        for i in res["inferences"]:
            a(f"- {i['category']}: {i['type']} = {i['value']}")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export", help="LinkedIn export .zip or unzipped folder")
    ap.add_argument("--out", default="./linkedin-makeover", help="output folder")
    ap.add_argument("--focus", default="", help="comma-separated topic keywords to highlight, e.g. 'AI,Operations,Marketing'")
    args = ap.parse_args()
    res = analyse(Export(args.export))
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "export-summary.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, default=str)
    with open(os.path.join(args.out, "export-summary.md"), "w", encoding="utf-8") as f:
        f.write(md(res, [x.strip() for x in args.focus.split(",") if x.strip()]))
    print(f"Wrote {args.out}/export-summary.md and export-summary.json ({res['archive']} archive)")


if __name__ == "__main__":
    main()
