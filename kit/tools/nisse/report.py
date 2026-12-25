"""What runs cost, added up from their logs: what `nisse report`
prints, and the cost per changed line of a run's landings, which
`nisse run close` carries to the next run for its flag (D14).

Dollars are what the keeper logged as `cost`, on whichever entry it
gave them. Tokens are the figures `nisse measure` wrote into `pr`,
`parked` and `blocked` entries, in fresh input tokens: each helper's
newest, added up over the helpers of a slice.
"""

import measure
import plan

# The entries that carry a helper's figures, and those that begin a
# helper's session on a slice.
FIGURED = ("pr", "parked", "blocked")
BEGUN = ("started", "recovered")
# What became of a slice: the newest of these its log holds.
ENDS = ("landed", "deferred", "parked", "blocked")
# A slice that did not land.
LOST = ("deferred", "parked", "blocked")


def number(value):
    """A figure the log holds, or nothing where it holds none."""
    return value if type(value) in (int, float) else 0


def slices(entries):
    """Each slice a run's log names, in the order it first names them:
    what became of it, the dollars logged for it and for how many of
    its helpers, whether it was sent back or run again, the counters it
    was flagged for, a helper's newest words on why, and each of its
    helpers' newest figures, a helper to each session that began on it.
    A helper's words are why it was flagged, the question it parked
    on, or what it reported broken.
    """
    found = {}
    for entry in entries:
        name = plan.word(entry.get("slice"))
        if not name:
            continue
        one = found.setdefault(name, {
            "slice": name, "end": "", "dollars": 0, "priced": 0,
            "again": False, "flagged": [], "helpers": [], "sessions": [],
            "pr": None, "why": "", "ended": False})
        event = entry["event"]
        session = plan.word(entry.get("session"))
        if not one["helpers"] or event in BEGUN \
                and session not in one["sessions"]:
            one["helpers"].append(None)
            one["sessions"].append(session if event in BEGUN else "")
            one["ended"] = False
        if event in FIGURED and isinstance(entry.get("figures"), dict):
            one["helpers"][-1] = entry["figures"]
        if event in ENDS:
            one["end"], one["ended"] = event, True
        # The keeper prices one helper with each cost it logs.
        one["dollars"] += number(entry.get("cost"))
        one["priced"] += type(entry.get("cost")) in (int, float)
        one["again"] |= event in ("sent_back", "rerun")
        words = {"flagged": "why", "parked": "question",
                 "blocked": "what"}.get(event)
        if words and plan.word(entry.get(words)):
            one["why"] = plan.clean(plan.word(entry.get(words)))
        if event == "flagged":
            one["flagged"] += plan.words(entry.get("over"))
        if type(entry.get("pr")) is int:
            one["pr"] = entry["pr"]
    closed = any(entry["event"] == "closed" for entry in entries)
    for one in found.values():
        # A helper still at work in an open run is priced once it ends:
        # the newest, where no end came after it began.
        working = not one["ended"] and not closed
        one["unpriced"] = max(0, len(one["helpers"]) - working
                              - one["priced"])
    return list(found.values())


def figured(entries, project):
    """Each helper's newest figures in a run's log, with what its slice
    is held to, as (held, figures), for the ceilings beside the run's
    medians (D42)."""
    found = []
    for one in slices(entries):
        known = project.slice(one["slice"])
        found += [(measure.held_as(known), each)
                  for each in one["helpers"] if each]
    return found


def looks(entries):
    """What each of the analyst's looks at a review answered, and the
    proposals it gave, in the order of the log."""
    return [{"answer": plan.word(entry.get("answer")),
             "why": plan.clean(plan.word(entry.get("why"))),
             "proposals": plan.clean(plan.word(entry.get("proposals")))}
            for entry in entries if entry["event"] == "reviewed"]


def rows(entries, project, run=None):
    """A row of figures for each slice a run's log names."""
    found = []
    for one in slices(entries):
        known = project.slice(one["slice"])
        helpers = [each for each in one["helpers"] if each]
        tokens = sum(number(each.get("cost")) for each in helpers)
        lines = number(helpers[-1].get("lines")) if helpers else 0
        review = [each.get("review") for each in helpers
                  if isinstance(each.get("review"), dict)]
        found.append({
            "slice": one["slice"], "run": run,
            "module": known.module if known
            else one["slice"].rpartition("-")[0],
            "size": known.size if known else "",
            "held": measure.held_as(known),
            "kind": known.kind if known else "", "pr": one["pr"],
            "end": one["end"] or "open", "dollars": round(one["dollars"], 2),
            "tokens": tokens, "lines": lines,
            "per_line": round(tokens / lines) if tokens and lines else None,
            "measured": len(helpers), "helpers": len(one["helpers"]),
            "unpriced": one["unpriced"],
            "first_pass": one["end"] == "landed" and not one["again"],
            "cold": sum(number(each.get("cold")) for each in helpers),
            "review": {"runs": sum(number(each.get("runs"))
                                   for each in review),
                       "cost": sum(number(each.get("cost"))
                                   for each in review)},
            "flagged": one["flagged"], "why": one["why"]})
    return found


def landings(found):
    """What each slice that landed and was measured is held to, and its
    cost: per changed line, or, for a design, a helper's whole cost. A
    look lands more than once in a run where its module is marked again,
    each time by a helper of its own, and the flag weighs each alone."""
    costs = [(one, round(one["tokens"] / max(one["measured"], 1))
              if one["held"] in measure.WHOLE else one["per_line"])
             for one in found]
    return [(one["held"], cost) for one, cost in costs
            if one["end"] == "landed" and one["held"] and cost]


def share(part, whole):
    return round(part * 100 / whole) if whole else 0


def total(found, project, kept, looked=(), ceilings=()):
    """The figures of a set of slices' rows, as `nisse report` gives
    them. `kept` is the costs the medians stand on, `looked` what the
    analyst's looks at a review said, and `ceilings` each ceiling beside
    the median of its figures."""
    ends = {end: sum(one["end"] == end for one in found)
            for end in ENDS + ("open",)}
    lost = [one for one in found if one["end"] in LOST]
    landed = [one for one in found if one["end"] == "landed"]
    modules = []
    for module in project.modules:
        mine = [one for one in found if one["module"] == module.name]
        if module.state == "built" and mine:
            modules.append({
                "module": module.name,
                "dollars": round(sum(one["dollars"] for one in mine), 2),
                "tokens": sum(one["tokens"] for one in mine),
                "slices": len(mine)})
    flags = {}
    for one in found:
        for counter in one["flagged"]:
            flags[counter] = flags.get(counter, 0) + 1
    dollars = round(sum(one["dollars"] for one in found), 2)
    tokens = sum(one["tokens"] for one in found)
    return {
        "slices": ends,
        "dollars": {"all": dollars, "not_landed": round(sum(
            one["dollars"] for one in lost), 2),
            "per_module": round(dollars / len(modules), 2)
            if modules else None},
        "tokens": {"all": tokens,
                   "not_landed": sum(one["tokens"] for one in lost)},
        "unmeasured": sum(one["helpers"] - one["measured"]
                          for one in found if one["end"] != "open"),
        "unpriced": sum(one["unpriced"] for one in found),
        "modules": modules,
        "first_pass": {"slices": sum(one["first_pass"] for one in landed),
                       "of": len(landed)},
        "cold": sum(one["cold"] for one in found),
        "review": {"runs": sum(one["review"]["runs"] for one in found),
                   "cost": sum(one["review"]["cost"] for one in found)},
        "flags": dict(sorted(flags.items())),
        "medians": measure.medians(kept), "ceilings": list(ceilings),
        "looks": list(looked), "rows": found}


def median_said(held, one):
    """A median in words, with how many slices it stands on."""
    cost = one["cost" if held in measure.WHOLE else "per_line"]
    return (f"{held} {cost:,} ({one['slices']} "
            f"slice{'s' * (one['slices'] > 1)})")


def lines(said, runs):
    """The report for a person."""
    count = said["slices"]
    ends = ", ".join(f"{count[end]} {word}" for end, word in (
        ("landed", "landed"), ("deferred", "deferred"),
        ("parked", "parked"), ("blocked", "blocked"),
        ("open", "in flight")) if count[end] or end == "landed")
    dollars, tokens = said["dollars"], said["tokens"]
    found = [
        f"report: {runs}: {ends}.",
        f"Cost: ${dollars['all']:,.2f} as the keeper logged it, "
        f"${dollars['not_landed']:,.2f} of it "
        f"({share(dollars['not_landed'], dollars['all'])}%) on slices "
        "that did not land." + (
            f" {said['unpriced']} helper{'s' * (said['unpriced'] > 1)} "
            f"{'have' if said['unpriced'] > 1 else 'has'} no price."
            if said["unpriced"] else ""),
        f"Tokens: {tokens['all']:,} in fresh input tokens, "
        f"{tokens['not_landed']:,} of it "
        f"({share(tokens['not_landed'], tokens['all'])}%) on slices that "
        "did not land." + (
            f" {said['unmeasured']} helper{'s' * (said['unmeasured'] > 1)} "
            "left no figures." if said["unmeasured"] else "")]
    found.append("Per built module: " + ("; ".join(
        f"{one['module']} ${one['dollars']:,.2f}, {one['tokens']:,} tokens, "
        f"{one['slices']} slice{'s' * (one['slices'] > 1)}"
        for one in said["modules"]) or "none was built") + ".")
    first = said["first_pass"]
    found += [
        f"Full check: green at the first try for {first['slices']} of the "
        f"{first['of']} slice{'s' * (first['of'] != 1)} that landed.",
        f"Cold rebuilds of the cache: {said['cold']}. The review: "
        f"{said['review']['runs']} run{'s' * (said['review']['runs'] != 1)}"
        f", cost {said['review']['cost']:,}.",
        "Flags: " + (", ".join(f"{name} {count}" for name, count in
                               said["flags"].items()) or "none") + ".",
        "Medians of the cost per changed line: " + ("; ".join(
            median_said(held, one) for held, one in said["medians"].items()
            if held not in measure.WHOLE) or "none yet") + "."]
    whole = [median_said(held, one) for held, one in said["medians"].items()
             if held in measure.WHOLE]
    if whole:
        found.append("Medians of the whole cost of a design: "
                     + "; ".join(whole) + ".")
    if said["ceilings"]:
        found.append("Ceilings beside the medians of the helpers' figures: "
                     + measure.compared(said["ceilings"]) + ".")
    return [plan.clean(line) for line in found]
